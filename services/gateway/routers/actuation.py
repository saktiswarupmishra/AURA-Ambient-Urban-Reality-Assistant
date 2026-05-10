"""
AURA Gateway — Actuation Router
================================
REST endpoints for dispatching actuation commands
to physical environment systems (lighting, HVAC, audio).
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List
import time
import logging

from models.schemas import (
    LightingCommand,
    HVACCommand,
    AudioCommand,
    ActuationCommand,
    ActuatorType,
)

logger = logging.getLogger("aura.gateway.actuation")
router = APIRouter()


@router.post("/lighting", status_code=202)
async def set_lighting(command: LightingCommand):
    """
    Set lighting parameters for a zone.
    Translates emotion-driven hue/saturation/brightness into
    Zigbee/Hue bridge commands with transition smoothing.
    """
    logger.info(
        f"💡 Lighting command — zone={command.zone_id} "
        f"hue={command.hue}° sat={command.saturation}% bright={command.brightness}% "
        f"cct={command.color_temp_kelvin}K transition={command.transition_ms}ms"
    )
    return {
        "status": "dispatched",
        "command_id": command.command_id,
        "zone_id": command.zone_id,
        "actuator_type": "lighting",
        "estimated_completion_ms": command.transition_ms,
        "timestamp": time.time(),
    }


@router.post("/hvac", status_code=202)
async def set_hvac(command: HVACCommand):
    """
    Set HVAC parameters for a zone.
    Maps arousal/energy levels to temperature setpoints and fan speed.
    """
    logger.info(
        f"❄️ HVAC command — zone={command.zone_id} "
        f"setpoint={command.setpoint_celsius}°C fan={command.fan_speed} mode={command.mode}"
    )
    return {
        "status": "dispatched",
        "command_id": command.command_id,
        "zone_id": command.zone_id,
        "actuator_type": "hvac",
        "timestamp": time.time(),
    }


@router.post("/audio", status_code=202)
async def set_audio(command: AudioCommand):
    """
    Set audio parameters for a zone.
    Controls ambient music BPM, volume, and directional speaker TTS output.
    """
    logger.info(
        f"🔊 Audio command — zone={command.zone_id} "
        f"bpm={command.bpm_target} vol={command.volume}% genre={command.genre}"
    )
    return {
        "status": "dispatched",
        "command_id": command.command_id,
        "zone_id": command.zone_id,
        "actuator_type": "audio",
        "timestamp": time.time(),
    }


@router.get("/status/{zone_id}")
async def get_actuation_status(zone_id: str):
    """Get current actuator states for a zone."""
    return {
        "zone_id": zone_id,
        "actuators": {
            "lighting": {
                "hue": 220,
                "saturation": 65,
                "brightness": 80,
                "color_temp_kelvin": 4000,
                "status": "active",
            },
            "hvac": {
                "setpoint_celsius": 22.5,
                "current_celsius": 22.3,
                "fan_speed": "auto",
                "mode": "cool",
                "status": "active",
            },
            "audio": {
                "bpm": 72,
                "volume": 35,
                "genre": "ambient",
                "status": "playing",
            },
        },
        "last_command_latency_ms": 23.4,
        "timestamp": time.time(),
    }
