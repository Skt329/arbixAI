"""Shared test fixtures."""

import os
import tempfile

import pytest

from app import database


@pytest.fixture(autouse=True)
def _use_test_database(tmp_path):
    """Use a temporary SQLite database for each test session.

    Overrides the database module's path so tests don't pollute
    the real database and each test run starts fresh.
    """
    test_db_dir = str(tmp_path / "data")
    os.makedirs(test_db_dir, exist_ok=True)

    # Monkey-patch the database path for tests
    original_db_dir = database._DB_DIR
    original_db_path = database._DB_PATH
    database._DB_DIR = test_db_dir
    database._DB_PATH = os.path.join(test_db_dir, "test_scores.db")

    # Reset thread-local connection so it picks up the new path
    if hasattr(database._local, "conn") and database._local.conn:
        database._local.conn.close()
        database._local.conn = None

    # Initialize the test database
    database.init_db()

    yield

    # Cleanup: close connection and restore original paths
    if hasattr(database._local, "conn") and database._local.conn:
        database._local.conn.close()
        database._local.conn = None

    database._DB_DIR = original_db_dir
    database._DB_PATH = original_db_path
