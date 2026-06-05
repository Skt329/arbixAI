# SaakhSetu — Credit Scoring Application

A small end-to-end credit scoring application built for the **Arbix AI Full-Stack AI Engineer Round 1** practical exercise.

## Tech Stack

| Layer    | Technology                                |
|----------|-------------------------------------------|
| Backend  | Python 3.14, FastAPI, Pydantic v2, SQLite |
| Frontend | React 19, TypeScript, Vite                |
| Tests    | pytest + FastAPI TestClient (22 tests)    |
| Tooling  | Ruff (linting/formatting), Docker         |

---

## How to Run

### Option 1: Local

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Auto-generated docs at `http://localhost:8000/docs`.

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

The UI runs at `http://localhost:5173`.

### Option 2: Docker

```bash
docker-compose up --build
```

> **Note:** Docker uses Python 3.13 because `pydantic-core` does not yet ship pre-built wheels for Python 3.14. This is a deliberate production decision.

### Run Tests

```bash
cd backend
python -m pytest tests/ -v
```

### Lint Check

```bash
cd backend
python -m ruff check app/ tests/
python -m ruff format --check app/ tests/
```

---

## API Endpoints

| Method | Path       | Description                                  |
|--------|------------|----------------------------------------------|
| POST   | `/score`   | Score a loan application (core endpoint)     |
| GET    | `/health`  | Liveness probe                                |
| GET    | `/history` | Retrieve recent scoring requests from SQLite |
| GET    | `/drift`   | PSI-based data drift check vs baseline       |
| GET    | `/docs`    | Auto-generated OpenAPI documentation         |

---

## Design Choices & Tradeoffs

### Why FastAPI?
- **Pydantic integration** gives automatic request validation with clear 422 error messages — zero custom validation boilerplate for type/range checks.
- **Auto-generated OpenAPI docs** (`/docs`) — free API documentation and testing UI.
- **Async-ready** — scales well if this were to grow beyond the exercise.

### Scoring Logic
- Rule-based, 4-component weighted formula (land area, repayment history, income band, crop type).
- **Repayment history gets highest weight (40%)** — strongest predictor of creditworthiness.
- Deterministic reason codes: top 2 scoring factors + weakest factor as risk indicator → always exactly 3.

### Validation Strategy
- Pydantic `field_validator` for all business rules (positive land area, 0-100 range, non-empty crop).
- `annual_income_band` uses string validation with alias mapping — accepts both en-dash (`2–5L`) and ASCII hyphen (`2-5L`) for robustness.

### Audit Logging
- Structured JSON logging via Python `logging` module.
- Dual output: console (stdout) + rotating log file (`backend/logs/audit.log`).
- Logs: request_id, timestamp, all input fields, score, reason_codes. No PII.

### SQLite Persistence (Bonus)
- Every scoring request is persisted to `backend/data/scores.db`.
- Thread-safe via thread-local connections + WAL journal mode.
- Uses stdlib `sqlite3` — no ORM (matches the spec's "preferred for simplicity" guidance).
- `GET /history?limit=20` retrieves recent scoring records.

### Drift Detection (Bonus)
- `GET /drift` computes Population Stability Index (PSI) per feature.
- Compares actual request distributions against hardcoded baseline.
- Thresholds: PSI < 0.1 = ok, 0.1-0.2 = moderate, ≥ 0.2 = drift detected.
- Requires at least 10 samples to produce a meaningful report.

### Frontend
- Single-component form with client-side pre-validation + server error display.
- Three UI states: idle → loading → success/error.
- Range slider for repayment score, dropdown for income band — constrains input to valid values.

---

## Time-box Details

| Item                   | Value                    |
|------------------------|--------------------------|
| Start time (IST)       | 2026-06-05 15:03 IST     |
| End time (IST)         | 2026-06-05 16:33 IST     |
| Approximate time spent | ~90 minutes              |
| What was completed     | All core deliverables + all 4 bonus items |
| What was skipped       | CI pipeline (see below)  |

---

## LLM / Tool Disclosure

**Tools used:** Gemini AI coding assistant (via Antigravity IDE)

**How they were used:**
- Generated boilerplate for FastAPI models, scoring logic, and React form
- Helped with structured logging setup and SQLite persistence layer
- Generated test cases based on the spec requirements
- Assisted with PSI drift-check implementation

**What was personally checked/changed/corrected:**
- Reviewed and adjusted scoring weights for realism
- Verified all 22 tests pass
- Manually checked validation edge cases (en-dash vs hyphen for income bands)
- Fixed `float("inf")` JSON serialization issue in drift endpoint
- Reviewed and simplified CSS to match "functional, not polished" spec requirement
- Chose Python 3.13 for Docker (3.14 lacks pydantic-core wheels)

See `LLM_NOTES.md` for detailed prompt examples.

---

## What I'd Improve With 2 More Hours

1. **CI pipeline** — GitHub Actions workflow for lint + test on every push
2. **Production frontend build** — multi-stage Docker with nginx serving static assets
3. **Rate limiting** — prevent abuse of the scoring endpoint
4. **Request timing middleware** — log response latency for each request
5. **Database migrations** — versioned schema changes with Alembic
