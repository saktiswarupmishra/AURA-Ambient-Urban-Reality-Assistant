"""
AURA Gateway — WebSocket Connection Manager
"""

import logging
from typing import Dict, Set, List
from fastapi import WebSocket

logger = logging.getLogger("aura.gateway.websocket")


class WebSocketManager:
    def __init__(self):
        self._connections: Set[WebSocket] = set()
        self._zone_subs: Dict[str, Set[WebSocket]] = {}
        self._channels: Dict[str, Set[WebSocket]] = {}

    @property
    def active_connections(self) -> int:
        return len(self._connections)

    async def connect(self, websocket: WebSocket, channel: str = "default"):
        await websocket.accept()
        self._connections.add(websocket)
        self._channels.setdefault(channel, set()).add(websocket)

    def disconnect(self, websocket: WebSocket, channel: str = "default"):
        self._connections.discard(websocket)
        for subs in self._zone_subs.values():
            subs.discard(websocket)
        if channel in self._channels:
            self._channels[channel].discard(websocket)

    def subscribe(self, websocket: WebSocket, zone_ids: List[str]):
        for zid in zone_ids:
            self._zone_subs.setdefault(zid, set()).add(websocket)

    async def broadcast_to_zone(self, zone_id: str, message: dict):
        dead = set()
        for ws in self._zone_subs.get(zone_id, set()):
            try:
                await ws.send_json(message)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self.disconnect(ws)

    async def broadcast_to_channel(self, channel: str, message: dict):
        dead = set()
        for ws in self._channels.get(channel, set()):
            try:
                await ws.send_json(message)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self.disconnect(ws, channel)

    async def broadcast_all(self, message: dict):
        dead = set()
        for ws in self._connections:
            try:
                await ws.send_json(message)
            except Exception:
                dead.add(ws)
        for ws in dead:
            self.disconnect(ws)
