"""
AURA — Integration Tests
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    import sys
    sys.path.insert(0, "../../services/gateway")
    from main import app
    return TestClient(app)


class TestHealthEndpoints:
    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "operational"
        assert "components" in data

    def test_metrics(self, client):
        response = client.get("/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "avg_latency_ms" in data
        assert "uptime_seconds" in data


class TestAuthEndpoints:
    def test_login_success(self, client):
        response = client.post("/api/v1/auth/login", json={
            "username": "admin", "password": "admin123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["role"] == "admin"

    def test_login_failure(self, client):
        response = client.post("/api/v1/auth/login", json={
            "username": "admin", "password": "wrong"
        })
        assert response.status_code == 401


class TestZoneEndpoints:
    def test_list_zones(self, client):
        response = client.get("/api/v1/zones/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_zone(self, client):
        response = client.get("/api/v1/zones/zone_a")
        assert response.status_code == 200

    def test_zone_not_found(self, client):
        response = client.get("/api/v1/zones/nonexistent")
        assert response.status_code == 404


class TestTwinEndpoints:
    def test_get_twin_state(self, client):
        response = client.get("/api/v1/twin/state")
        assert response.status_code == 200
        data = response.json()
        assert "zones" in data

    def test_get_floor_plan(self, client):
        response = client.get("/api/v1/twin/floor-plan")
        assert response.status_code == 200
        data = response.json()
        assert "zones" in data


class TestAnalyticsEndpoints:
    def test_mood_trends(self, client):
        response = client.get("/api/v1/analytics/mood/zone_a?period=24h")
        assert response.status_code == 200

    def test_wellbeing_summary(self, client):
        response = client.get("/api/v1/analytics/wellbeing/summary")
        assert response.status_code == 200
        data = response.json()
        assert "org_wellbeing_score" in data
