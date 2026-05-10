"""
AURA Gateway — Configuration
============================
Environment-based configuration with Pydantic Settings.
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # ─── Application ──────────────────────────────────────
    APP_NAME: str = "AURA Gateway"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # ─── Server ───────────────────────────────────────────
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4

    # ─── CORS ─────────────────────────────────────────────
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",   # Next.js Dashboard
        "http://localhost:3001",   # Dev preview
        "http://localhost:8080",   # WebXR viewer
    ]

    # ─── Authentication ───────────────────────────────────
    JWT_SECRET_KEY: str = "aura-dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "RS256"
    JWT_EXPIRATION_MINUTES: int = 60
    API_KEY_HEADER: str = "X-AURA-API-Key"

    # ─── Kafka ────────────────────────────────────────────
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_EMOTION_TOPIC: str = "aura.events.emotion"
    KAFKA_OCCUPANCY_TOPIC: str = "aura.events.occupancy"
    KAFKA_ACTUATION_TOPIC: str = "aura.events.actuation"
    KAFKA_VOICE_TOPIC: str = "aura.events.voice"
    KAFKA_CONSUMER_GROUP: str = "aura-gateway"

    # ─── Redis ────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_STREAM_MAXLEN: int = 10000
    REDIS_CACHE_TTL: int = 300  # seconds

    # ─── TimescaleDB ──────────────────────────────────────
    TIMESCALE_URL: str = "postgresql://aura:aura@localhost:5432/aura"
    TIMESCALE_POOL_SIZE: int = 10

    # ─── MQTT ─────────────────────────────────────────────
    MQTT_BROKER_HOST: str = "localhost"
    MQTT_BROKER_PORT: int = 1883
    MQTT_TLS_PORT: int = 8883
    MQTT_USERNAME: str = "aura"
    MQTT_PASSWORD: str = "aura-mqtt-dev"

    # ─── Inference ────────────────────────────────────────
    JETSON_INFERENCE_URL: str = "localhost:8001"
    INFERENCE_TIMEOUT_MS: int = 100  # Max 100ms for inference

    # ─── Actuation ────────────────────────────────────────
    ACTUATION_TIMEOUT_MS: int = 50  # Max 50ms for actuator dispatch
    ZIGBEE_BRIDGE_URL: str = "http://localhost:8080/api"
    HUE_BRIDGE_IP: str = "192.168.1.100"

    # ─── Pipeline Latency Budget ──────────────────────────
    MAX_E2E_LATENCY_MS: int = 200
    SENSE_BUDGET_MS: int = 25
    INFER_BUDGET_MS: int = 90
    STREAM_BUDGET_MS: int = 40
    ACTUATE_BUDGET_MS: int = 45

    class Config:
        env_file = ".env"
        env_prefix = "AURA_"
        case_sensitive = True


settings = Settings()
