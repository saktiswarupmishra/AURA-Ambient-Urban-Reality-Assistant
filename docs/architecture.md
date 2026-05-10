# AURA — System Architecture

> **Version:** 1.0.0 · **Last Updated:** 2026-05-10

## Pipeline Overview

```
┌─────────┐    ┌─────────┐    ┌─────────┐    ┌──────────┐    ┌─────────┐    ┌───────────┐
│  SENSE  │───▶│  INFER  │───▶│ STREAM  │───▶│ ACTUATE  │───▶│  LEARN  │───▶│ VISUALIZE │
│ 25ms    │    │ 90ms    │    │ 40ms    │    │ 45ms     │    │ async   │    │ real-time │
└─────────┘    └─────────┘    └─────────┘    └──────────┘    └─────────┘    └───────────┘
  Camera         Jetson         Kafka          Zigbee        TimescaleDB    Three.js
  Radar          TensorRT       Redis          Hue           PyTorch        Next.js
  BLE            DeepFace       WebSocket      HVAC          Lightning      WebXR
  Mic            Whisper        MQTT           Speakers
```

## Component Topology

| Component | Technology | Location |
|-----------|-----------|----------|
| API Gateway | FastAPI + WebSocket | `services/gateway/` |
| Inference Engine | PyTorch + TensorRT | `services/inference/` |
| Voice Assistant | Whisper + LangChain | `services/voice/` |
| Streaming Config | Kafka + Redis Streams | `services/streaming/` |
| Sensor Drivers | Python + Serial/GPIO | `iot/sensors/` |
| Actuator Drivers | HTTP + Zigbee + MQTT | `iot/actuators/` |
| Emotion Model | PyTorch CNN | `ml/models/` |
| Training Pipeline | PyTorch Lightning | `ml/training/` |
| Edge Deployment | ONNX + TensorRT | `ml/deployment/` |
| Digital Twin | Next.js 14 + Three.js | `frontend/dashboard/` |
| Infrastructure | Docker Compose | `infra/docker/` |
| Monitoring | Prometheus + Grafana | `infra/monitoring/` |

## Data Flow

1. **Sensors** (camera, radar, BLE, mic) capture raw signals
2. **Jetson nodes** run inference locally — only derived vectors leave the device
3. **Kafka** streams events to the gateway
4. **Gateway** processes events, caches in Redis, stores in TimescaleDB
5. **Actuation engine** maps emotions to environment commands
6. **WebSocket** pushes updates to Digital Twin dashboard
7. **TimescaleDB** stores time-series for trend analysis
