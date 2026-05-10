"""
AURA Streaming Configuration
==============================
Kafka topic definitions, consumer group configs,
and Redis Streams configuration for the event pipeline.
"""

# ─── Kafka Topics ────────────────────────────────────────────────
KAFKA_TOPICS = {
    # Sensor events (Jetson → Gateway)
    "emotion": "aura.events.emotion",
    "occupancy": "aura.events.occupancy",
    "voice": "aura.events.voice",
    "environment": "aura.events.environment",

    # Actuation commands (Gateway → IoT)
    "actuation": "aura.commands.actuation",
    "lighting": "aura.commands.lighting",
    "hvac": "aura.commands.hvac",
    "audio": "aura.commands.audio",

    # System events
    "alerts": "aura.system.alerts",
    "metrics": "aura.system.metrics",
    "health": "aura.system.health",
}

# ─── Consumer Groups ────────────────────────────────────────────
CONSUMER_GROUPS = {
    "gateway": "aura-gateway",
    "analytics": "aura-analytics",
    "twin": "aura-digital-twin",
    "learning": "aura-learning-pipeline",
}

# ─── Redis Streams ──────────────────────────────────────────────
REDIS_STREAMS = {
    "zone_updates": "aura:stream:zone_updates",
    "twin_sync": "aura:stream:twin_sync",
    "actuation_log": "aura:stream:actuation_log",
    "alerts": "aura:stream:alerts",
}

# ─── Topic Configuration ────────────────────────────────────────
TOPIC_CONFIG = {
    "aura.events.emotion": {
        "partitions": 6,
        "replication_factor": 1,
        "retention_ms": 86400000,  # 24 hours
        "cleanup_policy": "delete",
    },
    "aura.events.occupancy": {
        "partitions": 6,
        "replication_factor": 1,
        "retention_ms": 86400000,
        "cleanup_policy": "delete",
    },
    "aura.commands.actuation": {
        "partitions": 3,
        "replication_factor": 1,
        "retention_ms": 3600000,  # 1 hour
        "cleanup_policy": "delete",
    },
}
