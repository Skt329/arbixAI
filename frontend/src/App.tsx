import { useState } from "react";
import type { ScoreRequest, ScoreResponse } from "./api";
import { submitScore } from "./api";
import "./App.css";

const INCOME_BANDS = ["<2L", "2–5L", "5–10L", ">10L"] as const;

type FormState = "idle" | "loading" | "success" | "error";

function App() {
  const [formData, setFormData] = useState<ScoreRequest>({
    land_area_acres: 0,
    crop_type: "",
    repayment_history_score: 50,
    annual_income_band: "<2L",
  });

  const [formState, setFormState] = useState<FormState>("idle");
  const [result, setResult] = useState<ScoreResponse | null>(null);
  const [errors, setErrors] = useState<string[]>([]);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>
  ) => {
    const { name, value, type } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === "number" || name === "land_area_acres" || name === "repayment_history_score"
        ? parseFloat(value) || 0
        : value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormState("loading");
    setErrors([]);
    setResult(null);

    // Client-side validation
    const clientErrors: string[] = [];
    if (formData.land_area_acres <= 0)
      clientErrors.push("Land area must be greater than 0");
    if (!formData.crop_type.trim())
      clientErrors.push("Crop type is required");
    if (formData.repayment_history_score < 0 || formData.repayment_history_score > 100)
      clientErrors.push("Repayment score must be between 0 and 100");

    if (clientErrors.length > 0) {
      setErrors(clientErrors);
      setFormState("error");
      return;
    }

    try {
      const response = await submitScore(formData);
      setResult(response);
      setFormState("success");
    } catch (err: unknown) {
      const apiErr = err as { errors?: string[] };
      setErrors(apiErr.errors ?? ["An unexpected error occurred. Is the backend running?"]);
      setFormState("error");
    }
  };

  const getScoreColor = (score: number): string => {
    if (score >= 70) return "var(--color-success)";
    if (score >= 40) return "var(--color-warning)";
    return "var(--color-danger)";
  };

  const getScoreLabel = (score: number): string => {
    if (score >= 70) return "Good";
    if (score >= 40) return "Fair";
    return "Poor";
  };

  return (
    <div className="app">
      <header className="header">
        <h1>SaakhSetu</h1>
        <p className="subtitle">Credit Scoring Engine by Arbix AI</p>
      </header>

      <main className="main">
        <form className="score-form" onSubmit={handleSubmit}>
          <h2>Loan Scoring Input</h2>

          <div className="form-group">
            <label htmlFor="land_area_acres">Land Area (acres)</label>
            <input
              id="land_area_acres"
              name="land_area_acres"
              type="number"
              step="0.01"
              min="0.01"
              placeholder="e.g. 3.5"
              value={formData.land_area_acres || ""}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="crop_type">Crop Type</label>
            <input
              id="crop_type"
              name="crop_type"
              type="text"
              placeholder="e.g. wheat, rice, sugarcane"
              value={formData.crop_type}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="repayment_history_score">
              Repayment History Score: {formData.repayment_history_score}
            </label>
            <input
              id="repayment_history_score"
              name="repayment_history_score"
              type="range"
              min="0"
              max="100"
              value={formData.repayment_history_score}
              onChange={handleChange}
            />
            <div className="range-labels">
              <span>0</span>
              <span>50</span>
              <span>100</span>
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="annual_income_band">Annual Income Band</label>
            <select
              id="annual_income_band"
              name="annual_income_band"
              value={formData.annual_income_band}
              onChange={handleChange}
            >
              {INCOME_BANDS.map((band) => (
                <option key={band} value={band}>
                  ₹{band}
                </option>
              ))}
            </select>
          </div>

          <button
            type="submit"
            className="submit-btn"
            disabled={formState === "loading"}
          >
            {formState === "loading" ? "Scoring..." : "Calculate Score"}
          </button>
        </form>

        {/* Error display */}
        {formState === "error" && errors.length > 0 && (
          <div className="result-card error-card">
            <h3>Validation Errors</h3>
            <ul>
              {errors.map((err, i) => (
                <li key={i}>{err}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Success display */}
        {formState === "success" && result && (
          <div className="result-card success-card">
            <h3>Scoring Result</h3>

            <div className="score-display">
              <div
                className="score-circle"
                style={{
                  borderColor: getScoreColor(result.score),
                  color: getScoreColor(result.score),
                }}
              >
                <span className="score-value">{result.score}</span>
                <span className="score-label">{getScoreLabel(result.score)}</span>
              </div>
            </div>

            <div className="result-details">
              <div className="detail-row">
                <span className="detail-label">Request ID</span>
                <code className="detail-value">{result.request_id}</code>
              </div>
              <div className="detail-row">
                <span className="detail-label">Timestamp</span>
                <span className="detail-value">
                  {new Date(result.timestamp).toLocaleString()}
                </span>
              </div>
              <div className="detail-row">
                <span className="detail-label">Reason Codes</span>
                <div className="reason-codes">
                  {result.reason_codes.map((code, i) => (
                    <span key={i} className="reason-badge">
                      {code}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
