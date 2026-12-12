"""Stage 5: the SQL practice queries give the expected results from page 9 of the assignment.

Runs against a temporary practice database, never data/practice.db or data/tracker.db.
"""

import pytest

from app import practice


@pytest.fixture
def conn(tmp_path, monkeypatch):
    monkeypatch.setattr(practice, "PRACTICE_DB_PATH", tmp_path / "practice.db")
    monkeypatch.setenv("TRACKER_DB_PATH", str(tmp_path / "practice.db"))  # restored after the test
    practice.reset_practice_db()
    connection = practice.connect_practice()
    yield connection
    connection.close()


def rows(conn, label):
    return practice.run_query(conn, practice.QUERIES[label])[1]


def test_query_a_six_rows_nine_columns(conn):
    # Page 11: the exercises used the original eight columns; Stage 7 adds priority as the ninth.
    columns, result = practice.run_query(conn, practice.QUERIES["A"])
    assert len(result) == 6
    assert len(columns) == 9
    assert columns[-1] == "priority"
    assert {row[-1] for row in result} == {"Normal"}


def test_query_b_open_and_closed(conn):
    assert rows(conn, "B") == [(1, "M100"), (2, "M101"), (4, "M100"), (6, "M104")]
    assert rows(conn, "B (Closed)") == [(3, "M102"), (5, "M103")]


def test_query_c_counts(conn):
    assert rows(conn, "C") == [("Closed", 2), ("Open", 4)]


def test_query_d_left_join_keeps_unassigned(conn):
    assert rows(conn, "D") == [(1, "Alex Patel"), (2, None), (3, "Jamie Lee"),
                               (4, "Jamie Lee"), (5, "Alex Patel"), (6, None)]
    assert [r[0] for r in rows(conn, "D (INNER JOIN)")] == [1, 3, 4, 5]


def test_query_e_latest_two(conn):
    assert [r[0] for r in rows(conn, "E")] == [6, 5]


def test_rollback_undoes_the_update(conn):
    check = "SELECT owner_id FROM requests WHERE request_id = 2"
    conn.execute("BEGIN")
    conn.execute("UPDATE requests SET owner_id = 1 WHERE request_id = 2")
    assert conn.execute(check).fetchone() == (1,)
    conn.execute("ROLLBACK")
    assert conn.execute(check).fetchone() == (None,)


def test_insert_then_targeted_delete(conn):
    assert conn.execute(practice.INSERT_SQL).lastrowid == 7
    assert conn.execute(practice.COUNT_SQL).fetchone() == (7,)
    assert conn.execute(practice.DELETE_SQL).rowcount == 1
    assert conn.execute(practice.COUNT_SQL).fetchone() == (6,)
