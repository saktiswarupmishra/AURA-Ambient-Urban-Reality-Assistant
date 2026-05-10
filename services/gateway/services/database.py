"""
AURA Gateway — Database Layer
==============================
AsyncPG connection pool + TimescaleDB table definitions.
"""

import asyncio
import asyncpg
import logging
import time
from typing import Optional, List, Dict
from config import settings

logger = logging.getLogger("aura.gateway.database")


class DatabaseService:
    """Async PostgreSQL/TimescaleDB connection pool manager."""

    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Initialize connection pool."""
        try:
            self.pool = await asyncpg.create_pool(
                dsn=settings.TIMESCALE_URL,
                min_size=2,
                max_size=settings.TIMESCALE_POOL_SIZE,
                command_timeout=30,
            )
            logger.info("🗄️  TimescaleDB connected")
            await self._ensure_schema()
        except Exception as e:
            logger.warning(f"🗄️  TimescaleDB unavailable (running without DB): {e}")
            self.pool = None

    async def disconnect(self):
        """Close connection pool."""
        if self.pool:
            await self.pool.close()
            logger.info("🗄️  TimescaleDB disconnected")

    async def _ensure_schema(self):
        """Create tables if they don't exist."""
        if not self.pool:
            return
        async with self.pool.acquire() as conn:
            await conn.execute(SCHEMA_SQL)
            logger.info("🗄️  Schema verified / created")

    # ─── Emotion Events ──────────────────────────────────
    async def insert_emotion_event(self, event: dict):
        if not self.pool:
            return
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO emotion_events
                    (event_id, zone_id, jetson_node_id, primary_emotion,
                     valence, arousal, confidence, face_count, inference_latency_ms, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, to_timestamp($10))
                """,
                event["event_id"], event["zone_id"], event.get("jetson_node_id", ""),
                event["primary_emotion"], event["valence"], event["arousal"],
                event["confidence"], event.get("face_count", 0),
                event.get("inference_latency_ms", 0), event.get("timestamp", time.time()),
            )

    async def get_emotion_history(self, zone_id: str, period: str = "24h") -> List[dict]:
        if not self.pool:
            return self._mock_emotion_history(zone_id, period)
        interval_map = {"1h": "1 hour", "24h": "24 hours", "7d": "7 days", "30d": "30 days"}
        interval = interval_map.get(period, "24 hours")
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                f"""
                SELECT time_bucket('5 minutes', created_at) AS bucket,
                       avg(valence) as avg_valence,
                       avg(arousal) as avg_arousal,
                       mode() WITHIN GROUP (ORDER BY primary_emotion) as dominant_emotion,
                       count(*) as event_count
                FROM emotion_events
                WHERE zone_id = $1 AND created_at > now() - interval '{interval}'
                GROUP BY bucket ORDER BY bucket
                """,
                zone_id,
            )
            return [dict(r) for r in rows]

    # ─── Occupancy Events ────────────────────────────────
    async def insert_occupancy_event(self, event: dict):
        if not self.pool:
            return
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO occupancy_events
                    (event_id, zone_id, occupant_count, fusion_confidence, created_at)
                VALUES ($1, $2, $3, $4, to_timestamp($5))
                """,
                event["event_id"], event["zone_id"],
                event["occupant_count"], event.get("fusion_confidence", 0.9),
                event.get("timestamp", time.time()),
            )

    async def get_occupancy_history(self, zone_id: str, period: str = "24h") -> List[dict]:
        if not self.pool:
            return self._mock_occupancy_history(zone_id, period)
        interval_map = {"1h": "1 hour", "24h": "24 hours", "7d": "7 days", "30d": "30 days"}
        interval = interval_map.get(period, "24 hours")
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                f"""
                SELECT time_bucket('5 minutes', created_at) AS bucket,
                       avg(occupant_count) as avg_occupancy,
                       max(occupant_count) as peak_occupancy
                FROM occupancy_events
                WHERE zone_id = $1 AND created_at > now() - interval '{interval}'
                GROUP BY bucket ORDER BY bucket
                """,
                zone_id,
            )
            return [dict(r) for r in rows]

    # ─── Zone State Cache ────────────────────────────────
    async def upsert_zone_state(self, zone: dict):
        if not self.pool:
            return
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO zone_states (zone_id, zone_name, zone_type, occupant_count,
                    dominant_emotion, avg_valence, avg_arousal, updated_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, now())
                ON CONFLICT (zone_id) DO UPDATE SET
                    occupant_count = EXCLUDED.occupant_count,
                    dominant_emotion = EXCLUDED.dominant_emotion,
                    avg_valence = EXCLUDED.avg_valence,
                    avg_arousal = EXCLUDED.avg_arousal,
                    updated_at = now()
                """,
                zone["zone_id"], zone.get("zone_name", ""),
                zone.get("zone_type", "common_area"),
                zone.get("occupant_count", 0),
                zone.get("dominant_emotion", "neutral"),
                zone.get("avg_valence", 0.0), zone.get("avg_arousal", 0.0),
            )

    async def get_all_zone_states(self) -> List[dict]:
        if not self.pool:
            return []
        async with self.pool.acquire() as conn:
            rows = await conn.fetch("SELECT * FROM zone_states ORDER BY zone_id")
            return [dict(r) for r in rows]

    # ─── Mock Data (when DB unavailable) ─────────────────
    def _mock_emotion_history(self, zone_id, period):
        import math
        pts = {"1h": 12, "24h": 288, "7d": 672, "30d": 720}.get(period, 288)
        now = time.time()
        return [
            {"timestamp": now - (pts - i) * 300, "avg_valence": 0.45 + 0.2 * math.sin(i * 0.3),
             "avg_arousal": 0.3 + 0.15 * math.cos(i * 0.2), "dominant_emotion": "neutral", "event_count": 5 + i % 8}
            for i in range(min(pts, 100))
        ]

    def _mock_occupancy_history(self, zone_id, period):
        import math
        pts = {"1h": 12, "24h": 288, "7d": 672, "30d": 720}.get(period, 288)
        now = time.time()
        return [
            {"timestamp": now - (pts - i) * 300, "avg_occupancy": max(0, 8 + 6 * math.sin(i * 0.15)),
             "peak_occupancy": max(0, 12 + 4 * math.sin(i * 0.1))}
            for i in range(min(pts, 100))
        ]


# ─── Schema SQL ──────────────────────────────────────────
SCHEMA_SQL = """
-- Enable TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;

