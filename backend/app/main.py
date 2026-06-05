"""FastAPI application entry point.

Exposes:
  POST /score   — Accept loan scoring input, return score + reason codes.
  GET  /health  — Liveness probe.
  GET  /history — Retrieve recent scoring requests from SQLite.
  GET  /drift   — PSI-based data drift check against baseline distributions.
"""

import uuid
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from app.database import get_all_numeric_fields, get_history, init_db, save_score
from app.drift import get_drift_report
from app.logger import log_scoring_request
from app.models import HistoryItem, ScoreRequest, ScoreResponse
from app.scoring import calculate_score


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """Initialize resources on startup."""
    init_db()
    yield


app = FastAPI(
    title="SaakhSetu Scoring API",
    description="Credit scoring microservice for Arbix AI",
    version="1.0.0",
    lifespan=lifespan,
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
    logs the request for audit, persists to SQLite, and returns
    a structured response.
    """
    request_id = str(uuid.uuid4())
    timestamp = datetime.now(UTC).isoformat()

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

    # Persist to SQLite
    save_score(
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


@app.get("/history", response_model=list[HistoryItem])
def history(limit: int = Query(default=20, ge=1, le=100)):
    """Retrieve the most recent scoring requests from the database."""
    return get_history(limit=limit)


@app.get("/drift")
def drift():
    """Check for data drift using Population Stability Index (PSI).

    Compares the distribution of scored requests against hardcoded
    baselines for `repayment_history_score` and `land_area_acres`.
    Requires at least 10 samples to produce meaningful results.
    """
    data_rows = get_all_numeric_fields()
    return get_drift_report(data_rows)
