"""
AURA Inference Service
=======================
Runs on NVIDIA Jetson nodes. Receives camera frames,
runs emotion detection via TensorRT, and publishes
results to Kafka.
"""

import asyncio
import time
import logging
import json
from typing import Optional

logger = logging.getLogger("aura.inference")


class InferenceService:
    """Edge inference service for Jetson nodes."""

    def __init__(self, node_id: str = "jetson_01", kafka_bootstrap: str = "localhost:9092"):
        self.node_id = node_id
        self.kafka_bootstrap = kafka_bootstrap
        self.model = None
        self._running = False

    async def load_model(self, model_path: str = "models/emotion_detector.engine"):
        """Load TensorRT engine or fallback to PyTorch."""
        try:
            # Try TensorRT first (Jetson)
            import tensorrt as trt
            logger.info(f"🧠 Loading TensorRT engine: {model_path}")
            # TensorRT loading would go here
            self.model = "tensorrt"
        except ImportError:
            try:
                # Fallback to PyTorch
                import torch
                import sys
                sys.path.insert(0, "../../ml/models")
                from emotion_detector import EmotionDetector
                self.model = EmotionDetector()
                self.model.eval()
                logger.info("🧠 Loaded PyTorch model (CPU fallback)")
            except Exception as e:
                logger.warning(f"🧠 No model available: {e} — using mock inference")
                self.model = "mock"

    async def infer(self, frame_data: bytes, zone_id: str) -> dict:
        """Run emotion inference on a camera frame."""
        start = time.time()

        if self.model == "mock" or self.model is None:
            # Mock inference result
            import random
            emotions = ["happy", "neutral", "sad", "surprised", "angry", "fearful", "disgusted"]
            result = {
                "primary_emotion": random.choice(emotions),
                "valence": round(random.uniform(-0.5, 0.9), 3),
                "arousal": round(random.uniform(-0.3, 0.8), 3),
                "confidence": round(random.uniform(0.7, 0.98), 3),
                "face_count": random.randint(0, 5),
            }
        else:
            # Real inference
            result = self._run_model(frame_data)

        latency = (time.time() - start) * 1000
        result["inference_latency_ms"] = round(latency, 2)
        result["jetson_node_id"] = self.node_id
        result["zone_id"] = zone_id
        result["event_id"] = f"evt_emo_{self.node_id}_{int(time.time()*1000)}"
        result["timestamp"] = time.time()

        return result

    def _run_model(self, frame_data: bytes) -> dict:
        """Run actual model inference."""
        import torch
        import numpy as np

        # Preprocess frame
        frame = np.frombuffer(frame_data, dtype=np.uint8).reshape(224, 224, 3)
        tensor = torch.from_numpy(frame).permute(2, 0, 1).unsqueeze(0).float() / 255.0

        with torch.no_grad():
            result = self.model.predict(tensor)
        return result

    async def start_pipeline(self, camera_source: int = 0):
        """Start continuous inference pipeline from camera."""
        await self.load_model()
        self._running = True
        logger.info(f"🎥 Inference pipeline started — node={self.node_id}")

        while self._running:
            # In production: capture frame from camera
            # For now: generate mock frames periodically
            await asyncio.sleep(0.5)  # ~2fps for demo

    async def stop(self):
        self._running = False
        logger.info(f"🎥 Inference pipeline stopped — node={self.node_id}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    service = InferenceService()
    asyncio.run(service.start_pipeline())
