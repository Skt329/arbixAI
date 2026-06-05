"""Tests for /history and /drift endpoints."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

VALID_PAYLOAD = {
    "land_area_acres": 3.5,
    "crop_type": "wheat",
    "repayment_history_score": 72,
    "annual_income_band": "2–5L",
}


class TestHistory:
    """Tests for GET /history."""

    def test_history_returns_empty_initially(self):
        response = client.get("/history")
        assert response.status_code == 200
        assert response.json() == []

    def test_history_returns_scored_requests(self):
        # Score a request first
        client.post("/score", json=VALID_PAYLOAD)

        response = client.get("/history")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert data[0]["crop_type"] == "wheat"
        assert data[0]["score"] >= 0

    def test_history_respects_limit(self):
        # Score 3 requests
        for _ in range(3):
            client.post("/score", json=VALID_PAYLOAD)

        response = client.get("/history?limit=2")
        assert response.status_code == 200
        assert len(response.json()) == 2


class TestDrift:
    """Tests for GET /drift."""

    def test_drift_insufficient_data(self):
        response = client.get("/drift")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "insufficient_data"

    def test_drift_with_enough_data(self):
        # Submit 12 requests to cross the minimum threshold
        for i in range(12):
            payload = {
                **VALID_PAYLOAD,
                "land_area_acres": (i + 1) * 0.5,
                "repayment_history_score": (i + 1) * 8,
            }
            client.post("/score", json=payload)

        response = client.get("/drift")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ("ok", "drift_detected", "moderate_drift")
        assert "features" in data
        assert "repayment_history_score" in data["features"]
        assert "land_area_acres" in data["features"]
