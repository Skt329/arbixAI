/**
 * API client for the SaakhSetu scoring backend.
 */

const API_BASE_URL = "http://localhost:8000";

export interface ScoreRequest {
  land_area_acres: number;
  crop_type: string;
  repayment_history_score: number;
  annual_income_band: string;
}

export interface ScoreResponse {
  request_id: string;
  score: number;
  reason_codes: string[];
  timestamp: string;
}

export interface ApiError {
  detail: Array<{
    loc: (string | number)[];
    msg: string;
    type: string;
  }>;
}

/**
 * Submit a scoring request to the backend.
 * Throws an object with `status` and `errors` on failure.
 */
export async function submitScore(data: ScoreRequest): Promise<ScoreResponse> {
  const response = await fetch(`${API_BASE_URL}/score`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => null);
    const errors: string[] = [];

    if (errorBody?.detail && Array.isArray(errorBody.detail)) {
      for (const err of errorBody.detail) {
        const field = err.loc?.[err.loc.length - 1] ?? "unknown";
        errors.push(`${field}: ${err.msg}`);
      }
    } else {
      errors.push(`Server error (${response.status})`);
    }

    throw { status: response.status, errors };
  }

  return response.json();
}
