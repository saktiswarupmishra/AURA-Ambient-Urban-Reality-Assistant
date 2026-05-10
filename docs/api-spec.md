# AURA — API Specification

> Base URL: `http://localhost:8000`

## Authentication

```
POST /api/v1/auth/login
Body: {"username": "admin", "password": "admin123"}
Response: {"access_token": "eyJ...", "token_type": "bearer", "expires_in": 3600, "role": "admin"}
```

## Zones

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/zones/` | List all zones |
| GET | `/api/v1/zones/{zone_id}` | Get zone details |
| GET | `/api/v1/zones/{zone_id}/history` | Get zone history |

## Actuation

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/actuate/lighting` | Set lighting params |
| POST | `/api/v1/actuate/hvac` | Set HVAC params |
| POST | `/api/v1/actuate/audio` | Set audio params |
| GET | `/api/v1/actuate/status/{zone_id}` | Get actuator status |

## Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/analytics/mood/{zone_id}` | Mood trends |
| GET | `/api/v1/analytics/focus/{zone_id}` | Focus trends |
| GET | `/api/v1/analytics/energy/{zone_id}` | Energy trends |
| GET | `/api/v1/analytics/occupancy/{zone_id}` | Occupancy trends |
| GET | `/api/v1/analytics/wellbeing/summary` | Org-wide summary |

## Digital Twin

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/twin/state` | Full 3D scene state |
| GET | `/api/v1/twin/floor-plan` | Floor plan geometry |

## WebSocket

| Endpoint | Description |
|----------|-------------|
| `ws://localhost:8000/ws/live` | Live state stream |
| `ws://localhost:8000/ws/twin` | Digital Twin sync |

## System

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/metrics` | System metrics |
| GET | `/docs` | Swagger UI |
