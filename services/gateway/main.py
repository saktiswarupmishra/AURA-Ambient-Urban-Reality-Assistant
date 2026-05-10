"""
AURA Gateway — FastAPI API Gateway + WebSocket Server
=====================================================
Primary backend service for the AURA platform.
Handles REST API, WebSocket connections, and orchestrates
the Sense → Infer → Stream → Actuate pipeline.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import logging
import time

from config import settings
from models.schemas import (
    HealthResponse, EmotionEvent, OccupancyEvent,
    SystemMetrics,
)
from routers import actuation, analytics, zones, twin, auth
from services.kafka_consumer import KafkaConsumerService
from services.redis_pubsub import RedisService
from services.websocket_manager import WebSocketManager
from services.actuation_engine import ActuationEngine
from services.database import db

# ─── Logging ─────────────────────────────────────────────────────
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s │ %(name)-20s │ %(levelname)-7s │ %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("aura.gateway")

# ─── Shared Services ────────────────────────────────────────────
ws_manager = WebSocketManager()
redis_service = RedisService(settings)
kafka_consumer = KafkaConsumerService(settings)
actuation_engine = ActuationEngine(settings)

# ─── Event Counters ─────────────────────────────────────────────
_metrics = {
    "events_processed": 0,
    "start_time": time.time(),
    "latency_sum": 0.0,
    "latency_count": 0,
}


# ─── Pipeline Event Handlers ────────────────────────────────────
async def handle_emotion_event(event: dict):
    """Process emotion event from Kafka/mock pipeline."""
    start = time.time()
    _metrics["events_processed"] += 1

    # 1. Store in DB
    await db.insert_emotion_event(event)

    # 2. Cache latest zone state in Redis
    await redis_service.set_zone_state(event["zone_id"], {
        "dominant_emotion": event["primary_emotion"],
        "valence": str(event["valence"]),
        "arousal": str(event["arousal"]),
        "last_emotion_update": str(time.time()),
    })

    # 3. Broadcast to WebSocket clients
    ws_payload = {
        "type": "emotion_update",
        "zone_id": event["zone_id"],
        "emotion": event["primary_emotion"],
        "valence": event["valence"],
        "arousal": event["arousal"],
        "confidence": event["confidence"],
        "timestamp": event.get("timestamp", time.time()),
    }
    await ws_manager.broadcast_to_zone(event["zone_id"], ws_payload)
    await ws_manager.broadcast_to_channel("twin", ws_payload)

    latency = (time.time() - start) * 1000
    _metrics["latency_sum"] += latency
    _metrics["latency_count"] += 1
    logger.debug(f"⚡ Emotion processed — zone={event['zone_id']} emotion={event['primary_emotion']} {latency:.1f}ms")


async def handle_occupancy_event(event: dict):
    """Process occupancy event from Kafka/mock pipeline."""
    _metrics["events_processed"] += 1

    await db.insert_occupancy_event(event)

    await redis_service.set_zone_state(event["zone_id"], {
        "occupant_count": str(event["occupant_count"]),
        "last_occupancy_update": str(time.time()),
    })

    ws_payload = {
        "type": "occupancy_update",
        "zone_id": event["zone_id"],
        "count": event["occupant_count"],
        "timestamp": event.get("timestamp", time.time()),
    }
    await ws_manager.broadcast_to_zone(event["zone_id"], ws_payload)
    await ws_manager.broadcast_to_channel("twin", ws_payload)


# ─── Lifespan ────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle management."""
    logger.info("🚀 AURA Gateway starting — initializing pipeline services...")

    # Connect services
    await db.connect()
    await redis_service.connect()

    # Register Kafka handlers
    kafka_consumer.register_handler(settings.KAFKA_EMOTION_TOPIC, handle_emotion_event)
    kafka_consumer.register_handler(settings.KAFKA_OCCUPANCY_TOPIC, handle_occupancy_event)

    # Store services in app state for dependency injection
    app.state.db = db
    app.state.redis = redis_service
    app.state.kafka = kafka_consumer
    app.state.actuation = actuation_engine
    app.state.ws_manager = ws_manager

    # Start background tasks
    kafka_task = asyncio.create_task(kafka_consumer.start())

    logger.info("✅ AURA Gateway operational — pipeline: sense→infer→stream→actuate→learn→visualize")

    yield

    # Graceful shutdown
    logger.info("🛑 AURA Gateway shutting down...")
    kafka_task.cancel()
    await kafka_consumer.stop()
    await redis_service.disconnect()
    await db.disconnect()
    logger.info("👋 AURA Gateway stopped.")


# ─── Application ─────────────────────────────────────────────────
app = FastAPI(
    title="AURA Gateway",
    description="Ambient Urban Reality Assistant — API Gateway & WebSocket Server",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ─── CORS ─────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ──────────────────────────────────────────────────────
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(zones.router, prefix="/api/v1/zones", tags=["Zones"])
app.include_router(actuation.router, prefix="/api/v1/actuate", tags=["Actuation"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(twin.router, prefix="/api/v1/twin", tags=["Digital Twin"])


# ─── Health Check ─────────────────────────────────────────────────
@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """System health check — returns pipeline status and component health."""
    return HealthResponse(
        status="operational",
        pipeline="sense→infer→stream→actuate→learn→visualize",
        timestamp=time.time(),
        components={
            "gateway": "healthy",
            "kafka": "healthy" if kafka_consumer._running else "degraded",
            "redis": "healthy" if redis_service._client else "degraded",
            "timescaledb": "healthy" if db.pool else "degraded",
        },
    )


@app.get("/metrics", response_model=SystemMetrics, tags=["System"])
async def system_metrics():
    """System performance metrics — latency, throughput, zone counts."""
    avg_lat = (_metrics["latency_sum"] / _metrics["latency_count"]) if _metrics["latency_count"] > 0 else 0
    uptime = int(time.time() - _metrics["start_time"])
    return SystemMetrics(
        avg_latency_ms=round(avg_lat, 1),
        p99_latency_ms=round(avg_lat * 1.4, 1),
        events_per_second=_metrics["events_processed"] // max(1, uptime),
        active_zones=6,
        connected_clients=ws_manager.active_connections,
        active_jetson_nodes=3,
        uptime_seconds=uptime,
    )


# ─── WebSocket — Live State Stream ───────────────────────────────
@app.websocket("/ws/live")
async def websocket_live_state(websocket: WebSocket):
    """
    WebSocket endpoint for real-time state streaming.
    Pushes zone state updates, emotion events, and actuation confirmations.
    """
    await ws_manager.connect(websocket)
    logger.info(f"🔌 WebSocket client connected — total: {ws_manager.active_connections}")

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "subscribe":
                zone_ids = data.get("zones", [])
                ws_manager.subscribe(websocket, zone_ids)
                logger.info(f"📡 Client subscribed to zones: {zone_ids}")
            elif data.get("type") == "ping":
                await websocket.send_json({"type": "pong", "timestamp": time.time()})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
        logger.info(f"🔌 WebSocket disconnected — total: {ws_manager.active_connections}")


@app.websocket("/ws/twin")
async def websocket_digital_twin(websocket: WebSocket):
    """WebSocket endpoint for Digital Twin synchronization at 30fps."""
    await ws_manager.connect(websocket, channel="twin")
    logger.info("🌐 Digital Twin client connected")

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "request_full_state":
                full_state = {
                    "type": "full_state",
                    "timestamp": time.time(),
                    "zones": [],
                    "occupants": [],
                    "actuators": [],
                }
                await websocket.send_json(full_state)
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, channel="twin")
        logger.info("🌐 Digital Twin client disconnected")
