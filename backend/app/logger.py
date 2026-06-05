"""Structured audit logger for scoring requests.

Logs every scoring request as a structured JSON line to both
console (stdout) and a rotating file (audit.log). Fields logged:
  - request_id, timestamp, input fields, score, reason_codes

No sensitive/PII data is logged.
"""

import json
import logging
import logging.handlers
import os

# Create audit logger (separate from root to avoid polluting app logs)
audit_logger = logging.getLogger("audit")
audit_logger.setLevel(logging.INFO)
audit_logger.propagate = False


# JSON formatter for structured logging
class JSONFormatter(logging.Formatter):
    """Format log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        if isinstance(record.msg, dict):
            return json.dumps(record.msg, default=str)
        return json.dumps({"message": record.getMessage()}, default=str)


_json_formatter = JSONFormatter()

# Console handler
_console_handler = logging.StreamHandler()
_console_handler.setFormatter(_json_formatter)
audit_logger.addHandler(_console_handler)

# File handler (rotating, max 5MB, keep 3 backups)
_log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(_log_dir, exist_ok=True)
_file_handler = logging.handlers.RotatingFileHandler(
    os.path.join(_log_dir, "audit.log"),
    maxBytes=5 * 1024 * 1024,
    backupCount=3,
)
_file_handler.setFormatter(_json_formatter)
audit_logger.addHandler(_file_handler)


def log_scoring_request(
    request_id: str,
    timestamp: str,
    land_area_acres: float,
    crop_type: str,
    repayment_history_score: float,
    annual_income_band: str,
    score: float,
    reason_codes: list[str],
) -> None:
    """Log a scoring request with all relevant fields."""
    audit_logger.info(
        {
            "event": "scoring_request",
            "request_id": request_id,
            "timestamp": timestamp,
            "input": {
                "land_area_acres": land_area_acres,
                "crop_type": crop_type,
                "repayment_history_score": repayment_history_score,
                "annual_income_band": annual_income_band,
            },
            "output": {
                "score": score,
                "reason_codes": reason_codes,
            },
        }
    )
