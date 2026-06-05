"""Rule-based credit scoring engine.

The scoring formula uses four weighted components:
  - Land area:        0–20 points
  - Repayment history: 0–40 points (highest weight — strongest predictor)
  - Income band:       0–20 points
  - Crop type:         0–10 points (bonus for staple crops)

Total is clamped to [0, 100].
"""

from app.models import ScoreRequest

# Staple crops receive a scoring bonus for lower default risk
STAPLE_CROPS = {"rice", "wheat", "maize", "sugarcane", "cotton", "soybean", "potato", "millet"}

INCOME_BAND_POINTS: dict[str, int] = {
    "<2L": 5,
    "2–5L": 10,
    "5–10L": 15,
    ">10L": 20,
}


def _land_area_score(acres: float) -> tuple[int, str]:
    """Score land area and return (points, reason_code)."""
    if acres >= 5:
        return 20, "large_landholding"
    elif acres >= 2:
        return 12, "moderate_landholding"
    elif acres >= 1:
        return 7, "small_landholding"
    else:
        return 3, "very_small_landholding"


def _repayment_score(score: float) -> tuple[float, str]:
    """Score repayment history (0–40 points)."""
    points = score * 0.4
    if score >= 75:
        return points, "good_repayment"
    elif score >= 40:
        return points, "average_repayment"
    else:
        return points, "poor_repayment"


def _income_score(band: str) -> tuple[int, str]:
    """Score income band (0–20 points)."""
    points = INCOME_BAND_POINTS.get(band, 5)
    if points >= 15:
        return points, "high_income_band"
    elif points >= 10:
        return points, "mid_income_band"
    else:
        return points, "low_income_band"


def _crop_score(crop_type: str) -> tuple[int, str]:
    """Score crop type (0–10 points)."""
    if crop_type.lower() in STAPLE_CROPS:
        return 10, "staple_crop"
    else:
        return 5, "non_staple_crop"


def calculate_score(request: ScoreRequest) -> tuple[float, list[str]]:
    """Calculate the credit score and generate exactly 3 reason codes.

    Returns:
        (score, reason_codes) where score is in [0, 100] and
        reason_codes is a list of exactly 3 descriptive strings.
    """
    # Calculate each component
    land_pts, land_reason = _land_area_score(request.land_area_acres)
    repay_pts, repay_reason = _repayment_score(request.repayment_history_score)
    income_pts, income_reason = _income_score(request.annual_income_band)
    crop_pts, crop_reason = _crop_score(request.crop_type)

    # Sum and clamp
    raw_score = land_pts + repay_pts + income_pts + crop_pts
    final_score = round(min(max(raw_score, 0), 100), 2)

    # Build reason codes: sort components by points descending,
    # pick top 2 contributors and bottom 1 as a risk flag
    components = [
        (repay_pts, repay_reason),
        (land_pts, land_reason),
        (income_pts, income_reason),
        (crop_pts, crop_reason),
    ]
    components.sort(key=lambda c: c[0], reverse=True)

    reason_codes = [
        components[0][1],  # strongest factor
        components[1][1],  # second strongest
        components[-1][1],  # weakest factor (risk indicator)
    ]

    # Deduplicate while preserving order (edge case: if top == bottom)
    seen: set[str] = set()
    unique_reasons: list[str] = []
    for r in reason_codes:
        if r not in seen:
            seen.add(r)
            unique_reasons.append(r)

    # Pad to exactly 3 if deduplication reduced count
    for comp in components:
        if len(unique_reasons) >= 3:
            break
        if comp[1] not in seen:
            seen.add(comp[1])
            unique_reasons.append(comp[1])

    return final_score, unique_reasons[:3]
