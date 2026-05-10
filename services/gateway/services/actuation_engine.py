"""
AURA Gateway — Actuation Engine
Maps emotion vectors to physical environment commands.
"""

import logging
from typing import List
from config import Settings
from models.schemas import (
    EmotionEvent, EmotionLabel, ActuationCommand,
    LightingCommand, HVACCommand, AudioCommand,
)

logger = logging.getLogger("aura.gateway.actuation")

# Emotion → Lighting mapping (hue°, saturation%, brightness%, CCT K)
EMOTION_LIGHTING_MAP = {
    EmotionLabel.HAPPY:     (45, 70, 85, 4500),
    EmotionLabel.SAD:       (220, 40, 60, 3500),
    EmotionLabel.ANGRY:     (0, 30, 70, 4000),
    EmotionLabel.FEARFUL:   (200, 35, 65, 3800),
    EmotionLabel.DISGUSTED: (150, 30, 65, 4000),
    EmotionLabel.SURPRISED: (280, 60, 80, 5000),
    EmotionLabel.NEUTRAL:   (210, 50, 75, 4200),
}

# Emotion → Audio BPM mapping
EMOTION_BPM_MAP = {
    EmotionLabel.HAPPY: 110,
    EmotionLabel.SAD: 60,
    EmotionLabel.ANGRY: 70,
    EmotionLabel.FEARFUL: 65,
    EmotionLabel.DISGUSTED: 68,
    EmotionLabel.SURPRISED: 95,
    EmotionLabel.NEUTRAL: 72,
}


class ActuationEngine:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def emotion_to_commands(self, event: EmotionEvent) -> List[ActuationCommand]:
        """Map emotion event to actuation commands."""
        commands = []
        emotion = event.primary_emotion

        # Lighting
        hue, sat, bright, cct = EMOTION_LIGHTING_MAP.get(
            emotion, (210, 50, 75, 4200)
        )
        commands.append(LightingCommand(
            command_id=f"cmd_light_{event.event_id}",
            zone_id=event.zone_id,
            hue=hue, saturation=sat, brightness=bright,
            color_temp_kelvin=cct, transition_ms=800,
        ))

        # HVAC — arousal-based
        setpoint = 22.0 + (event.arousal * -1.5)
        commands.append(HVACCommand(
            command_id=f"cmd_hvac_{event.event_id}",
            zone_id=event.zone_id,
            setpoint_celsius=max(18, min(28, setpoint)),
            fan_speed="auto",
        ))

        # Audio
        bpm = EMOTION_BPM_MAP.get(emotion, 72)
        commands.append(AudioCommand(
            command_id=f"cmd_audio_{event.event_id}",
            zone_id=event.zone_id,
            bpm_target=bpm, volume=35,
            genre="ambient" if event.arousal < 0 else "upbeat",
        ))

        return commands

    async def dispatch(self, command: ActuationCommand):
        """Dispatch command to physical actuator."""
        logger.info(f"⚡ Dispatching {command.actuator_type} → {command.zone_id}")
