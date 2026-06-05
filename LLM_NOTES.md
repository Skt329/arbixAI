# LLM / AI Tool Usage Notes

## Tools Used

- **Gemini AI** (via Antigravity IDE) — used as a pair programming assistant throughout the exercise.

## Example Prompts Used

1. **"Analyze the assignment file and create a detailed implementation plan to complete it within 90 minutes using industry-grade practices."**
   - Used to break down the spec into a phased execution plan with time allocations and commit strategy.

2. **"Create Pydantic models for the /score request and response with proper validation for all fields including the income band enum."**
   - Generated the models with field validators. I reviewed and added the ASCII-hyphen alias mapping for `annual_income_band` (spec uses en-dash `2–5L` but users might type `2-5L`).

3. **"Build a rule-based scoring engine with 4 components: land area, repayment history, income band, and crop type. Return exactly 3 reason codes."**
   - Generated the scoring logic. I adjusted the weight distribution (gave repayment 40% as the strongest predictor) and refined the reason code selection algorithm.

4. **"Add SQLite persistence using stdlib sqlite3 — store every scoring request and add a GET /history endpoint."**
   - Generated the database module. I added thread-local connections for safety and WAL journal mode for concurrent read performance. Fixed test isolation by creating a conftest.py with temp database fixture.

5. **"Implement a PSI-based drift-check endpoint that compares incoming request distributions against a hardcoded baseline."**
   - Generated the drift module. I caught and fixed a `float("inf")` JSON serialization bug in the response — `inf` is not valid JSON, so replaced with `1e9` as the upper bin boundary.

## Example of Something Improved After Reviewing Tool Output

**Issue:** The drift-check endpoint included `float("inf")` in the bin edges returned in the JSON response. When a test submitted 12 requests and hit `GET /drift`, the response serialization crashed with `ValueError: Out of range float values are not JSON compliant: inf`.

**Fix:** Two changes:
1. Replaced `float("inf")` with `1e9` in the baseline bin definition — functionally equivalent for land areas but JSON-safe.
2. Removed raw bin edges from the API response entirely — they're internal implementation details, not useful to API consumers.

```python
# Before (crashes on serialization)
"bins": [0, 1, 2, 5, float("inf")]

# After (JSON-safe, practical upper bound)
"bins": [0, 1, 2, 5, 1e9]
```

This was caught by the automated test suite during development, not in production — which demonstrates the value of testing the full response serialization path, not just the logic.
