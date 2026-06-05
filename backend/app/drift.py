"""Population Stability Index (PSI) based drift detection.

Compares the distribution of incoming scoring requests against a
hardcoded baseline to detect data drift. PSI thresholds:
  - PSI < 0.1  → no significant drift
  - 0.1 ≤ PSI < 0.2 → moderate drift (monitor)
  - PSI ≥ 0.2 → significant drift (alert)

Reference: https://scholarworks.wmich.edu/dissertations/3208/
"""

import math
from typing import Any

# Hardcoded baseline distributions (representing expected production traffic)
BASELINES: dict[str, dict[str, Any]] = {
    "repayment_history_score": {
        "bins": [0, 25, 50, 75, 100.01],  # bin edges (last is exclusive upper)
        "expected": [0.15, 0.30, 0.35, 0.20],
    },
    "land_area_acres": {
        "bins": [0, 1, 2, 5, 1e9],  # last bin captures all values >= 5
        "expected": [0.20, 0.30, 0.30, 0.20],
    },
}

PSI_THRESHOLD = 0.2
MIN_SAMPLE_SIZE = 10
_EPSILON = 1e-4  # avoid log(0)


def _compute_psi(expected: list[float], actual: list[float]) -> float:
    """Compute PSI between expected and actual distributions.

    Both inputs are lists of proportions (must sum to ~1.0).
    """
    psi = 0.0
    for e, a in zip(expected, actual, strict=True):
        e = max(e, _EPSILON)
        a = max(a, _EPSILON)
        psi += (a - e) * math.log(a / e)
    return round(psi, 6)


def _bucket_values(values: list[float], bins: list[float]) -> list[float]:
    """Distribute values into bins and return proportions."""
    n_bins = len(bins) - 1
    counts = [0] * n_bins

    for v in values:
        for i in range(n_bins):
            if bins[i] <= v < bins[i + 1]:
                counts[i] += 1
                break

    total = len(values) if values else 1
    return [c / total for c in counts]


def get_drift_report(data_rows: list[dict[str, float]]) -> dict[str, Any]:
    """Generate a drift report comparing current data against baselines.

    Args:
        data_rows: List of dicts with keys matching BASELINES feature names.

    Returns:
        Drift report with per-feature PSI and overall status.
    """
    sample_size = len(data_rows)

    if sample_size < MIN_SAMPLE_SIZE:
        return {
            "status": "insufficient_data",
            "message": f"Need at least {MIN_SAMPLE_SIZE} samples, have {sample_size}",
            "sample_size": sample_size,
            "threshold": PSI_THRESHOLD,
            "features": {},
        }

    features: dict[str, Any] = {}
    overall_drift = False

    for feature_name, baseline in BASELINES.items():
        values = [row[feature_name] for row in data_rows if feature_name in row]

        if not values:
            features[feature_name] = {"status": "no_data", "psi": None}
            continue

        actual_proportions = _bucket_values(values, baseline["bins"])
        psi = _compute_psi(baseline["expected"], actual_proportions)

        if psi >= PSI_THRESHOLD:
            status = "drift_detected"
            overall_drift = True
        elif psi >= 0.1:
            status = "moderate_drift"
        else:
            status = "ok"

        features[feature_name] = {
            "psi": psi,
            "status": status,
            "actual_distribution": actual_proportions,
            "expected_distribution": baseline["expected"],
        }

    return {
        "status": "drift_detected" if overall_drift else "ok",
        "sample_size": sample_size,
        "threshold": PSI_THRESHOLD,
        "features": features,
    }
