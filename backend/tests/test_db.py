import sqlite3

import pytest

from app import db


def count(table):
    with db.connect() as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_seed_creates_exact_practice_dataset():
    assert db.seed_practice_data() == (3, 6)
    assert [o["display_name"] for o in db.list_owners()] == ["Alex Patel", "Jamie Lee", "Morgan Diaz"]
    r3 = db.get_request(3)
    assert r3["member_ref"] == "M102"
    assert r3["status"] == "Closed"
    assert r3["owner_name"] == "Jamie Lee"
    assert r3["summary"] == "Practice request 3"
    assert r3["resolution_note"] == "Completed in practice"
    assert r3["created_at"] == "2026-11-03T09:00:00Z"
    assert db.get_request(2)["owner_id"] is None
    assert db.get_request(2)["resolution_note"] is None


def test_seed_twice_does_not_duplicate_or_overwrite():
    db.seed_practice_data()
    with db.connect() as conn:
        conn.execute("UPDATE requests SET summary = 'My own edit' WHERE request_id = 1")
        conn.commit()
    assert db.seed_practice_data() == (0, 0)
    assert count("owners") == 3
    assert count("requests") == 6
    assert db.get_request(1)["summary"] == "My own edit"


def test_reset_restores_practice_dataset():
    db.seed_practice_data()
    db.insert_request("M999", "Contact update", "Extra record")
    assert count("requests") == 7
    db.reset_practice_data()
    assert count("requests") == 6
    assert db.get_request(7) is None


def test_init_schema_keeps_existing_data():
    db.seed_practice_data()
    db.init_schema()
    assert count("requests") == 6


def test_foreign_keys_are_enforced():
    with db.connect() as conn, pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO requests (member_ref, category, summary, status, owner_id, created_at) "
            "VALUES ('M1', 'Contact update', 'x', 'Open', 99, '2026-12-01T00:00:00Z')"
        )


@pytest.mark.parametrize(
    "column, value",
    [("status", "Pending"), ("category", "Billing")],
)
def test_check_constraints_reject_bad_values(column, value):
    db.seed_practice_data()
    with db.connect() as conn, pytest.raises(sqlite3.IntegrityError):
        conn.execute(f"UPDATE requests SET {column} = ? WHERE request_id = 1", (value,))
