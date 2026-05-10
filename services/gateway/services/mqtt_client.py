"""
AURA Gateway — MQTT Client Service
====================================
Connects to MQTT broker for IoT sensor/actuator communication.
Handles Zigbee, Matter, and ESP32 device messaging.
"""

import asyncio
import json
import logging
from typing import Callable, Dict, List, Optional
from config import Settings

logger = logging.getLogger("aura.gateway.mqtt")


class MQTTService:
    """MQTT client for IoT sensor ingestion and actuator commands."""

    # AURA MQTT topic hierarchy
    TOPICS = {
        "sensors": "aura/+/sensors/#",
        "actuators": "aura/+/actuators/#",
        "status": "aura/+/status",
        "command": "aura/+/command/#",
    }

    def __init__(self, settings: Settings):
        self.host = settings.MQTT_BROKER_HOST
        self.port = settings.MQTT_BROKER_PORT
        self.username = settings.MQTT_USERNAME
        self.password = settings.MQTT_PASSWORD
        self._client = None
        self._running = False
        self._handlers: Dict[str, List[Callable]] = {}

    def on_message(self, topic_pattern: str, handler: Callable):
        """Register handler for MQTT topic pattern."""
        self._handlers.setdefault(topic_pattern, []).append(handler)

    async def start(self):
        """Connect to MQTT broker and start listening."""
        self._running = True
        try:
            import asyncio_mqtt as aiomqtt
            async with aiomqtt.Client(
                hostname=self.host,
                port=self.port,
                username=self.username,
                password=self.password,
            ) as client:
                self._client = client
                # Subscribe to all AURA topics
                for name, topic in self.TOPICS.items():
                    await client.subscribe(topic)
                    logger.info(f"📡 MQTT subscribed: {topic}")

                async for message in client.messages:
                    if not self._running:
                        break
                    await self._dispatch(str(message.topic), message.payload)

        except ImportError:
            logger.warning("📡 asyncio-mqtt not installed — MQTT disabled")
            while self._running:
                await asyncio.sleep(5)
        except Exception as e:
            logger.warning(f"📡 MQTT broker unavailable: {e}")
            while self._running:
                await asyncio.sleep(5)

    async def publish(self, topic: str, payload: dict):
        """Publish message to MQTT topic."""
        if not self._client:
            logger.debug(f"📡 MQTT publish (offline): {topic}")
            return
        await self._client.publish(topic, json.dumps(payload).encode())

    async def send_actuator_command(self, zone_id: str, actuator_type: str, command: dict):
        """Send command to a specific actuator via MQTT."""
        topic = f"aura/{zone_id}/command/{actuator_type}"
        await self.publish(topic, command)
        logger.info(f"📡 MQTT command sent: {topic}")

    async def _dispatch(self, topic: str, payload: bytes):
        """Dispatch incoming message to registered handlers."""
        try:
            data = json.loads(payload.decode())
        except (json.JSONDecodeError, UnicodeDecodeError):
            data = {"raw": payload.hex()}

        for pattern, handlers in self._handlers.items():
            if self._topic_matches(topic, pattern):
                for handler in handlers:
                    try:
                        await handler(topic, data)
                    except Exception as e:
                        logger.error(f"📡 MQTT handler error: {e}")

    @staticmethod
    def _topic_matches(topic: str, pattern: str) -> bool:
        """Simple MQTT topic matching with + and # wildcards."""
        topic_parts = topic.split("/")
        pattern_parts = pattern.split("/")
        for i, pp in enumerate(pattern_parts):
            if pp == "#":
                return True
            if i >= len(topic_parts):
                return False
            if pp != "+" and pp != topic_parts[i]:
                return False
        return len(topic_parts) == len(pattern_parts)

    async def stop(self):
        self._running = False
        logger.info("📡 MQTT client stopped")
