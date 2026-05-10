"""
AURA IoT — Actuator Drivers
==============================
Drivers for physical environment control:
Philips Hue, Zigbee, HVAC, and directional speakers.
"""

import asyncio
import logging
import time
from abc import ABC, abstractmethod
from typing import Dict, Optional

logger = logging.getLogger("aura.iot.actuators")


class BaseActuator(ABC):
    """Abstract base class for all actuators."""

    def __init__(self, actuator_id: str, zone_id: str):
        self.actuator_id = actuator_id
        self.zone_id = zone_id
        self.state: Dict = {}
        self.last_command_time: float = 0

    @abstractmethod
    async def execute(self, command: Dict) -> Dict:
        """Execute an actuation command."""
        pass

    async def get_status(self) -> Dict:
        return {
            "actuator_id": self.actuator_id,
            "zone_id": self.zone_id,
            "state": self.state,
            "last_command_time": self.last_command_time,
        }


class PhilipsHueLight(BaseActuator):
    """Philips Hue lighting control via Bridge API."""

    def __init__(self, actuator_id: str, zone_id: str, bridge_ip: str, light_ids: list):
        super().__init__(actuator_id, zone_id)
        self.bridge_ip = bridge_ip
        self.light_ids = light_ids
        self.state = {"on": True, "brightness": 75, "hue": 210, "saturation": 50, "cct": 4000}

    async def execute(self, command: Dict) -> Dict:
        """Set lighting via Hue Bridge API."""
        start = time.time()
        self.state.update({
            "brightness": command.get("brightness", self.state["brightness"]),
            "hue": command.get("hue", self.state["hue"]),
            "saturation": command.get("saturation", self.state["saturation"]),
            "cct": command.get("color_temp_kelvin", self.state["cct"]),
        })
        self.last_command_time = time.time()

        # In production: HTTP PUT to Hue Bridge
        # async with httpx.AsyncClient() as client:
        #     await client.put(f"http://{self.bridge_ip}/api/...", json=hue_payload)

        latency = (time.time() - start) * 1000
        logger.info(f"💡 Hue light set — zone={self.zone_id} bright={self.state['brightness']}% {latency:.1f}ms")
        return {"status": "ok", "latency_ms": latency, **self.state}


class ZigbeeDevice(BaseActuator):
    """Generic Zigbee device control via Zigbee2MQTT bridge."""

    def __init__(self, actuator_id: str, zone_id: str, ieee_address: str):
        super().__init__(actuator_id, zone_id)
        self.ieee_address = ieee_address

    async def execute(self, command: Dict) -> Dict:
        start = time.time()
        self.state.update(command)
        self.last_command_time = time.time()
        latency = (time.time() - start) * 1000
        logger.info(f"📻 Zigbee command — {self.ieee_address}: {command}")
        return {"status": "ok", "latency_ms": latency}


class HVACController(BaseActuator):
    """HVAC zone control via BACnet or Modbus."""

    def __init__(self, actuator_id: str, zone_id: str):
        super().__init__(actuator_id, zone_id)
        self.state = {"setpoint": 22.0, "mode": "auto", "fan_speed": "auto", "current_temp": 22.0}

    async def execute(self, command: Dict) -> Dict:
        start = time.time()
        self.state.update({
            "setpoint": command.get("setpoint_celsius", self.state["setpoint"]),
            "mode": command.get("mode", self.state["mode"]),
            "fan_speed": command.get("fan_speed", self.state["fan_speed"]),
        })
        self.last_command_time = time.time()
        latency = (time.time() - start) * 1000
        logger.info(f"❄️ HVAC set — zone={self.zone_id} setpoint={self.state['setpoint']}°C")
        return {"status": "ok", "latency_ms": latency, **self.state}


class DirectionalSpeaker(BaseActuator):
    """Directional speaker for spatial audio and TTS."""

    def __init__(self, actuator_id: str, zone_id: str):
        super().__init__(actuator_id, zone_id)
        self.state = {"volume": 30, "playing": False, "source": "ambient"}

    async def execute(self, command: Dict) -> Dict:
        start = time.time()
        self.state.update({
            "volume": command.get("volume", self.state["volume"]),
            "playing": True,
            "source": command.get("genre", "ambient"),
        })
        if command.get("tts_text"):
            logger.info(f"🔊 TTS: '{command['tts_text']}' → speaker {self.actuator_id}")
        self.last_command_time = time.time()
        latency = (time.time() - start) * 1000
        return {"status": "ok", "latency_ms": latency, **self.state}
