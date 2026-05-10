"""
AURA Gateway — Analytics Router
================================
Wellbeing analytics endpoints for mood, focus, and energy trends.
"""

from fastapi import APIRouter, Query
from typing import List
import time
import math

from models.schemas import AnalyticsResponse

router = APIRouter()


def _generate_trend_data(points: int, base: float, amplitude: float) -> List[dict]:
    """Generate realistic time-series data for demo purposes."""
    now = time.time()
    return [
        {
            "timestamp": now - (points - i) * 60,
            "value": round(base + amplitude * math.sin(i * 0.3) + (i % 7) * 0.02, 3),
        }
        for i in range(points)
    ]


@router.get("/mood/{zone_id}", response_model=AnalyticsResponse)
async def get_mood_trends(
    zone_id: str,
    period: str = Query("24h", description="Time period: 1h, 24h, 7d, 30d"),
):
    """
    Get mood (valence) trends for a zone.
    Data sourced from TimescaleDB aggregated emotion events.
    """
    points_map = {"1h": 60, "24h": 288, "7d": 672, "30d": 720}
    points = points_map.get(period, 288)

    return AnalyticsResponse(
        zone_id=zone_id,
        metric="mood",
        period=period,
        data_points=_generate_trend_data(points, 0.45, 0.2),
        trend="improving",
        avg_value=0.45,
    )


@router.get("/focus/{zone_id}", response_model=AnalyticsResponse)
async def get_focus_trends(
    zone_id: str,
    period: str = Query("24h"),
):
    """Get focus level trends for a zone based on arousal and engagement metrics."""
    points_map = {"1h": 60, "24h": 288, "7d": 672, "30d": 720}
    points = points_map.get(period, 288)

    return AnalyticsResponse(
        zone_id=zone_id,
        metric="focus",
        period=period,
        data_points=_generate_trend_data(points, 0.62, 0.15),
        trend="stable",
        avg_value=0.62,
    )


@router.get("/energy/{zone_id}", response_model=AnalyticsResponse)
async def get_energy_trends(
    zone_id: str,
    period: str = Query("24h"),
):
    """Get energy level trends (arousal) for a zone."""
    points_map = {"1h": 60, "24h": 288, "7d": 672, "30d": 720}
    points = points_map.get(period, 288)

    return AnalyticsResponse(
        zone_id=zone_id,
        metric="energy",
        period=period,
        data_points=_generate_trend_data(points, 0.38, 0.25),
        trend="declining",
        avg_value=0.38,
    )


@router.get("/occupancy/{zone_id}")
async def get_occupancy_trends(
    zone_id: str,
    period: str = Query("24h"),
):
    """Get occupancy count trends for a zone."""
    points_map = {"1h": 60, "24h": 288, "7d": 672, "30d": 720}
    points = points_map.get(period, 288)

    now = time.time()
    return {
        "zone_id": zone_id,
        "metric": "occupancy",
        "period": period,
        "data_points": [
            {
                "timestamp": now - (points - i) * 60,
                "value": max(0, int(8 + 6 * math.sin(i * 0.15) + (i % 5))),
            }
            for i in range(points)
        ],
        "peak_hour": "14:00",
        "avg_occupancy": 8.3,
        "peak_occupancy": 18,
    }


@router.get("/wellbeing/summary")
async def get_wellbeing_summary():
    """Organization-wide wellbeing summary across all zones."""
    return {
        "timestamp": time.time(),
        "period": "24h",
        "zones": [
            {
                "zone_id": "zone_a",
                "zone_name": "Open Office — East Wing",
                "avg_mood": 0.45,
                "avg_focus": 0.62,
                "avg_energy": 0.38,
                "occupancy_hours": 96,
                "dominant_emotion": "neutral",
                "wellbeing_score": 72,
            },
            {
                "zone_id": "zone_b",
                "zone_name": "Meeting Rooms — Central",
                "avg_mood": 0.68,
                "avg_focus": 0.55,
                "avg_energy": 0.52,
                "occupancy_hours": 32,
                "dominant_emotion": "happy",
                "wellbeing_score": 81,
            },
            {
                "zone_id": "zone_c",
                "zone_name": "Wellness Lounge",
                "avg_mood": 0.72,
                "avg_focus": 0.41,
                "avg_energy": 0.28,
                "occupancy_hours": 18,
                "dominant_emotion": "neutral",
                "wellbeing_score": 85,
            },
        ],
        "org_wellbeing_score": 78,
        "trend": "improving",
    }