-- Emotion events hypertable
CREATE TABLE IF NOT EXISTS emotion_events (
    id              BIGSERIAL,
    event_id        TEXT NOT NULL,
    zone_id         TEXT NOT NULL,
    jetson_node_id  TEXT DEFAULT '',
    primary_emotion TEXT NOT NULL,
    valence         DOUBLE PRECISION NOT NULL,
    arousal         DOUBLE PRECISION NOT NULL,
    confidence      DOUBLE PRECISION NOT NULL,
    face_count      INTEGER DEFAULT 0,
    inference_latency_ms DOUBLE PRECISION DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
SELECT create_hypertable('emotion_events', 'created_at', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_emotion_zone ON emotion_events (zone_id, created_at DESC);

-- Occupancy events hypertable
CREATE TABLE IF NOT EXISTS occupancy_events (
    id                BIGSERIAL,
    event_id          TEXT NOT NULL,
    zone_id           TEXT NOT NULL,
    occupant_count    INTEGER NOT NULL,
    fusion_confidence DOUBLE PRECISION DEFAULT 0.0,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);
SELECT create_hypertable('occupancy_events', 'created_at', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_occupancy_zone ON occupancy_events (zone_id, created_at DESC);

-- Zone state (latest snapshot — regular table)
CREATE TABLE IF NOT EXISTS zone_states (
    zone_id          TEXT PRIMARY KEY,
    zone_name        TEXT NOT NULL,
    zone_type        TEXT DEFAULT 'common_area',
    occupant_count   INTEGER DEFAULT 0,
    dominant_emotion TEXT DEFAULT 'neutral',
    avg_valence      DOUBLE PRECISION DEFAULT 0.0,
    avg_arousal      DOUBLE PRECISION DEFAULT 0.0,
    updated_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Actuation log hypertable
CREATE TABLE IF NOT EXISTS actuation_log (
    id             BIGSERIAL,
    command_id     TEXT NOT NULL,
    zone_id        TEXT NOT NULL,
    actuator_type  TEXT NOT NULL,
    payload        JSONB,
    latency_ms     DOUBLE PRECISION DEFAULT 0,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
SELECT create_hypertable('actuation_log', 'created_at', if_not_exists => TRUE);
"""


# Singleton instance
db = DatabaseService()
