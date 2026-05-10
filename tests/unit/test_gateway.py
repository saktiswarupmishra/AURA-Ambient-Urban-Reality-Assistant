"""
AURA — Unit Tests for Gateway
"""

import pytest
import time


class TestSchemas:
    """Test Pydantic schema validation."""

    def test_emotion_event_valid(self):
        from models.schemas import EmotionEvent, EmotionLabel
        event = EmotionEvent(
            event_id="test_001",
            zone_id="zone_a",
            jetson_node_id="jetson_01",
            primary_emotion=EmotionLabel.HAPPY,
            emotion_vector={"happy": 0.8, "neutral": 0.1, "sad": 0.05, "angry": 0.02, "fearful": 0.01, "disgusted": 0.01, "surprised": 0.01},
            valence=0.7,
            arousal=0.3,
            confidence=0.92,
            face_count=3,
            inference_latency_ms=12.5,
        )
        assert event.primary_emotion == EmotionLabel.HAPPY
        assert event.valence == 0.7
        assert event.confidence == 0.92

    def test_emotion_event_invalid_valence(self):
        from models.schemas import EmotionEvent, EmotionLabel
        with pytest.raises(Exception):
            EmotionEvent(
                event_id="test_002",
                zone_id="zone_a",
                jetson_node_id="jetson_01",
                primary_emotion=EmotionLabel.HAPPY,
                emotion_vector={},
                valence=2.0,  # Out of range
                arousal=0.3,
                confidence=0.9,
                face_count=1,
                inference_latency_ms=10,
            )

    def test_lighting_command(self):
        from models.schemas import LightingCommand
        cmd = LightingCommand(
            command_id="cmd_001",
            zone_id="zone_a",
            hue=220, saturation=65, brightness=80,
            color_temp_kelvin=4000, transition_ms=500,
        )
        assert cmd.hue == 220
        assert cmd.actuator_type.value == "lighting"

    def test_zone_state(self):
        from models.schemas import ZoneState, ZoneType, EmotionLabel
        zone = ZoneState(
            zone_id="zone_test",
            zone_name="Test Zone",
            zone_type=ZoneType.OPEN_OFFICE,
            occupant_count=5,
            dominant_emotion=EmotionLabel.NEUTRAL,
        )
        assert zone.zone_id == "zone_test"
        assert zone.occupant_count == 5


class TestActuationEngine:
    """Test emotion-to-command mapping."""

    def test_emotion_to_commands(self):
        import asyncio
        from services.actuation_engine import ActuationEngine
        from models.schemas import EmotionEvent, EmotionLabel
        from config import settings

        engine = ActuationEngine(settings)
        event = EmotionEvent(
            event_id="test_emo", zone_id="zone_a",
            jetson_node_id="j01", primary_emotion=EmotionLabel.HAPPY,
            emotion_vector={"happy": 0.8}, valence=0.7, arousal=0.3,
            confidence=0.9, face_count=2, inference_latency_ms=10,
        )
        commands = asyncio.get_event_loop().run_until_complete(
            engine.emotion_to_commands(event)
        )
        assert len(commands) == 3  # lighting, hvac, audio
        assert commands[0].actuator_type.value == "lighting"


class TestWebSocketManager:
    """Test WebSocket connection manager."""

    def test_connection_count(self):
        from services.websocket_manager import WebSocketManager
        manager = WebSocketManager()
        assert manager.active_connections == 0


class TestPresenceMesh:
    """Test presence mesh fusion engine."""

    def test_radar_clustering(self):
        import sys
        sys.path.insert(0, "../../ml/models")
        from presence_mesh import PresenceMeshEngine, RadarDetection

        engine = PresenceMeshEngine("zone_test", {"x": 0, "z": 0, "w": 10, "d": 10})
        detections = [
            RadarDetection(x=1.0, y=0.5, z=1.0, velocity=0.1, snr=15),
            RadarDetection(x=1.2, y=0.5, z=1.1, velocity=0.05, snr=18),
            RadarDetection(x=5.0, y=0.5, z=5.0, velocity=0.0, snr=12),
            RadarDetection(x=5.1, y=0.5, z=5.2, velocity=0.02, snr=14),
        ]
        occupants = engine.process_radar_frame(detections)
        assert len(occupants) == 2  # Two clusters

    def test_occupancy_count(self):
        import sys
        sys.path.insert(0, "../../ml/models")
        from presence_mesh import PresenceMeshEngine

        engine = PresenceMeshEngine("zone_test", {})
        occ = engine.get_occupancy()
        assert occ["count"] == 0
        assert occ["zone_id"] == "zone_test"
