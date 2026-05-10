"""
AURA Gateway — Kafka Consumer Service
======================================
Real aiokafka consumer that ingests emotion, occupancy,
and actuation events from the AURA pipeline.
"""

import asyncio
import json
import logging
from typing import Callable, Dict, Optional
from config import Settings

logger = logging.getLogger("aura.gateway.kafka")


class KafkaConsumerService:
    """Consumes events from Kafka topics and dispatches to handlers."""

    def __init__(self, settings: Settings):
        self.bootstrap = settings.KAFKA_BOOTSTRAP_SERVERS
        self.topics = [
            settings.KAFKA_EMOTION_TOPIC,
            settings.KAFKA_OCCUPANCY_TOPIC,
            settings.KAFKA_ACTUATION_TOPIC,
            settings.KAFKA_VOICE_TOPIC,
        ]
        self.group = settings.KAFKA_CONSUMER_GROUP
        self._running = False
        self._consumer = None
        self._handlers: Dict[str, Callable] = {}

    def register_handler(self, topic: str, handler: Callable):
        """Register an async handler for a specific topic."""
        self._handlers[topic] = handler
        logger.info(f"📨 Registered handler for topic: {topic}")

    async def start(self):
        """Start consuming from Kafka topics."""
        self._running = True
        try:
            from aiokafka import AIOKafkaConsumer
            self._consumer = AIOKafkaConsumer(
                *self.topics,
                bootstrap_servers=self.bootstrap,
                group_id=self.group,
                auto_offset_reset="latest",
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
                enable_auto_commit=True,
                auto_commit_interval_ms=1000,
            )
            await self._consumer.start()
            logger.info(f"📨 Kafka consumer started — topics={self.topics}")

            async for msg in self._consumer:
                if not self._running:
                    break
                handler = self._handlers.get(msg.topic)
                if handler:
                    try:
                        await handler(msg.value)
                    except Exception as e:
                        logger.error(f"📨 Handler error for {msg.topic}: {e}")
                else:
                    logger.debug(f"📨 No handler for topic: {msg.topic}")

        except ImportError:
            logger.warning("📨 aiokafka not installed — running in mock mode")
            await self._mock_consume()
        except Exception as e:
            logger.warning(f"📨 Kafka unavailable — running in mock mode: {e}")
            await self._mock_consume()

    async def _mock_consume(self):
        """Mock consumer loop when Kafka is unavailable."""
        import time
        import random
        logger.info("📨 Kafka mock consumer active — generating synthetic events")
        zones = ["zone-lobby", "zone-focus-01", "zone-collab-01", "zone-wellness", "zone-cafe", "zone-exec"]
        emotions = ["happy", "neutral", "sad", "surprised", "angry", "fearful"]

        while self._running:
            await asyncio.sleep(2)
            # Generate synthetic emotion event
            handler = self._handlers.get("aura.events.emotion")
            if handler:
                event = {
                    "event_id": f"evt_emo_{int(time.time()*1000)}",
                    "zone_id": random.choice(zones),
                    "jetson_node_id": f"jetson_{random.randint(1,3):02d}",
                    "primary_emotion": random.choice(emotions),
                    "valence": round(random.uniform(-0.5, 0.9), 3),
                    "arousal": round(random.uniform(-0.3, 0.8), 3),
                    "confidence": round(random.uniform(0.7, 0.98), 3),
                    "face_count": random.randint(1, 5),
                    "inference_latency_ms": round(random.uniform(8, 25), 1),
                    "timestamp": time.time(),
                }
                try:
                    await handler(event)
                except Exception as e:
                    logger.error(f"📨 Mock handler error: {e}")

            # Generate synthetic occupancy event less frequently
            if random.random() < 0.3:
                handler = self._handlers.get("aura.events.occupancy")
                if handler:
                    zone = random.choice(zones)
                    event = {
                        "event_id": f"evt_occ_{int(time.time()*1000)}",
                        "zone_id": zone,
                        "occupant_count": random.randint(0, 20),
                        "fusion_confidence": round(random.uniform(0.8, 0.99), 3),
                        "timestamp": time.time(),
                    }
                    try:
                        await handler(event)
                    except Exception as e:
                        logger.error(f"📨 Mock occupancy handler error: {e}")

    async def stop(self):
        """Stop consuming."""
        self._running = False
        if self._consumer:
            await self._consumer.stop()
        logger.info("📨 Kafka consumer stopped")
