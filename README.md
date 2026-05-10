<p align="center">
  <img src="docs/assets/aura-logo.svg" alt="AURA Logo" width="120" />
</p>

<h1 align="center">AURA</h1>
<p align="center"><strong>Ambient Urban Reality Assistant</strong></p>
<p align="center">
  An AI-native smart environment platform. AURA provides sub-200ms adaptive responses to human presence, emotion, and biometrics. Entirely on-device, privacy-first, and highly scalable.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-active--development-brightgreen" alt="Status" />
  <img src="https://img.shields.io/badge/license-proprietary-blue" alt="License" />
  <img src="https://img.shields.io/badge/latency-%3C200ms-blueviolet" alt="Latency" />
  <img src="https://img.shields.io/badge/privacy-on--device%20only-green" alt="Privacy" />
</p>

<p align="center">
  <img src="docs/assets/image.png" alt="AURA Dashboard Preview" width="100%" />
</p>

---

## 🌟 Overview

AURA reads human emotion, occupancy, and biometrics in real-time to autonomously adapt physical spaces (lighting, sound, temperature, and digital content) around each individual.

**The core data pipeline:**
`Sense ➔ Infer ➔ Stream ➔ Actuate ➔ Learn ➔ Visualize`

### 🏗️ Architecture & Tech Stack

| Stage | Description | Key Technologies |
|-------|-------------|-----------------|
| **01 — Sense** | Camera, mic, radar, BLE sensor ingestion | OpenCV, mmWave, ESP32 |
| **02 — Infer** | Real-time ML inference at the edge | Jetson Orin NX, TensorRT, PyTorch, Whisper |
| **03 — Stream** | Event streaming and API gateway | Kafka, Redis Streams, FastAPI, WebSocket |
| **04 — Actuate** | Physical environment control | Zigbee, Matter, Philips Hue, HVAC, MQTT |
| **05 — Learn** | Trend analysis and model retraining | TimescaleDB, PyTorch Lightning |
| **06 — Visualize** | Digital Twin and dashboards | Next.js 14, React Three Fiber, Tailwind CSS |

---

## 📁 Directory Structure

```text
AURA/
├── frontend/
│   └── dashboard/         # Next.js 14 Digital Twin 3D Dashboard (Zustand, Tailwind, Three.js)
├── services/
│   ├── gateway/           # FastAPI API gateway, WebSocket manager, and Auth
│   ├── inference/         # Edge inference service for NVIDIA Jetson nodes
│   ├── streaming/         # Kafka and Redis configuration templates
│   └── voice/             # Spatial voice assistant (Whisper + LangChain)
├── ml/
│   ├── models/            # PyTorch Model architectures (Emotion Detector, Presence Mesh)
│   ├── training/          # PyTorch Lightning training pipelines
│   └── deployment/        # TensorRT / ONNX export scripts for edge deployment
├── iot/
│   ├── sensors/           # Hardware drivers (Cameras, Radars, BLE Scanners)
│   └── actuators/         # Hardware controllers (Philips Hue, Zigbee, HVAC, Audio)
├── infra/
│   ├── docker/            # Docker Compose, Dockerfiles, and configs for the whole stack
│   └── monitoring/        # Prometheus and Grafana metrics configurations
├── docs/                  # Architecture specs, API documentation, and assets
└── tests/                 # Pytest suite (Unit, Integration, E2E)
```

---

## 🚀 Getting Started

There are two ways to run the AURA platform depending on your goals.

### Prerequisites
- [Node.js](https://nodejs.org/) (v20+)
- [Python](https://www.python.org/) (3.11+)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Required for Option A)

### Option A: Full Infrastructure (Using Docker Compose)
The easiest way to run the entire production-like environment. This spins up the Databases, Message Brokers, the API Gateway, and the Dashboard all at once.

1. **Ensure Docker Desktop is open and running.**
2. Open a terminal and run:
```bash
cd infra/docker
docker-compose up --build -d
```
3. The Digital Twin dashboard is now live at: `http://localhost:3000`
4. The API documentation is available at: `http://localhost:8000/docs`

### Option B: Local Development Mode (No Docker Required)
If Docker isn't running or you want to actively develop the code with hot-reloading, you can run the gateway and frontend locally. 

*AURA's Gateway has a built-in graceful fallback system. If it cannot connect to Kafka/Redis/TimescaleDB, it will automatically switch to "In-Memory Mock Mode" and generate synthetic AI events so you can still build the UI!*

**1. Start the API Gateway (Terminal 1)**
```bash
cd services/gateway
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**2. Start the 3D Dashboard (Terminal 2)**
```bash
cd frontend/dashboard
npm install
npm run dev
```
Open `http://localhost:3000`. You will see the pipeline indicator switch to a green "Pipeline Operational" status as the WebSocket connects!

---

## 🔐 Security & Privacy
- **Zero Cloud Egress**: Biometrics and video streams never leave the edge nodes.
- **Data Abstraction**: Only anonymous floating-point vectors (e.g., `[0.72, 0.15, ...]`) are transmitted via Kafka.
- **Network Isolation**: VLAN separation between IoT sensors, Actuators, and the core processing pipeline.
- **Authentication**: JWT-secured endpoints with strict Role-Based Access Control (RBAC).

---

## 📜 License
Proprietary — All rights reserved. Not licensed for public distribution.
