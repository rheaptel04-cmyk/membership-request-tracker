"""Shared test setup.

Every test gets its own brand-new database file in a temporary folder (TRACKER_DB_PATH),
so tests never read or change the application database in data/tracker.db.
"""

import pytest
from fastapi.testclient import TestClient

from app import db
from app.config import DEFAULT_DB_PATH, get_db_path
from app.main import app


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("TRACKER_DB_PATH", str(path))
    assert get_db_path() != DEFAULT_DB_PATH
    db.init_schema()
    return path


@pytest.fixture
def seeded(temp_db):
    db.seed_practice_data()
    return temp_db


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
