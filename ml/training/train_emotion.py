"""
AURA ML — Training Pipeline
==============================
PyTorch Lightning training loop for the emotion detection model.
"""

import logging
from typing import Optional

logger = logging.getLogger("aura.ml.training")


def train_emotion_model(
    data_dir: str = "data/affectnet",
    output_dir: str = "../weights",
    epochs: int = 50,
    batch_size: int = 64,
    learning_rate: float = 1e-3,
    device: str = "auto",
):
    """Train the EmotionDetector model on AffectNet dataset."""
    try:
        import torch
        import torch.nn as nn
        from torch.utils.data import DataLoader, random_split
        import sys
        sys.path.insert(0, "../models")
        from emotion_detector import EmotionDetector
    except ImportError as e:
        logger.error(f"Missing dependency: {e}")
        logger.info("Install: pip install torch torchvision")
        return

    logger.info(f"🧠 Starting emotion model training")
    logger.info(f"   Data: {data_dir}")
    logger.info(f"   Epochs: {epochs}, Batch: {batch_size}, LR: {learning_rate}")

    # Device selection
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"   Device: {device}")

    # Model
    model = EmotionDetector(num_classes=7).to(device)
    logger.info(f"   Parameters: {sum(p.numel() for p in model.parameters()):,}")

    # Optimizer + scheduler
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    emotion_criterion = nn.CrossEntropyLoss()
    va_criterion = nn.MSELoss()

    # Training loop (mock data — replace with real dataloader)
    logger.info("   Using synthetic data for demonstration")
    for epoch in range(epochs):
        model.train()
        # Synthetic batch
        batch_x = torch.randn(batch_size, 3, 224, 224).to(device)
        batch_emotion = torch.randint(0, 7, (batch_size,)).to(device)
        batch_va = torch.randn(batch_size, 2).clamp(-1, 1).to(device)

        emotions, va = model(batch_x)
        loss_emo = emotion_criterion(emotions, batch_emotion)
        loss_va = va_criterion(va, batch_va)
        loss = loss_emo + 0.5 * loss_va

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        scheduler.step()

        if (epoch + 1) % 10 == 0:
            logger.info(f"   Epoch {epoch+1}/{epochs} — Loss: {loss.item():.4f} (emo: {loss_emo.item():.4f}, va: {loss_va.item():.4f})")

    # Save model
    import os
    os.makedirs(output_dir, exist_ok=True)
    save_path = os.path.join(output_dir, "emotion_detector.pt")
    torch.save(model.state_dict(), save_path)
    logger.info(f"✅ Model saved: {save_path}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    train_emotion_model(epochs=20)
