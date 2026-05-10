"""
AURA Gateway — Pydantic Schemas
================================
Data models for all events, commands, and API responses
flowing through the AURA pipeline.
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from enum import Enum
import time


# ─── Enums ────────────────────────────────────────────────────────

class EmotionLabel(str, Enum):
    """7-class emotion labels from DeepFace AffectNet model."""
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    FEARFUL = "fearful"
    DISGUSTED = "disgusted"
    SURPRISED = "surprised"
    NEUTRAL = "neutral"


class ZoneType(str, Enum):
    """Zone classification for privacy-aware sensor configuration."""
    OPEN_OFFICE = "open_office"       # Full sensor suite (cameras allowed)
    MEETING_ROOM = "meeting_room"     # Radar + BLE only (no cameras)
    WELLNESS = "wellness"             # Limited sensors, opt-in only
    COMMON_AREA = "common_area"       # Full sensor suite
    PRIVATE_OFFICE = "private_office" # Radar only, minimal tracking
    ENTRANCE = "entrance"             # Camera + BLE for access control


class ActuatorType(str, Enum):
    """Types of physical actuators in the environment."""
    LIGHTING = "lighting"
    HVAC = "hvac"
    AUDIO = "audio"
    DISPLAY = "display"
    SPEAKER = "directional_speaker"


# ─── Sensor Events ───────────────────────────────────────────────

class EmotionEvent(BaseModel):
    """
    Emotion inference result from a Jetson node.
    Contains ONLY derived vectors — no raw biometric data.
    """
    event_id: str = Field(..., description="Unique event identifier")
    zone_id: str = Field(..., description="Source zone identifier")
    jetson_node_id: str = Field(..., description="Inference node that produced this event")
    primary_emotion: EmotionLabel = Field(..., description="Dominant emotion class")
    emotion_vector: Dict[str, float] = Field(
        ...,
        description="Probability distribution over 7 emotion classes",
        json_schema_extra={"example": {"happy": 0.72, "neutral": 0.18, "sad": 0.05, "angry": 0.02, "fearful": 0.01, "disgusted": 0.01, "surprised": 0.01}},
    )
    valence: float = Field(..., ge=-1.0, le=1.0, description="Pleasure dimension (-1 negative, +1 positive)")
    arousal: float = Field(..., ge=-1.0, le=1.0, description="Energy dimension (-1 calm, +1 excited)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence score")
    face_count: int = Field(..., ge=0, description="Number of faces detected in frame")
    inference_latency_ms: float = Field(..., description="Inference time on Jetson (ms)")
    timestamp: float = Field(default_factory=time.time)

    class Config:
        json_schema_extra = {
            "example": {
                "event_id": "evt_emo_a1b2c3",
                "zone_id": "zone_a_open_office",
                "jetson_node_id": "jetson_01",
                "primary_emotion": "happy",
                "emotion_vector": {"happy": 0.72, "neutral": 0.18, "sad": 0.05, "angry": 0.02, "fearful": 0.01, "disgusted": 0.01, "surprised": 0.01},
                "valence": 0.65,
                "arousal": 0.3,
                "confidence": 0.89,
                "face_count": 4,
                "inference_latency_ms": 12.3,
                "timestamp": 1717200000.0,
            }
        }


class OccupancyEvent(BaseModel):
    """
    Presence Mesh event from mmWave radar + BLE triangulation.
    Anonymous — no identifying information, only spatial tokens.
    """
    event_id: str
    zone_id: str
    occupant_count: int = Field(..., ge=0, description="Total anonymous occupants detected")
    anonymous_positions: List[Dict[str, float]] = Field(
        default_factory=list,
        description="List of {x, y, z} positions as anonymous spatial tokens",
    )
    radar_detections: int = Field(0, description="mmWave radar point count")
    ble_detections: int = Field(0, description="BLE beacon detections")
    fusion_confidence: float = Field(..., ge=0.0, le=1.0)
    timestamp: float = Field(default_factory=time.time)


class VoiceIntentEvent(BaseModel):
    """
    Voice assistant intent from on-device Whisper + LangChain.
    Contains transcribed text and parsed intent — no raw audio stored.
    """
    event_id: str
    zone_id: str
    transcript: str = Field(..., description="Whisper-transcribed text")
    intent: str = Field(..., description="LangChain-parsed intent category")
    entities: Dict[str, str] = Field(default_factory=dict)
    confidence: float = Field(..., ge=0.0, le=1.0)
    response_text: str = Field("", description="Generated response for TTS")
    target_speaker_id: str = Field("", description="Nearest directional speaker ID")
    timestamp: float = Field(default_factory=time.time)


# ─── Actuation Commands ──────────────────────────────────────────

class ActuationCommand(BaseModel):
    """Base actuation command dispatched to physical actuators."""
    command_id: str
    zone_id: str
    actuator_type: ActuatorType
    priority: int = Field(default=5, ge=1, le=10, description="1=lowest, 10=critical")
    timestamp: float = Field(default_factory=time.time)


class LightingCommand(ActuationCommand):
    """
    Lighting actuation command.
    Controls hue, saturation, brightness, and correlated color temperature.
    """
    actuator_type: ActuatorType = ActuatorType.LIGHTING
    hue: float = Field(..., ge=0, le=360, description="Hue in degrees (0-360)")
    saturation: float = Field(..., ge=0, le=100, description="Saturation percentage")
    brightness: float = Field(..., ge=0, le=100, description="Brightness percentage")
    color_temp_kelvin: int = Field(4000, ge=2700, le=6500, description="CCT in Kelvin")
    transition_ms: int = Field(500, description="Transition duration in ms")


class HVACCommand(ActuationCommand):
    """HVAC actuation command for zone temperature control."""
    actuator_type: ActuatorType = ActuatorType.HVAC
    setpoint_celsius: float = Field(..., ge=18, le=28)
    fan_speed: str = Field("auto", description="auto, low, medium, high")
    mode: str = Field("auto", description="auto, heat, cool, fan_only")


class AudioCommand(ActuationCommand):
    """Audio actuation command for ambient music and spatial voice."""
    actuator_type: ActuatorType = ActuatorType.AUDIO
    bpm_target: Optional[int] = Field(None, ge=60, le=180, description="Target BPM for ambient music")
    volume: float = Field(..., ge=0, le=100)
    genre: Optional[str] = Field(None, description="Music genre preference")
    tts_text: Optional[str] = Field(None, description="Text-to-speech output")
    speaker_id: Optional[str] = Field(None, description="Target directional speaker")


# ─── Zone State ───────────────────────────────────────────────────

class ZoneState(BaseModel):
    """Complete state snapshot of a single zone."""
    zone_id: str
    zone_name: str
    zone_type: ZoneType
    occupant_count: int = 0
    dominant_emotion: Optional[EmotionLabel] = None
    avg_valence: float = 0.0
    avg_arousal: float = 0.0
    lighting: Optional[Dict] = None
    hvac: Optional[Dict] = None
    audio: Optional[Dict] = None
    jetson_node_id: str = ""
    last_updated: float = Field(default_factory=time.time)


# ─── API Responses ────────────────────────────────────────────────

class HealthResponse(BaseModel):
    """System health check response."""
    status: str
    pipeline: str
    timestamp: float
    components: Dict[str, str]


class SystemMetrics(BaseModel):
    """System-wide performance metrics."""
    avg_latency_ms: float
    p99_latency_ms: float
    events_per_second: int
    active_zones: int
    connected_clients: int
    active_jetson_nodes: int
    uptime_seconds: int


class AnalyticsResponse(BaseModel):
    """Wellbeing analytics response with time-series data."""
    zone_id: str
    metric: str  # mood, focus, energy
    period: str  # 1h, 24h, 7d, 30d
    data_points: List[Dict[str, float]]  # [{timestamp, value}, ...]
    trend: str  # improving, stable, declining
    avg_value: float


class TwinStateResponse(BaseModel):
    """Complete Digital Twin state for 3D rendering."""
    timestamp: float
    zones: List[ZoneState]
    occupant_positions: List[Dict[str, float]]
    actuator_states: List[Dict]
    system_health: Dict[str, str]
