"""Tests for the POST /score endpoint.

Covers:
  - Happy path: valid input → 200 with correct response shape
  - Validation errors: negative land area, invalid income band, missing field, empty crop
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

# --- Valid payload fixture ---

VALID_PAYLOAD = {
    "land_area_acres": 3.5,
    "crop_type": "wheat",
    "repayment_history_score": 72,
    "annual_income_band": "2–5L",
}


class TestScoreHappyPath:
    """Happy-path tests for POST /score."""

    def test_valid_request_returns_200(self):
        response = client.post("/score", json=VALID_PAYLOAD)
        assert response.status_code == 200

    def test_response_contains_required_fields(self):
        response = client.post("/score", json=VALID_PAYLOAD)
        data = response.json()

        assert "request_id" in data
        assert "score" in data
        assert "reason_codes" in data
        assert "timestamp" in data

    def test_score_is_within_valid_range(self):
        response = client.post("/score", json=VALID_PAYLOAD)
        data = response.json()
        assert 0 <= data["score"] <= 100

    def test_reason_codes_has_exactly_three(self):
        response = client.post("/score", json=VALID_PAYLOAD)
        data = response.json()
        assert isinstance(data["reason_codes"], list)
        assert len(data["reason_codes"]) == 3

    def test_request_id_is_uuid_format(self):
        import uuid

        response = client.post("/score", json=VALID_PAYLOAD)
        data = response.json()
        # Should not raise
        uuid.UUID(data["request_id"])

    def test_timestamp_is_iso8601(self):
        from datetime import datetime

        response = client.post("/score", json=VALID_PAYLOAD)
        data = response.json()
        # Should not raise
        datetime.fromisoformat(data["timestamp"])

    def test_ascii_hyphen_income_band_accepted(self):
        """Verify that '2-5L' (ASCII hyphen) is accepted as alias for '2–5L'."""
        payload = {**VALID_PAYLOAD, "annual_income_band": "2-5L"}
        response = client.post("/score", json=payload)
        assert response.status_code == 200


class TestScoreValidation:
    """Validation / error-path tests for POST /score."""

    def test_negative_land_area_returns_422(self):
        payload = {**VALID_PAYLOAD, "land_area_acres": -5}
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_zero_land_area_returns_422(self):
        payload = {**VALID_PAYLOAD, "land_area_acres": 0}
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_empty_crop_type_returns_422(self):
        payload = {**VALID_PAYLOAD, "crop_type": ""}
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_whitespace_only_crop_type_returns_422(self):
        payload = {**VALID_PAYLOAD, "crop_type": "   "}
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_repayment_score_below_zero_returns_422(self):
        payload = {**VALID_PAYLOAD, "repayment_history_score": -1}
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_repayment_score_above_100_returns_422(self):
        payload = {**VALID_PAYLOAD, "repayment_history_score": 101}
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_invalid_income_band_returns_422(self):
        payload = {**VALID_PAYLOAD, "annual_income_band": "invalid"}
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_missing_field_returns_422(self):
        payload = {
            "land_area_acres": 3.5,
            "crop_type": "wheat",
            "repayment_history_score": 72,
            # missing annual_income_band
        }
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_wrong_type_returns_422(self):
        payload = {**VALID_PAYLOAD, "land_area_acres": "not_a_number"}
        response = client.post("/score", json=payload)
        assert response.status_code == 422

    def test_validation_error_has_detail(self):
        """Ensure 422 responses include a useful 'detail' array."""
        payload = {**VALID_PAYLOAD, "land_area_acres": -5}
        response = client.post("/score", json=payload)
        data = response.json()
        assert "detail" in data
        assert len(data["detail"]) > 0
