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

4. **"Create pytest tests for the /score endpoint — happy path and validation error cases."**
   - Generated 17 test cases. I verified all pass and added the ASCII-hyphen acceptance test which wasn't in the initial output.

5. **"Create a React form with 4 inputs that submits to POST /score and displays results with loading and error states."**
   - Generated the component. I simplified the CSS from an over-designed glassmorphism theme to a clean, functional dark UI matching the spec's "UI polish is not the focus" guidance.

## Example of Something Improved After Reviewing Tool Output

**Issue:** The initial Pydantic model used `Literal["<2L", "2–5L", "5–10L", ">10L"]` for `annual_income_band`, which uses an en-dash character (`–`). This would silently reject requests using an ASCII hyphen (`-`), which is what most users would type from a standard keyboard.

**Fix:** Changed from `Literal` type to a string validator with an alias mapping:
```python
INCOME_BAND_ALIASES = {
    "2-5L": "2–5L",
    "5-10L": "5–10L",
}
```
This accepts both `2-5L` and `2–5L` transparently, improving usability without compromising validation strictness. Added a specific test case to verify this behavior.
