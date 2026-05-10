"""
AURA ML — Model Deployment
==============================
Export PyTorch models to ONNX and TensorRT for Jetson deployment.
"""

import logging
import os

logger = logging.getLogger("aura.ml.deployment")


def export_to_onnx(
    weights_path: str = "../weights/emotion_detector.pt",
    output_path: str = "exports/emotion_detector.onnx",
    input_shape: tuple = (1, 3, 224, 224),
    opset_version: int = 17,
):
    """Export PyTorch model to ONNX format."""
    try:
        import torch
        import sys
        sys.path.insert(0, "../models")
        from emotion_detector import EmotionDetector
    except ImportError as e:
        logger.error(f"Missing: {e}")
        return

    model = EmotionDetector()
    model.load_state_dict(torch.load(weights_path, map_location="cpu"))
    model.eval()

    dummy_input = torch.randn(*input_shape)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    torch.onnx.export(
        model, dummy_input, output_path,
        opset_version=opset_version,
        input_names=["input"],
        output_names=["emotions", "valence_arousal"],
        dynamic_axes={"input": {0: "batch_size"}},
    )
    logger.info(f"✅ ONNX exported: {output_path}")


def export_to_tensorrt(
    onnx_path: str = "exports/emotion_detector.onnx",
    engine_path: str = "exports/emotion_detector.engine",
    fp16: bool = True,
    max_batch_size: int = 4,
):
    """Convert ONNX to TensorRT engine (requires NVIDIA GPU)."""
    try:
        import tensorrt as trt
    except ImportError:
        logger.warning("TensorRT not available — skipping engine build")
        logger.info("Run this on NVIDIA Jetson or CUDA GPU with TensorRT installed")
        return

    TRT_LOGGER = trt.Logger(trt.Logger.WARNING)
    builder = trt.Builder(TRT_LOGGER)
    network = builder.create_network(1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH))
    parser = trt.OnnxParser(network, TRT_LOGGER)

    with open(onnx_path, "rb") as f:
        if not parser.parse(f.read()):
            for i in range(parser.num_errors):
                logger.error(f"TRT parse error: {parser.get_error(i)}")
            return

    config = builder.create_builder_config()
    config.set_memory_pool_limit(trt.MemoryPoolType.WORKSPACE, 1 << 30)
    if fp16:
        config.set_flag(trt.BuilderFlag.FP16)
        logger.info("🔧 Building TensorRT engine with FP16")

    engine = builder.build_serialized_network(network, config)
    os.makedirs(os.path.dirname(engine_path), exist_ok=True)
    with open(engine_path, "wb") as f:
        f.write(engine)
    logger.info(f"✅ TensorRT engine saved: {engine_path}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    export_to_onnx()
