"""Database module: every SQL statement in the backend lives in this file.

Rules followed here:
- Every connection turns on foreign key enforcement (SQLite has it off by default).
- User input is always passed as a ? parameter, never pasted into the SQL text.
- Writes are committed before the function returns, so the API only reports
  success after the data is saved to disk.
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from app.config import get_db_path

SCHEMA = """
CREATE TABLE IF NOT EXISTS owners (
    owner_id     INTEGER PRIMARY KEY,
    display_name TEXT NOT NULL CHECK (length(trim(display_name)) > 0)
);

CREATE TABLE IF NOT EXISTS requests (
    request_id      INTEGER PRIMARY KEY,
    member_ref      TEXT NOT NULL CHECK (length(member_ref) BETWEEN 1 AND 20),
    category        TEXT NOT NULL
                    CHECK (category IN ('Contact update', 'Membership question', 'Document request')),
    summary         TEXT NOT NULL CHECK (length(summary) BETWEEN 1 AND 200),
    status          TEXT NOT NULL CHECK (status IN ('Open', 'Closed')),
    owner_id        INTEGER NULL REFERENCES owners (owner_id),
    resolution_note TEXT NULL
                    CHECK (resolution_note IS NULL OR length(resolution_note) BETWEEN 1 AND 500),
    created_at      TEXT NOT NULL,
    -- An Open request has no note; a Closed request must have one.
    CHECK ((status = 'Open' AND resolution_note IS NULL)
        OR (status = 'Closed' AND resolution_note IS NOT NULL))
);
"""

# Stage 7 upgrade: the priority column. SQLite fills every existing row with the DEFAULT, so
# old records become Normal without being rewritten. The CHECK allows only the two values.
PRIORITY_COLUMN_SQL = (
    "ALTER TABLE requests ADD COLUMN priority TEXT NOT NULL DEFAULT 'Normal' "
    "CHECK (priority IN ('Normal', 'Urgent'))"
)

# Used by every query that returns requests: adds owner_name through the relationship.
REQUEST_SELECT = """
SELECT r.request_id, r.member_ref, r.category, r.summary, r.status,
       r.priority, r.owner_id, o.display_name AS owner_name, r.resolution_note, r.created_at
FROM requests AS r
LEFT JOIN owners AS o ON o.owner_id = r.owner_id
"""

PRACTICE_OWNERS = [
    (1, "Alex Patel"),
    (2, "Jamie Lee"),
    (3, "Morgan Diaz"),
]

# (request_id, member_ref, category, status, owner_id) from page 8 of the assignment.
_PRACTICE_ROWS = [
    (1, "M100", "Contact update", "Open", 1),
    (2, "M101", "Membership question", "Open", None),
    (3, "M102", "Document request", "Closed", 2),
    (4, "M100", "Membership question", "Open", 2),
    (5, "M103", "Contact update", "Closed", 1),
    (6, "M104", "Document request", "Open", None),
]

PRACTICE_REQUESTS = [
    (
        request_id,
        member_ref,
        category,
        f"Practice request {request_id}",
        status,
        owner_id,
        "Completed in practice" if status == "Closed" else None,
        f"2026-11-0{request_id}T09:00:00Z",
    )
    for request_id, member_ref, category, status, owner_id in _PRACTICE_ROWS
]


@contextmanager
def connect():
    """Open a connection to the database file, with foreign keys on, and always close it."""
    path = get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()


def init_schema():
    """Create the tables if they do not exist yet, then apply upgrades. Data is never deleted."""
    with connect() as conn:
        conn.executescript(SCHEMA)
        conn.commit()
    upgrade_schema()


# ---------- schema upgrade (Stage 7) ----------

def has_priority_column():
    with connect() as conn:
        columns = [row["name"] for row in conn.execute("PRAGMA table_info(requests)")]
    return "priority" in columns


def backup_path():
    """Where the copy made before the priority upgrade is kept, e.g. data/tracker.before-priority.db."""
    path = get_db_path()
    return path.with_name(f"{path.stem}.before-priority{path.suffix}")


def upgrade_schema():
    """Add the priority column if it is missing. Safe to run any number of times.

    - If the column is already there, nothing happens and False is returned.
    - Otherwise a copy of the database file is saved first (see backup_path), then the column
      is added with ALTER TABLE. No row is deleted or re-inserted, so IDs, owners, statuses and
      resolution notes stay exactly as they were. Returns True.
    """
    if has_priority_column():
        return False
    with connect() as conn:
        # sqlite3's backup() makes a consistent copy even while the file is in use.
        with sqlite3.connect(backup_path()) as copy:
            conn.backup(copy)
        copy.close()
        conn.execute(PRIORITY_COLUMN_SQL)
        conn.commit()
    return True


def utc_now_iso():
    """Current time in UTC ISO 8601 format, e.g. 2026-12-08T14:05:00Z."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------- reads ----------

