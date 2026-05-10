"""
AURA ML — Presence Mesh Fusion Engine
=======================================
Fuses mmWave radar point clouds with BLE RSSI triangulation
for anonymous occupancy detection and spatial positioning.
"""

import math
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
import time


@dataclass
class RadarDetection:
    """Single mmWave radar detection point."""
    x: float           # meters
    y: float           # meters (height)
    z: float           # meters
    velocity: float    # m/s (Doppler)
    snr: float         # signal-to-noise ratio
    timestamp: float = field(default_factory=time.time)


@dataclass
class BLEDetection:
    """BLE beacon RSSI detection."""
    beacon_id: str
    rssi: float         # dBm
    tx_power: float     # dBm at 1m
    scanner_id: str
    scanner_pos: Tuple[float, float, float]
    timestamp: float = field(default_factory=time.time)


@dataclass
class OccupantPosition:
    """Fused anonymous occupant position."""
    token: str           # Anonymous spatial token (rotated hourly)
    x: float
    y: float
    z: float
    confidence: float
    source: str          # "radar", "ble", "fused"
    velocity: float = 0.0
    last_seen: float = field(default_factory=time.time)


class PresenceMeshEngine:
    """
    Fuses mmWave radar and BLE triangulation for anonymous
    presence detection. Zero camera dependency — suitable for
    private zones (meeting rooms, wellness areas).
    """

    def __init__(self, zone_id: str, zone_bounds: Dict):
        self.zone_id = zone_id
        self.bounds = zone_bounds
        self._occupants: Dict[str, OccupantPosition] = {}
        self._token_counter = 0
        self._ble_scanners: Dict[str, Tuple[float, float, float]] = {}

    def process_radar_frame(self, detections: List[RadarDetection]) -> List[OccupantPosition]:
        """Process a radar point cloud frame and update occupant positions."""
        clusters = self._cluster_radar_points(detections)
        results = []

        for cluster in clusters:
            centroid = self._compute_centroid(cluster)
            token = self._find_or_create_token(centroid)
            occupant = OccupantPosition(
                token=token,
                x=centroid[0], y=centroid[1], z=centroid[2],
                confidence=min(1.0, len(cluster) * 0.15),
                source="radar",
                velocity=sum(d.velocity for d in cluster) / len(cluster),
            )
            self._occupants[token] = occupant
            results.append(occupant)

        return results

    def process_ble_detections(self, detections: List[BLEDetection]) -> List[OccupantPosition]:
        """Triangulate BLE beacon positions using RSSI values."""
        beacon_groups: Dict[str, List[BLEDetection]] = {}
        for det in detections:
            beacon_groups.setdefault(det.beacon_id, []).append(det)

        results = []
        for beacon_id, dets in beacon_groups.items():
            if len(dets) >= 3:
                pos = self._trilaterate(dets)
                if pos:
                    token = self._find_or_create_token(pos)
                    occupant = OccupantPosition(
                        token=token,
                        x=pos[0], y=pos[1], z=pos[2],
                        confidence=0.7,
                        source="ble",
                    )
                    self._occupants[token] = occupant
                    results.append(occupant)

        return results

    def get_occupancy(self) -> Dict:
        """Get current zone occupancy summary."""
        self._prune_stale()
        return {
            "zone_id": self.zone_id,
            "count": len(self._occupants),
            "positions": [
                {"x": o.x, "y": o.y, "z": o.z, "token": o.token, "confidence": o.confidence}
                for o in self._occupants.values()
            ],
            "timestamp": time.time(),
        }

    def _cluster_radar_points(self, points: List[RadarDetection], eps: float = 0.8):
        """Simple DBSCAN-style clustering of radar points."""
        if not points:
            return []
        clusters = [[points[0]]]
        for p in points[1:]:
            placed = False
            for cluster in clusters:
                cx, cz = cluster[0].x, cluster[0].z
                if math.sqrt((p.x - cx) ** 2 + (p.z - cz) ** 2) < eps:
                    cluster.append(p)
                    placed = True
                    break
            if not placed:
                clusters.append([p])
        return [c for c in clusters if len(c) >= 2]

    def _compute_centroid(self, points: List[RadarDetection]):
        n = len(points)
        return (
            sum(p.x for p in points) / n,
            sum(p.y for p in points) / n,
            sum(p.z for p in points) / n,
        )

    def _find_or_create_token(self, pos: Tuple, threshold: float = 1.5) -> str:
        for token, occ in self._occupants.items():
            dist = math.sqrt((pos[0] - occ.x)**2 + (pos[2] - occ.z)**2)
            if dist < threshold:
                return token
        self._token_counter += 1
        return f"anon_{self._token_counter:04d}"

    def _trilaterate(self, dets: List[BLEDetection]):
        """Estimate position from 3+ RSSI measurements."""
        positions = []
        for d in dets[:3]:
            dist = self._rssi_to_distance(d.rssi, d.tx_power)
            positions.append((d.scanner_pos, dist))
        if len(positions) >= 3:
            # Simplified — returns weighted average
            total_w = sum(1 / max(d, 0.1) for _, d in positions)
            x = sum(p[0] / max(d, 0.1) for p, d in positions) / total_w
            y = 0.0
            z = sum(p[2] / max(d, 0.1) for p, d in positions) / total_w
            return (x, y, z)
        return None

    def _rssi_to_distance(self, rssi: float, tx_power: float, n: float = 2.5) -> float:
        return 10 ** ((tx_power - rssi) / (10 * n))

    def _prune_stale(self, max_age: float = 30.0):
        now = time.time()
        stale = [t for t, o in self._occupants.items() if now - o.last_seen > max_age]
        for t in stale:
            del self._occupants[t]
