"""
AURA ML — Emotion Detection Model
====================================
PyTorch model definition for real-time emotion detection.
Uses DeepFace-compatible architecture optimized for TensorRT FP16 inference.
"""

import torch
import torch.nn as nn
from typing import Dict, Tuple


class EmotionDetector(nn.Module):
    """
    Lightweight CNN for 7-class emotion detection.
    Architecture optimized for NVIDIA Jetson TensorRT FP16 inference.
    
    Input: 224x224 RGB face crop (from MediaPipe face detection)
    Output: 7-class probability distribution + valence/arousal regression
    
    Target: <15ms inference on Jetson Orin NX with TensorRT FP16
    """

    EMOTION_LABELS = [
        "happy", "sad", "angry", "fearful",
        "disgusted", "surprised", "neutral",
    ]

    def __init__(self, num_classes: int = 7):
        super().__init__()

        # Feature extractor — lightweight MobileNet-style blocks
        self.features = nn.Sequential(
            self._conv_block(3, 32, stride=2),      # 224 → 112
            self._depthwise_block(32, 64, stride=2), # 112 → 56
            self._depthwise_block(64, 128, stride=2), # 56 → 28
            self._depthwise_block(128, 128, stride=1),
            self._depthwise_block(128, 256, stride=2), # 28 → 14
            self._depthwise_block(256, 256, stride=1),
            self._depthwise_block(256, 512, stride=2), # 14 → 7
            nn.AdaptiveAvgPool2d(1),
        )

        # Emotion classification head
        self.emotion_head = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.2),
            nn.Linear(256, num_classes),
        )

        # Valence-Arousal regression head
        self.va_head = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(512, 128),
            nn.ReLU(inplace=True),
            nn.Linear(128, 2),  # [valence, arousal]
            nn.Tanh(),          # Bound to [-1, 1]
        )

    def _conv_block(self, in_ch, out_ch, stride):
        return nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, stride, 1, bias=False),
            nn.BatchNorm2d(out_ch),
            nn.ReLU6(inplace=True),
        )

    def _depthwise_block(self, in_ch, out_ch, stride):
        return nn.Sequential(
            # Depthwise
            nn.Conv2d(in_ch, in_ch, 3, stride, 1, groups=in_ch, bias=False),
            nn.BatchNorm2d(in_ch),
            nn.ReLU6(inplace=True),
            # Pointwise
            nn.Conv2d(in_ch, out_ch, 1, 1, 0, bias=False),
            nn.BatchNorm2d(out_ch),
            nn.ReLU6(inplace=True),
        )

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        features = self.features(x).flatten(1)
        emotions = self.emotion_head(features)
        va = self.va_head(features)
        return emotions, va

    def predict(self, x: torch.Tensor) -> Dict:
        self.eval()
        with torch.no_grad():
            emotions, va = self.forward(x)
            probs = torch.softmax(emotions, dim=1)
            pred_idx = probs.argmax(dim=1).item()

            return {
                "primary_emotion": self.EMOTION_LABELS[pred_idx],
                "emotion_vector": {
                    label: round(probs[0, i].item(), 4)
                    for i, label in enumerate(self.EMOTION_LABELS)
                },
                "valence": round(va[0, 0].item(), 4),
                "arousal": round(va[0, 1].item(), 4),
                "confidence": round(probs[0, pred_idx].item(), 4),
            }