def list_owners():
    with connect() as conn:
        rows = conn.execute(
            "SELECT owner_id, display_name FROM owners ORDER BY owner_id"
        ).fetchall()
    return [dict(row) for row in rows]


def list_requests(status=None, priority=None):
    """Return requests newest first. status and/or priority narrow the list; both must match."""
    conditions = []
    params = []
    if status is not None:
        conditions.append("r.status = ?")
        params.append(status)
    if priority is not None:
        conditions.append("r.priority = ?")
        params.append(priority)
    sql = REQUEST_SELECT
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY r.created_at DESC, r.request_id DESC"
    with connect() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(row) for row in rows]


def owner_exists(owner_id):
    """True if an owner with this ID is in the owners table."""
    with connect() as conn:
        row = conn.execute("SELECT 1 FROM owners WHERE owner_id = ?", (owner_id,)).fetchone()
    return row is not None


def get_request(request_id):
    """Return one request as a dict, or None if the ID does not exist."""
    with connect() as conn:
        row = conn.execute(REQUEST_SELECT + " WHERE r.request_id = ?", (request_id,)).fetchone()
    return dict(row) if row else None


# ---------- writes ----------

def insert_request(member_ref, category, summary, priority="Normal"):
    """Save a new request and return the stored record.

    The inputs are already validated and trimmed by app.rules. The server decides the
    rest: status is always Open, no owner, no resolution note, created_at is now (UTC),
    and SQLite generates request_id.
    """
    with connect() as conn:
        cursor = conn.execute(
            """
            INSERT INTO requests
                (member_ref, category, summary, priority, status, owner_id, resolution_note, created_at)
            VALUES (?, ?, ?, ?, 'Open', NULL, NULL, ?)
            """,
            (member_ref, category, summary, priority, utc_now_iso()),
        )
        conn.commit()
        new_id = cursor.lastrowid
    return get_request(new_id)


def update_owner(request_id, owner_id):
    """Set (or clear, with None) the owner of an Open request.

    The WHERE clause only matches an Open request, so a Closed one is never changed.
    Returns True if a row was updated, False if the request was not Open (or not found).
    """
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE requests SET owner_id = ? WHERE request_id = ? AND status = 'Open'",
            (owner_id, request_id),
        )
        conn.commit()
    return cursor.rowcount == 1


def update_priority(request_id, priority):
    """Set the priority (Normal or Urgent) of an Open request.

    Like update_owner, the WHERE clause only matches an Open request, so a Closed one keeps
    its priority. Returns True if a row was updated, False if the request was not Open.
    """
    with connect() as conn:
        cursor = conn.execute(
            "UPDATE requests SET priority = ? WHERE request_id = ? AND status = 'Open'",
            (priority, request_id),
        )
        conn.commit()
    return cursor.rowcount == 1


def close_request(request_id, resolution_note):
    """Close an Open request with a resolution note. The owner is left as it is (even if none).

    The WHERE clause only matches an Open request, so a second closure changes nothing.
    Returns True if a row was updated, False if the request was not Open (or not found).
    """
    with connect() as conn:
        cursor = conn.execute(
            """
            UPDATE requests
            SET status = 'Closed', resolution_note = ?
            WHERE request_id = ? AND status = 'Open'
            """,
            (resolution_note, request_id),
        )
        conn.commit()
    return cursor.rowcount == 1


# ---------- practice data ----------

def _insert_practice_rows(conn):
    """Insert the page 8 records that are missing. Rows that already exist are left alone."""
    owners_added = conn.executemany(
        "INSERT OR IGNORE INTO owners (owner_id, display_name) VALUES (?, ?)",
        PRACTICE_OWNERS,
    ).rowcount
    requests_added = conn.executemany(
        """
        INSERT OR IGNORE INTO requests
            (request_id, member_ref, category, summary, status, owner_id, resolution_note, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        PRACTICE_REQUESTS,
    ).rowcount
    return owners_added, requests_added


def seed_practice_data():
    """Safe to run any number of times: adds missing practice rows, never duplicates or overwrites."""
    init_schema()
    with connect() as conn:
        added = _insert_practice_rows(conn)
        conn.commit()
    return added


def reset_practice_data():
    """DESTRUCTIVE: delete every request and owner, then restore the exact practice dataset."""
    init_schema()
    with connect() as conn:
        conn.execute("DELETE FROM requests")
        conn.execute("DELETE FROM owners")
        added = _insert_practice_rows(conn)
        conn.commit()
    return added
