"""Stage 5 SQL practice on a DISPOSABLE copy of the database (run from the backend/ folder).

    python -m app.practice reset   # (re)create data/practice.db with exactly the page 8 dataset
    python -m app.practice run     # reset it, then run queries A-E, the rollback and the
                                   # INSERT/DELETE exercises, printing every result

The practice file is data/practice.db. It is never data/tracker.db, so nothing here can
touch the application's records. You can also open it yourself (from the project folder):

    sqlite3 data/practice.db
"""

import os
import sqlite3
import sys

from app.config import PROJECT_ROOT

PRACTICE_DB_PATH = PROJECT_ROOT / "data" / "practice.db"

# The five queries from pages 8-9 of the assignment, exactly as written there.
QUERIES = {
    "A": "SELECT * FROM requests;",
    "B": """SELECT request_id, member_ref
FROM requests
WHERE status = 'Open'
ORDER BY request_id;""",
    "B (Closed)": """SELECT request_id, member_ref
FROM requests
WHERE status = 'Closed'
ORDER BY request_id;""",
    "C": """SELECT status, COUNT(*) AS total
FROM requests
GROUP BY status
ORDER BY status;""",
    "D": """SELECT r.request_id, o.display_name
FROM requests AS r
LEFT JOIN owners AS o ON o.owner_id = r.owner_id
ORDER BY r.request_id;""",
    "D (INNER JOIN)": """SELECT r.request_id, o.display_name
FROM requests AS r
INNER JOIN owners AS o ON o.owner_id = r.owner_id
ORDER BY r.request_id;""",
    "E": """SELECT request_id, created_at
FROM requests
ORDER BY created_at DESC, request_id DESC
LIMIT 2;""",
}


def reset_practice_db():
    """Delete everything in data/practice.db and restore the exact page 8 dataset."""
    os.environ["TRACKER_DB_PATH"] = str(PRACTICE_DB_PATH)  # point the db module at the copy
    from app import db

    db.reset_practice_data()
    return PRACTICE_DB_PATH


def connect_practice():
    """One connection in autocommit mode, so BEGIN / COMMIT / ROLLBACK work exactly as typed."""
    conn = sqlite3.connect(PRACTICE_DB_PATH, isolation_level=None)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def run_query(conn, sql):
    """Run one SELECT and return (column names, rows)."""
    cursor = conn.execute(sql)
    columns = [c[0] for c in cursor.description]
    return columns, cursor.fetchall()


def show(conn, label, sql):
    columns, rows = run_query(conn, sql)
    print(f"\n--- {label} ---\n{sql}")
    print(" | ".join(columns))
    for row in rows:
        print(" | ".join("NULL" if v is None else str(v) for v in row))
    print(f"({len(rows)} rows, {len(columns)} columns)")


def rollback_demo(conn):
    """Page 9: change a row inside a transaction, look at it, then undo it with ROLLBACK."""
    check = "SELECT request_id, owner_id FROM requests WHERE request_id = 2;"
    print("\n--- Rollback practice ---")
    conn.execute("BEGIN;")
    conn.execute("UPDATE requests SET owner_id = 1 WHERE request_id = 2;")
    print("Inside the transaction:", conn.execute(check).fetchone())
    conn.execute("ROLLBACK;")
    print("After ROLLBACK:        ", conn.execute(check).fetchone())


def missing_where_demo(conn):
    """What if WHERE were missing? Every row changes. Shown inside a transaction, then undone."""
    print("\n--- UPDATE without WHERE (undone with ROLLBACK) ---")
    conn.execute("BEGIN;")
    changed = conn.execute("UPDATE requests SET owner_id = 1;").rowcount
    print(f"Rows changed without WHERE: {changed}")
    print("Owners now:", [r[0] for r in conn.execute("SELECT owner_id FROM requests ORDER BY request_id")])
    conn.execute("ROLLBACK;")
    print("After ROLLBACK:", [r[0] for r in conn.execute("SELECT owner_id FROM requests ORDER BY request_id")])


def bypass_rules_demo(conn):
    """Direct SQL skips the API's rules: a Closed request can be reassigned here (then undone)."""
    print("\n--- Direct SQL bypasses the business rules (undone with ROLLBACK) ---")
    conn.execute("BEGIN;")
    changed = conn.execute("UPDATE requests SET owner_id = 3 WHERE request_id = 3;").rowcount
    print(f"Closed request 3 reassigned by direct SQL: {changed} row changed "
          "(the API would answer 409 for this).")
    conn.execute("ROLLBACK;")
    print("After ROLLBACK:", conn.execute("SELECT request_id, status, owner_id FROM requests WHERE request_id = 3;").fetchone())


INSERT_SQL = """INSERT INTO requests
    (member_ref, category, summary, status, owner_id, resolution_note, created_at)
VALUES ('M105', 'Contact update', 'Practice request 7', 'Open', 3, NULL, '2026-11-07T09:00:00Z');"""

DELETE_SQL = "DELETE FROM requests WHERE request_id = 7;"

COUNT_SQL = "SELECT COUNT(*) FROM requests;"


def insert_delete_demo(conn):
    """One INSERT and one targeted DELETE, with a row check after each."""
    print("\n--- INSERT exercise ---")
    print(INSERT_SQL)
    new_id = conn.execute(INSERT_SQL).lastrowid
    print("New request_id:", new_id, "| rows now:", conn.execute(COUNT_SQL).fetchone()[0])
    print("Row:", conn.execute("SELECT * FROM requests WHERE request_id = 7;").fetchone())

    print("\n--- Targeted DELETE exercise ---")
    print(DELETE_SQL)
    deleted = conn.execute(DELETE_SQL).rowcount
    print("Rows deleted:", deleted, "| rows now:", conn.execute(COUNT_SQL).fetchone()[0])
    print("Row 7 still there?", conn.execute("SELECT * FROM requests WHERE request_id = 7;").fetchone())


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command not in ("reset", "run"):
        print(__doc__)
        sys.exit(1)
    path = reset_practice_db()
    print(f"Practice database reset to the page 8 dataset: {path}")
    if command == "run":
        conn = connect_practice()
        for label, sql in QUERIES.items():
            show(conn, label, sql)
        rollback_demo(conn)
        missing_where_demo(conn)
        bypass_rules_demo(conn)
        insert_delete_demo(conn)
        conn.close()
