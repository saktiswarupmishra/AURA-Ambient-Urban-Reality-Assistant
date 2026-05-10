"""
AURA IoT — Sensor Drivers
===========================
Abstract base + concrete implementations for
camera, mmWave radar, BLE beacon, and environmental sensors.
"""

import asyncio
import time
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger("aura.iot.sensors")


@dataclass
class SensorReading:
    sensor_id: str
    sensor_type: str
    zone_id: str
    value: Dict
    timestamp: float
    quality: float = 1.0


class BaseSensor(ABC):
    """Abstract base class for all AURA sensors."""

    def __init__(self, sensor_id: str, zone_id: str):
        self.sensor_id = sensor_id
        self.zone_id = zone_id
        self._running = False

    @abstractmethod
    async def read(self) -> SensorReading:
        """Take a single sensor reading."""
        pass

    async def start_streaming(self, callback, interval: float = 1.0):
        """Continuously read and stream sensor data."""
        self._running = True
        logger.info(f"📡 Sensor {self.sensor_id} streaming started")
        while self._running:
            try:
                reading = await self.read()
                await callback(reading)
            except Exception as e:
                logger.error(f"📡 Sensor {self.sensor_id} error: {e}")
            await asyncio.sleep(interval)

    async def stop(self):
        self._running = False


class CameraSensor(BaseSensor):
    """USB/CSI camera sensor for face detection."""

    def __init__(self, sensor_id: str, zone_id: str, device_index: int = 0):
        super().__init__(sensor_id, zone_id)
        self.device_index = device_index
        self.capture = None

    async def read(self) -> SensorReading:
        try:
            import cv2
            if not self.capture:
                self.capture = cv2.VideoCapture(self.device_index)
            ret, frame = self.capture.read()
            if ret:
                return SensorReading(
                    sensor_id=self.sensor_id, sensor_type="camera",
                    zone_id=self.zone_id,
                    value={"frame_shape": list(frame.shape), "has_frame": True},
                    timestamp=time.time(),
                )
        except ImportError:
            pass
        # Mock reading
        return SensorReading(
            sensor_id=self.sensor_id, sensor_type="camera",
            zone_id=self.zone_id,
            value={"frame_shape": [480, 640, 3], "has_frame": False, "mock": True},
            timestamp=time.time(),
        )


class RadarSensor(BaseSensor):
    """mmWave radar sensor (TI IWR6843) for presence detection."""

    def __init__(self, sensor_id: str, zone_id: str, serial_port: str = "/dev/ttyUSB0"):
        super().__init__(sensor_id, zone_id)
        self.serial_port = serial_port

    async def read(self) -> SensorReading:
        import random
        # Mock mmWave point cloud
        point_count = random.randint(5, 30)
        points = [
            {"x": round(random.uniform(-3, 3), 2),
             "y": round(random.uniform(0, 2), 2),
             "z": round(random.uniform(-3, 3), 2),
             "velocity": round(random.uniform(-1, 1), 2),
             "snr": round(random.uniform(10, 30), 1)}
            for _ in range(point_count)
        ]
        return SensorReading(
            sensor_id=self.sensor_id, sensor_type="radar",
            zone_id=self.zone_id,
            value={"point_cloud": points, "point_count": point_count},
            timestamp=time.time(),
        )


class BLEScanner(BaseSensor):
    """BLE beacon scanner for triangulation."""

    def __init__(self, sensor_id: str, zone_id: str):
        super().__init__(sensor_id, zone_id)

    async def read(self) -> SensorReading:
        import random
        beacons = [
            {"beacon_id": f"beacon_{i:03d}", "rssi": round(random.uniform(-80, -40), 1),
             "tx_power": -59, "mac": f"AA:BB:CC:DD:EE:{i:02X}"}
            for i in range(random.randint(2, 8))
        ]
        return SensorReading(
            sensor_id=self.sensor_id, sensor_type="ble",
            zone_id=self.zone_id,
            value={"beacons": beacons, "scan_count": len(beacons)},
            timestamp=time.time(),
        )


class EnvironmentSensor(BaseSensor):
    """Environmental sensor (temperature, humidity, CO2, light) via ESP32."""

    def __init__(self, sensor_id: str, zone_id: str):
        super().__init__(sensor_id, zone_id)

    async def read(self) -> SensorReading:
        import random
        return SensorReading(
            sensor_id=self.sensor_id, sensor_type="environment",
            zone_id=self.zone_id,
            value={
                "temperature_c": round(random.uniform(20, 26), 1),
                "humidity_pct": round(random.uniform(30, 60), 1),
                "co2_ppm": round(random.uniform(400, 1000)),
                "light_lux": round(random.uniform(100, 800)),
                "noise_db": round(random.uniform(25, 65), 1),
            },
            timestamp=time.time(),
        )
