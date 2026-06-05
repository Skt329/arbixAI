"""Pydantic models for score request validation and response serialization."""

from pydantic import BaseModel, field_validator

# Accepted values for annual_income_band (spec uses en-dash)
VALID_INCOME_BANDS = {"<2L", "2–5L", "5–10L", ">10L"}

# Also accept ASCII hyphen variants for robustness
INCOME_BAND_ALIASES: dict[str, str] = {
    "2-5L": "2–5L",
    "5-10L": "5–10L",
}


class ScoreRequest(BaseModel):
    """Input schema for the POST /score endpoint."""

    land_area_acres: float
    crop_type: str
    repayment_history_score: float
    annual_income_band: str

    @field_validator("land_area_acres")
    @classmethod
    def land_area_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("land_area_acres must be greater than 0")
        return v

    @field_validator("crop_type")
    @classmethod
    def crop_type_must_be_non_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("crop_type must be a non-empty string")
        return v

    @field_validator("repayment_history_score")
    @classmethod
    def repayment_score_must_be_in_range(cls, v: float) -> float:
        if v < 0 or v > 100:
            raise ValueError("repayment_history_score must be between 0 and 100")
        return v

    @field_validator("annual_income_band")
    @classmethod
    def income_band_must_be_valid(cls, v: str) -> str:
        # Normalize ASCII hyphen variants to en-dash
        v = INCOME_BAND_ALIASES.get(v, v)
        if v not in VALID_INCOME_BANDS:
            raise ValueError(
                f"annual_income_band must be one of: {', '.join(sorted(VALID_INCOME_BANDS))}"
            )
        return v


class ScoreResponse(BaseModel):
    """Output schema for the POST /score endpoint."""

    request_id: str
    score: float
    reason_codes: list[str]
    timestamp: str


class HistoryItem(BaseModel):
    """Single entry in the scoring history."""

    request_id: str
    timestamp: str
    land_area_acres: float
    crop_type: str
    repayment_history_score: float
    annual_income_band: str
    score: float
    reason_codes: list[str]
