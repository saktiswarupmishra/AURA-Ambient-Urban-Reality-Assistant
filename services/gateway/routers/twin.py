"""
AURA Gateway — Digital Twin Router
====================================
Endpoints for 3D Digital Twin state synchronization.
"""

from fastapi import APIRouter
from typing import List
import time

from models.schemas import TwinStateResponse, ZoneState, ZoneType, EmotionLabel

router = APIRouter()


@router.get("/state", response_model=TwinStateResponse)
async def get_twin_state():
    """
    Get complete Digital Twin state for initial 3D scene render.
    Includes all zone states, occupant positions, actuator statuses,
    and system health indicators.
    """
    return TwinStateResponse(
        timestamp=time.time(),
        zones=[
            ZoneState(
                zone_id="zone_a",
                zone_name="Open Office — East Wing",
                zone_type=ZoneType.OPEN_OFFICE,
                occupant_count=12,
                dominant_emotion=EmotionLabel.NEUTRAL,
                avg_valence=0.3,
                avg_arousal=0.2,
                jetson_node_id="jetson_01",
            ),
            ZoneState(
                zone_id="zone_b",
                zone_name="Meeting Rooms — Central",
                zone_type=ZoneType.MEETING_ROOM,
                occupant_count=4,
                dominant_emotion=EmotionLabel.HAPPY,
                avg_valence=0.7,
                avg_arousal=0.5,
                jetson_node_id="jetson_02",
            ),
            ZoneState(
                zone_id="zone_c",
                zone_name="Wellness Lounge",
                zone_type=ZoneType.WELLNESS,
                occupant_count=3,
                dominant_emotion=EmotionLabel.NEUTRAL,
                avg_valence=0.5,
                avg_arousal=-0.3,
                jetson_node_id="jetson_03",
            ),
        ],
        occupant_positions=[
            {"x": 2.1, "y": 0.0, "z": 3.4, "zone_id": "zone_a", "token": "anon_001"},
            {"x": 5.6, "y": 0.0, "z": 1.2, "zone_id": "zone_a", "token": "anon_002"},
            {"x": 8.3, "y": 0.0, "z": 4.7, "zone_id": "zone_a", "token": "anon_003"},
            {"x": 12.0, "y": 0.0, "z": 2.5, "zone_id": "zone_b", "token": "anon_004"},
            {"x": 13.1, "y": 0.0, "z": 3.1, "zone_id": "zone_b", "token": "anon_005"},
            {"x": 18.5, "y": 0.0, "z": 5.0, "zone_id": "zone_c", "token": "anon_006"},
        ],
        actuator_states=[
            {"zone_id": "zone_a", "type": "lighting", "hue": 220, "brightness": 75, "status": "active"},
            {"zone_id": "zone_a", "type": "hvac", "setpoint": 22.5, "status": "active"},
            {"zone_id": "zone_a", "type": "audio", "bpm": 68, "volume": 30, "status": "playing"},
            {"zone_id": "zone_b", "type": "lighting", "hue": 35, "brightness": 85, "status": "active"},
            {"zone_id": "zone_b", "type": "hvac", "setpoint": 22.0, "status": "active"},
            {"zone_id": "zone_c", "type": "lighting", "hue": 270, "brightness": 40, "status": "active"},
            {"zone_id": "zone_c", "type": "audio", "bpm": 60, "volume": 25, "status": "playing"},
        ],
        system_health={
            "gateway": "healthy",
            "kafka": "healthy",
            "redis": "healthy",
            "timescaledb": "healthy",
            "jetson_01": "healthy",
            "jetson_02": "healthy",
            "jetson_03": "healthy",
        },
    )


@router.get("/floor-plan")
async def get_floor_plan():
    """
    Get floor plan geometry for Digital Twin 3D rendering.
    Returns zone boundaries, wall positions, and fixture locations.
    """
    return {
        "building_id": "hq_main",
        "floor": 3,
        "dimensions": {"width": 25.0, "depth": 15.0, "height": 3.0},
        "zones": [
            {
                "zone_id": "zone_a",
                "name": "Open Office — East Wing",
                "bounds": {"x": 0, "z": 0, "width": 10, "depth": 8},
                "color": "#3b82f6",
                "fixtures": {
                    "cameras": 3,
                    "radars": 2,
                    "ble_beacons": 4,
                    "lights": 12,
                    "speakers": 4,
                    "hvac_vents": 2,
                },
            },
            {
                "zone_id": "zone_b",
                "name": "Meeting Rooms — Central",
                "bounds": {"x": 10, "z": 0, "width": 7, "depth": 8},
                "color": "#8b5cf6",
                "fixtures": {
                    "cameras": 0,
                    "radars": 3,
                    "ble_beacons": 6,
                    "lights": 8,
                    "speakers": 2,
                    "hvac_vents": 2,
                },
            },
            {
                "zone_id": "zone_c",
                "name": "Wellness Lounge",
                "bounds": {"x": 17, "z": 0, "width": 8, "depth": 8},
                "color": "#06b6d4",
                "fixtures": {
                    "cameras": 1,
                    "radars": 2,
                    "ble_beacons": 4,
                    "lights": 6,
                    "speakers": 6,
                    "hvac_vents": 1,
                },
            },
        ],
        "walls": [
            {"start": {"x": 0, "z": 0}, "end": {"x": 25, "z": 0}},
            {"start": {"x": 25, "z": 0}, "end": {"x": 25, "z": 8}},
            {"start": {"x": 25, "z": 8}, "end": {"x": 0, "z": 8}},
            {"start": {"x": 0, "z": 8}, "end": {"x": 0, "z": 0}},
            {"start": {"x": 10, "z": 0}, "end": {"x": 10, "z": 8}},
            {"start": {"x": 17, "z": 0}, "end": {"x": 17, "z": 8}},
        ],
    }
