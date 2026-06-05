"""SQLite persistence layer for scoring requests.

Stores every scoring request for audit history and drift analysis.
Uses stdlib sqlite3 — no ORM overhead for this simple schema.
"""

import json
import os
import sqlite3
import threading
from typing import Any

_DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
_DB_PATH = os.path.join(_DB_DIR, "scores.db")

# Thread-local storage for connections (sqlite3 objects are not thread-safe)
_local = threading.local()


def _get_connection() -> sqlite3.Connection:
    """Get a thread-local SQLite connection."""
    if not hasattr(_local, "conn") or _local.conn is None:
        os.makedirs(_DB_DIR, exist_ok=True)
        _local.conn = sqlite3.connect(_DB_PATH)
        _local.conn.row_factory = sqlite3.Row
        _local.conn.execute("PRAGMA journal_mode=WAL")  # better concurrent reads
    return _local.conn


def init_db() -> None:
    """Create the scoring_requests table if it does not exist."""
    conn = _get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS scoring_requests (
            id                      INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id              TEXT    UNIQUE NOT NULL,
            timestamp               TEXT    NOT NULL,
            land_area_acres         REAL    NOT NULL,
            crop_type               TEXT    NOT NULL,
            repayment_history_score REAL    NOT NULL,
            annual_income_band      TEXT    NOT NULL,
            score                   REAL    NOT NULL,
            reason_codes            TEXT    NOT NULL
        )
        """
    )
    conn.commit()


def save_score(
    request_id: str,
    timestamp: str,
    land_area_acres: float,
    crop_type: str,
    repayment_history_score: float,
    annual_income_band: str,
    score: float,
    reason_codes: list[str],
) -> None:
    """Persist a scoring request to SQLite."""
    conn = _get_connection()
    conn.execute(
        """
        INSERT INTO scoring_requests
            (request_id, timestamp, land_area_acres, crop_type,
             repayment_history_score, annual_income_band, score, reason_codes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            request_id,
            timestamp,
            land_area_acres,
            crop_type,
            repayment_history_score,
            annual_income_band,
            score,
            json.dumps(reason_codes),
        ),
    )
    conn.commit()


def get_history(limit: int = 20) -> list[dict[str, Any]]:
    """Retrieve the most recent scoring requests."""
    conn = _get_connection()
    cursor = conn.execute(
        """
        SELECT request_id, timestamp, land_area_acres, crop_type,
               repayment_history_score, annual_income_band, score, reason_codes
        FROM scoring_requests
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    )
    rows = cursor.fetchall()
    return [
        {
            "request_id": row["request_id"],
            "timestamp": row["timestamp"],
            "land_area_acres": row["land_area_acres"],
            "crop_type": row["crop_type"],
            "repayment_history_score": row["repayment_history_score"],
            "annual_income_band": row["annual_income_band"],
            "score": row["score"],
            "reason_codes": json.loads(row["reason_codes"]),
        }
        for row in rows
    ]


def get_all_numeric_fields() -> list[dict[str, float]]:
    """Retrieve numeric fields from all requests for drift analysis."""
    conn = _get_connection()
    cursor = conn.execute(
        """
        SELECT land_area_acres, repayment_history_score
        FROM scoring_requests
        """
    )
    return [dict(row) for row in cursor.fetchall()]
