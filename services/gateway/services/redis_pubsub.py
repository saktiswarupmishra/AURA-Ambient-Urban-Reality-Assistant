"""
AURA Gateway — Redis Service
==============================
Real Redis client for caching zone state, pub/sub messaging,
and stream-based event distribution.
"""

import asyncio
import json
import logging
from typing import Optional, Dict, List, Callable
from config import Settings

logger = logging.getLogger("aura.gateway.redis")


class RedisService:
    """Redis client for caching + pub/sub + streams."""

    def __init__(self, settings: Settings):
        self.url = settings.REDIS_URL
        self.maxlen = settings.REDIS_STREAM_MAXLEN
        self.cache_ttl = settings.REDIS_CACHE_TTL
        self._client = None
        self._pubsub = None
        self._running = False
        self._subscribers: Dict[str, List[Callable]] = {}

    async def connect(self):
        """Initialize Redis connection."""
        try:
            import redis.asyncio as aioredis
            self._client = aioredis.from_url(
                self.url, encoding="utf-8", decode_responses=True
            )
            await self._client.ping()
            logger.info(f"⚡ Redis connected — {self.url}")
        except ImportError:
            logger.warning("⚡ redis[hiredis] not installed — running without Redis")
            self._client = None
        except Exception as e:
            logger.warning(f"⚡ Redis unavailable — running without cache: {e}")
            self._client = None

    async def disconnect(self):
        """Close Redis connection."""
        self._running = False
        if self._pubsub:
            await self._pubsub.unsubscribe()
        if self._client:
            await self._client.close()
            logger.info("⚡ Redis disconnected")

    # ─── Cache Operations ────────────────────────────────
    async def cache_set(self, key: str, value: dict, ttl: int = None):
        """Set a JSON value in cache."""
        if not self._client:
            return
        ttl = ttl or self.cache_ttl
        await self._client.setex(key, ttl, json.dumps(value))

    async def cache_get(self, key: str) -> Optional[dict]:
        """Get a JSON value from cache."""
        if not self._client:
            return None
        data = await self._client.get(key)
        return json.loads(data) if data else None

    async def cache_delete(self, key: str):
        """Delete a cache key."""
        if not self._client:
            return
        await self._client.delete(key)

    # ─── Zone State Cache ────────────────────────────────
    async def set_zone_state(self, zone_id: str, state: dict):
        """Cache zone state with hash structure."""
        if not self._client:
            return
        key = f"aura:zone:{zone_id}"
        await self._client.hset(key, mapping={
            k: json.dumps(v) if isinstance(v, (dict, list)) else str(v)
            for k, v in state.items()
        })
        await self._client.expire(key, self.cache_ttl)

    async def get_zone_state(self, zone_id: str) -> Optional[dict]:
        """Get cached zone state."""
        if not self._client:
            return None
        key = f"aura:zone:{zone_id}"
        data = await self._client.hgetall(key)
        return data if data else None

    async def get_all_zone_ids(self) -> List[str]:
        """Get all cached zone IDs."""
        if not self._client:
            return []
        keys = []
        async for key in self._client.scan_iter("aura:zone:*"):
            zone_id = key.replace("aura:zone:", "")
            keys.append(zone_id)
        return keys

    # ─── Pub/Sub ─────────────────────────────────────────
    async def publish(self, channel: str, message: dict):
        """Publish message to a Redis channel."""
        if not self._client:
            return
        await self._client.publish(channel, json.dumps(message))

    def subscribe(self, channel: str, handler: Callable):
        """Register a handler for a pub/sub channel."""
        self._subscribers.setdefault(channel, []).append(handler)

    async def start_pubsub(self):
        """Start listening on subscribed channels."""
        if not self._client or not self._subscribers:
            return
        self._running = True
        self._pubsub = self._client.pubsub()
        await self._pubsub.subscribe(*self._subscribers.keys())
        logger.info(f"⚡ Redis pub/sub listening on: {list(self._subscribers.keys())}")

        while self._running:
            try:
                message = await self._pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message and message["type"] == "message":
                    channel = message["channel"]
                    data = json.loads(message["data"])
                    for handler in self._subscribers.get(channel, []):
                        try:
                            await handler(data)
                        except Exception as e:
                            logger.error(f"⚡ Pub/sub handler error: {e}")
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"⚡ Pub/sub error: {e}")
                await asyncio.sleep(1)

    # ─── Stream Operations ───────────────────────────────
    async def stream_add(self, stream: str, data: dict):
        """Add an event to a Redis Stream."""
        if not self._client:
            return
        flat = {k: json.dumps(v) if isinstance(v, (dict, list)) else str(v) for k, v in data.items()}
        await self._client.xadd(stream, flat, maxlen=self.maxlen)

    async def stream_read(self, stream: str, count: int = 10, last_id: str = "$") -> List[dict]:
        """Read recent entries from a stream."""
        if not self._client:
            return []
        entries = await self._client.xrevrange(stream, count=count)
        return [{"id": eid, **{k: v for k, v in edata.items()}} for eid, edata in entries]
