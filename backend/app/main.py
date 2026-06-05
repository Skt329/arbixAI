"""FastAPI application entry point.

Exposes:
  POST /score — Accept loan scoring input, return score + reason codes.
"""

import uuid
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.logger import log_scoring_request
from app.models import ScoreRequest, ScoreResponse
from app.scoring import calculate_score

app = FastAPI(
    title="SaakhSetu Scoring API",
    description="Credit scoring microservice for Arbix AI",
    version="1.0.0",
)

# CORS — allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    """Simple liveness probe."""
    return {"status": "ok"}


@app.post("/score", response_model=ScoreResponse)
def score(request: ScoreRequest) -> ScoreResponse:
    """Score a loan application and return explainable results.

    Validates input via Pydantic, computes a rule-based score,
    logs the request for audit, and returns a structured response.
    """
    request_id = str(uuid.uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()

    score_value, reason_codes = calculate_score(request)

    # Audit log — structured JSON to console + file
    log_scoring_request(
        request_id=request_id,
        timestamp=timestamp,
        land_area_acres=request.land_area_acres,
        crop_type=request.crop_type,
        repayment_history_score=request.repayment_history_score,
        annual_income_band=request.annual_income_band,
        score=score_value,
        reason_codes=reason_codes,
    )

    return ScoreResponse(
        request_id=request_id,
        score=score_value,
        reason_codes=reason_codes,
        timestamp=timestamp,
    )
