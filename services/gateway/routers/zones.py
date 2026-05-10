"""
AURA Gateway — Zones Router
============================
Zone management and real-time zone state queries.
"""

from fastapi import APIRouter, HTTPException
from typing import List
import time

from models.schemas import ZoneState, ZoneType, EmotionLabel

router = APIRouter()

# ─── Mock Zone Registry (replaced by Redis in production) ─────────
ZONES = {
    "zone_a": ZoneState(
        zone_id="zone_a",
        zone_name="Open Office — East Wing",
        zone_type=ZoneType.OPEN_OFFICE,
        occupant_count=12,
        dominant_emotion=EmotionLabel.NEUTRAL,
        avg_valence=0.3,
        avg_arousal=0.2,
        lighting={"hue": 220, "brightness": 75, "cct": 4500},
        hvac={"setpoint": 22.5, "mode": "auto"},
        audio={"bpm": 68, "volume": 30, "genre": "lo-fi"},
        jetson_node_id="jetson_01",
    ),
    "zone_b": ZoneState(
        zone_id="zone_b",
        zone_name="Meeting Rooms — Central",
        zone_type=ZoneType.MEETING_ROOM,
        occupant_count=4,
        dominant_emotion=EmotionLabel.HAPPY,
        avg_valence=0.7,
        avg_arousal=0.5,
        lighting={"hue": 35, "brightness": 85, "cct": 4000},
        hvac={"setpoint": 22.0, "mode": "auto"},
        audio={"bpm": 0, "volume": 0, "genre": "none"},
        jetson_node_id="jetson_02",
    ),
    "zone_c": ZoneState(
        zone_id="zone_c",
        zone_name="Wellness Lounge",
        zone_type=ZoneType.WELLNESS,
        occupant_count=3,
        dominant_emotion=EmotionLabel.NEUTRAL,
        avg_valence=0.5,
        avg_arousal=-0.3,
        lighting={"hue": 270, "brightness": 40, "cct": 2700},
        hvac={"setpoint": 23.0, "mode": "heat"},
        audio={"bpm": 60, "volume": 25, "genre": "ambient"},
        jetson_node_id="jetson_03",
    ),
}


@router.get("/", response_model=List[ZoneState])
async def list_zones():
    """List all registered zones with current state."""
    return list(ZONES.values())


@router.get("/{zone_id}", response_model=ZoneState)
async def get_zone(zone_id: str):
    """Get detailed state for a specific zone."""
    if zone_id not in ZONES:
        raise HTTPException(status_code=404, detail=f"Zone '{zone_id}' not found")
    return ZONES[zone_id]


@router.get("/{zone_id}/history")
async def get_zone_history(zone_id: str, period: str = "24h"):
    """Get historical state for a zone from TimescaleDB."""
    if zone_id not in ZONES:
        raise HTTPException(status_code=404, detail=f"Zone '{zone_id}' not found")
    return {
        "zone_id": zone_id,
        "period": period,
        "data_points": 1440,
        "summary": {
            "avg_occupancy": 8.3,
            "peak_occupancy": 18,
            "dominant_emotion": "neutral",
            "avg_valence": 0.35,
        },
        "timestamp": time.time(),
    }
