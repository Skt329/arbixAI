# SaakhSetu — Credit Scoring Application

A small end-to-end credit scoring application built for the **Arbix AI Full-Stack AI Engineer Round 1** practical exercise.

## Tech Stack

| Layer    | Technology                          |
|----------|-------------------------------------|
| Backend  | Python 3.14, FastAPI, Pydantic v2   |
| Frontend | React 19, TypeScript, Vite          |
| Tests    | pytest + FastAPI TestClient         |

---

## How to Run

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Auto-generated docs at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The UI runs at `http://localhost:5173`.

### Run Tests

```bash
cd backend
python -m pytest tests/ -v
```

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

### Frontend
- Single-component form with client-side pre-validation + server error display.
- Three UI states: idle → loading → success/error.
- Range slider for repayment score, dropdown for income band — constrains input to valid values.

### What Was Skipped
- **Database**: Not added — the spec says it's optional and "no extra marks unless implemented cleanly." The 90-minute window is better spent on correctness.
- **Docker**: Not added — running locally is straightforward with `pip install` + `npm install`.
- **Drift-check endpoint**: Skipped — would require storing baseline distributions, which adds complexity without core value.

---

## Time-box Details

| Item                   | Value                    |
|------------------------|--------------------------|
| Start time (IST)       | 2026-06-05 15:03 IST     |
| End time (IST)         | 2026-06-05 16:33 IST     |
| Approximate time spent | ~90 minutes              |
| What was completed     | Full backend + frontend + 17 tests + logging + docs |
| What was skipped       | Database, Docker, drift-check (see above) |

---

## LLM / Tool Disclosure

**Tools used:** Gemini AI coding assistant (via Antigravity IDE)

**How they were used:**
- Generated boilerplate for FastAPI models, scoring logic, and React form
- Helped with structured logging setup
- Generated test cases based on the spec requirements

**What was personally checked/changed/corrected:**
- Reviewed and adjusted scoring weights for realism
- Verified all 17 tests pass
- Manually checked validation edge cases (en-dash vs hyphen for income bands)
- Reviewed and simplified CSS to match "functional, not polished" spec requirement

See `LLM_NOTES.md` for detailed prompt examples.

---

## What I'd Improve With 2 More Hours

1. **SQLite persistence** — store every scoring request for audit trail and analytics
2. **Dockerfile + docker-compose** — one-command startup for backend + frontend
3. **Drift-check endpoint** — PSI-based monitoring comparing current request distribution to baseline
4. **More tests** — scoring logic unit tests (not just API integration), edge case coverage
5. **CI pipeline** — GitHub Actions for lint + test on every push
