"""Stage 7: Normal/Urgent priority (acceptance criteria 6-11 in docs/requirements.md)."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app


# ---------- the schema upgrade ----------

@pytest.fixture
def old_db(tmp_path, monkeypatch):
    """A database in the ORIGINAL eight-column shape (before Stage 7), with the practice rows
    plus one changed by hand, built with plain sqlite3 so no upgrade code runs."""
    path = tmp_path / "old.db"
    monkeypatch.setenv("TRACKER_DB_PATH", str(path))
    conn = sqlite3.connect(path)
    conn.executescript(db.SCHEMA)
    conn.executemany("INSERT INTO owners VALUES (?, ?)", db.PRACTICE_OWNERS)
    conn.executemany("INSERT INTO requests VALUES (?, ?, ?, ?, ?, ?, ?, ?)", db.PRACTICE_REQUESTS)
    conn.execute(
        "INSERT INTO requests VALUES (9, 'M200', 'Contact update', 'Kept as is', 'Closed', NULL,"
        " 'Closed with no owner', '2026-12-01T10:00:00Z')"
    )
    conn.commit()
    conn.close()
    return path


def raw_rows(path):
    conn = sqlite3.connect(path)
    rows = conn.execute("SELECT * FROM requests ORDER BY request_id").fetchall()
    columns = [c[1] for c in conn.execute("PRAGMA table_info(requests)")]
    conn.close()
    return columns, rows


def test_upgrade_keeps_existing_rows_and_makes_them_normal(old_db):
    columns_before, before = raw_rows(old_db)
    assert "priority" not in columns_before

    assert db.upgrade_schema() is True

    columns_after, after = raw_rows(old_db)
    assert columns_after == columns_before + ["priority"]
    # Same IDs, owners, statuses, notes, ... in every row; the only addition is Normal.
    assert [row[:-1] for row in after] == before
    assert {row[-1] for row in after} == {"Normal"}


def test_upgrade_twice_is_harmless(old_db):
    assert db.upgrade_schema() is True
    db.update_priority(1, "Urgent")
    _, after_first = raw_rows(old_db)

    assert db.upgrade_schema() is False  # second run: column already there, nothing done
    _, after_second = raw_rows(old_db)
    assert after_second == after_first
    assert db.get_request(1)["priority"] == "Urgent"  # an explicit change is not undone


def test_upgrade_saves_a_copy_of_the_old_database_first(old_db):
    db.upgrade_schema()
    copy = db.backup_path()
    assert copy.name == "old.before-priority.db"
    columns, rows = raw_rows(copy)
    assert "priority" not in columns  # the copy is the database as it was before
    assert len(rows) == 7


def test_backend_startup_upgrades_an_old_database(old_db):
    with TestClient(app) as client:
        body = client.get("/api/requests/9").json()
    assert body["priority"] == "Normal"
    assert body["status"] == "Closed"
    assert body["resolution_note"] == "Closed with no owner"


def test_database_rejects_other_priority_values():
    db.seed_practice_data()
    with db.connect() as conn, pytest.raises(sqlite3.IntegrityError):
        conn.execute("UPDATE requests SET priority = 'High' WHERE request_id = 1")


# ---------- create ----------

NEW = {"member_ref": "M300", "category": "Document request", "summary": "Copy of certificate"}


def test_create_defaults_to_normal(client):
    response = client.post("/api/requests", json=NEW)
    assert response.status_code == 201
    assert response.json()["priority"] == "Normal"


def test_create_can_be_urgent(client):
    response = client.post("/api/requests", json={**NEW, "priority": "Urgent"})
    assert response.status_code == 201
    saved = response.json()
    assert saved["priority"] == "Urgent"
    assert saved["status"] == "Open"
    assert client.get(f"/api/requests/{saved['request_id']}").json()["priority"] == "Urgent"


@pytest.mark.parametrize("bad", ["High", "urgent", "", None, 1])
def test_create_rejects_other_priorities_without_saving(client, bad):
    response = client.post("/api/requests", json={**NEW, "priority": bad})
    assert response.status_code == 422
    assert client.get("/api/requests").json() == []


# ---------- change priority ----------

def test_change_priority_of_open_request(seeded, client):
    response = client.patch("/api/requests/1/priority", json={"priority": "Urgent"})
    assert response.status_code == 200
    body = response.json()
    assert body["priority"] == "Urgent"
    assert body["owner_name"] == "Alex Patel"  # nothing else changes
    assert body["status"] == "Open"
    back = client.patch("/api/requests/1/priority", json={"priority": "Normal"})
    assert back.json()["priority"] == "Normal"


def test_change_priority_of_closed_request_is_409_and_changes_nothing(seeded, client):
    before = db.get_request(3)
    response = client.patch("/api/requests/3/priority", json={"priority": "Urgent"})
    assert response.status_code == 409
    assert db.get_request(3) == before


@pytest.mark.parametrize("body", [{"priority": "High"}, {"priority": None}, {}, {"priority": "Urgent", "x": 1}])
def test_change_priority_bad_value_is_422_and_changes_nothing(seeded, client, body):
    response = client.patch("/api/requests/1/priority", json=body)
    assert response.status_code == 422
    assert db.get_request(1)["priority"] == "Normal"


def test_change_priority_unknown_request_is_404(seeded, client):
    response = client.patch("/api/requests/99999/priority", json={"priority": "Urgent"})
    assert response.status_code == 404


def test_db_update_priority_does_not_touch_closed_rows(seeded):
    assert db.update_priority(3, "Urgent") is False
    assert db.get_request(3)["priority"] == "Normal"


def test_page_11_workflow_urgent_then_close_then_change_fails(seeded, client):
    """Create Urgent, see it with both filters, change while Open, close, then changes fail."""
    new_id = client.post("/api/requests", json={**NEW, "priority": "Urgent"}).json()["request_id"]
    ids = [r["request_id"] for r in client.get("/api/requests?status=Open&priority=Urgent").json()]
    assert ids == [new_id]

    assert client.patch(f"/api/requests/{new_id}/priority", json={"priority": "Normal"}).status_code == 200
    assert client.patch(f"/api/requests/{new_id}/priority", json={"priority": "Urgent"}).status_code == 200
    closed = client.post(f"/api/requests/{new_id}/close", json={"resolution_note": "Certificate sent"})
    assert closed.json()["priority"] == "Urgent"

    refused = client.patch(f"/api/requests/{new_id}/priority", json={"priority": "Normal"})
    assert refused.status_code == 409
    assert client.get(f"/api/requests/{new_id}").json()["priority"] == "Urgent"


# ---------- filters ----------

def test_priority_filter_alone_and_combined_with_status(seeded, client):
    db.update_priority(1, "Urgent")  # Open
    db.update_priority(4, "Urgent")  # Open
    with db.connect() as conn:  # make a Closed Urgent record directly for the test
        conn.execute("UPDATE requests SET priority = 'Urgent' WHERE request_id = 5")
        conn.commit()

    def ids(query):
        response = client.get(f"/api/requests{query}")
        assert response.status_code == 200
        return [r["request_id"] for r in response.json()]

    assert ids("?priority=Urgent") == [5, 4, 1]  # newest first
    assert ids("?priority=Normal") == [6, 3, 2]
    assert ids("?status=Open&priority=Urgent") == [4, 1]
    assert ids("?status=Closed&priority=Urgent") == [5]
    assert ids("?status=Closed&priority=Normal") == [3]
    assert ids("") == [6, 5, 4, 3, 2, 1]


def test_priority_filter_with_no_matches_is_empty_array(seeded, client):
    assert client.get("/api/requests?priority=Urgent").json() == []


def test_priority_filter_rejects_unknown_value(client):
    assert client.get("/api/requests?priority=High").status_code == 422


# ---------- persistence ----------

def test_priority_survives_backend_restart(seeded):
    with TestClient(app) as client:
        client.patch("/api/requests/2/priority", json={"priority": "Urgent"})
    with TestClient(app) as restarted:  # a new app start, same database file
        assert restarted.get("/api/requests/2").json()["priority"] == "Urgent"
