# SaakhSetu — Credit Scoring Application

A small end-to-end credit scoring application built for the **Arbix AI Full-Stack AI Engineer Round 1** practical exercise.

## Tech Stack

| Layer      | Technology                                |
|------------|-------------------------------------------|
| Backend    | Python 3.14, FastAPI, Pydantic v2, SQLite |
| Frontend   | React 19, TypeScript, Vite                |
| Tests      | pytest + FastAPI TestClient (22 tests)    |
| Tooling    | Ruff (linting/formatting), Docker         |

---

## How to Run

### Option 1: Local

**Backend:**
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

- API: `http://localhost:8000`
- **Swagger UI (interactive API docs):** `http://localhost:8000/docs` — test all endpoints directly from the browser with auto-generated forms.

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

- UI: `http://localhost:5173`

### Option 2: Docker

```bash
docker-compose up --build
```

> **Note:** Docker uses Python 3.13 because `pydantic-core` does not yet ship pre-built wheels for Python 3.14. This is a deliberate production decision — documented here for transparency.

### Run Tests

```bash
cd backend
python -m pytest tests/ -v
```

All 22 tests use an isolated temporary SQLite database (via `conftest.py` auto-use fixture) — they never pollute each other or the real database.

### Lint Check

```bash
cd backend
python -m ruff check app/ tests/
python -m ruff format --check app/ tests/
```

---

## Project Structure

```
arbixAI/
├── backend/
│   ├── app/
│   │   ├── main.py        # FastAPI app, CORS, all 5 routes, lifespan DB init
│   │   ├── models.py      # Pydantic request/response schemas + field validators
│   │   ├── scoring.py     # Rule-based scoring engine (4 weighted components)
│   │   ├── logger.py      # Structured JSON audit logger (console + rotating file)
│   │   ├── database.py    # SQLite persistence (thread-safe, WAL mode)
│   │   └── drift.py       # PSI-based drift detection vs hardcoded baselines
│   ├── tests/
│   │   ├── conftest.py          # Auto-use fixture: temp DB per test run
│   │   ├── test_score.py        # 17 core tests (7 happy-path + 10 validation)
│   │   └── test_history_drift.py # 5 bonus feature tests
│   ├── pyproject.toml     # Ruff + pytest configuration
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.tsx         # React form + score display (loading/error/success states)
│   │   ├── App.css         # Dark-theme styling with CSS variables
│   │   ├── api.ts          # Type-safe API client with error extraction
│   │   ├── main.tsx        # Entry point
│   │   └── index.css       # Global reset
│   ├── index.html          # SEO: proper title + meta description
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml      # One-command startup with health checks + volumes
├── README.md
├── LLM_NOTES.md
└── Assignment.md
```

---

## API Endpoints

| Method | Path       | Description                                  |
|--------|------------|----------------------------------------------|
| POST   | `/score`   | Score a loan application (core endpoint)     |
| GET    | `/health`  | Liveness probe                                |
| GET    | `/history` | Retrieve recent scoring requests from SQLite |
| GET    | `/drift`   | PSI-based data drift check vs baseline       |
| GET    | `/docs`    | **Swagger UI** — interactive API documentation |

---

## Design Choices & Tradeoffs

### Why FastAPI?
- **Pydantic integration** gives automatic request validation with clear 422 error messages — zero custom validation boilerplate for type/range checks.
- **Auto-generated Swagger UI** (`/docs`) — interactive API documentation and testing UI, free with FastAPI.
- **Async-ready** — scales well if this were to grow beyond the exercise.

### Scoring Logic
- Rule-based, 4-component weighted formula:

  | Component          | Weight   | Logic                                             |
  |--------------------|----------|----------------------------------------------------|
  | Repayment history  | 0–40 pts | `score × 0.4` (linear, highest weight)             |
  | Land area          | 0–20 pts | Tiered: <1=3, 1–2=7, 2–5=12, ≥5=20               |
  | Income band        | 0–20 pts | `<2L`=5, `2–5L`=10, `5–10L`=15, `>10L`=20        |
  | Crop type          | 0–10 pts | Staple crops=10, non-staple=5                      |

- **Repayment history gets highest weight (40%)** — strongest predictor of creditworthiness.
- **Reason codes:** Always exactly 3 — top 2 scoring factors + weakest factor as risk indicator. Deterministic, no randomness.

### Validation Strategy
- Pydantic `field_validator` for all business rules (positive land area, 0–100 range, non-empty crop).
- `annual_income_band` uses string validation with alias mapping — accepts both en-dash (`2–5L`) and ASCII hyphen (`2-5L`) for keyboard robustness.
- Returns structured 422 responses with exact field name and error description.

### Audit Logging
- Structured JSON logging via Python `logging` module with a custom `JSONFormatter`.
- Dual output: **console** (stdout) + **rotating log file** (`backend/logs/audit.log`, max 5MB, 3 backups).
- Logged fields: `event`, `request_id`, `timestamp`, all input fields, `score`, `reason_codes`.
- No PII logged — all fields are non-sensitive business data.
- Separate `audit` logger instance — avoids polluting application/framework logs.

### SQLite Persistence (Bonus)
- Every scoring request is persisted to `backend/data/scores.db`.
- Thread-safe via **thread-local connections** + **WAL journal mode** for concurrent reads.
- Uses stdlib `sqlite3` — no ORM (matches the spec's "preferred for simplicity" guidance).
- `GET /history?limit=20` retrieves recent scoring records.

### Drift Detection (Bonus)
- `GET /drift` computes **Population Stability Index (PSI)** per numeric feature.
- Compares actual request distributions against hardcoded baselines.
- PSI thresholds: `<0.1` = ok, `0.1–0.2` = moderate drift, `≥0.2` = drift detected.
- Returns `"insufficient_data"` status if fewer than 10 samples exist.

### Frontend
- Single-component React form with **client-side pre-validation** + server error display.
- Three UI states: `idle` → `loading` (button disabled, "Scoring...") → `success`/`error`.
- Range slider for repayment score, dropdown for income band — constrains input to valid values at the UI level.
- CORS configured on backend to allow requests from `http://localhost:5173`.

### Docker
- `docker-compose.yml` with health checks (backend `/health` endpoint) and named volumes for SQLite data and logs.
- Frontend waits for backend health before starting (`depends_on` with `condition: service_healthy`).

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
