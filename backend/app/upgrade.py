"""Upgrade command:  python -m app.upgrade   (run from the backend/ folder)

Stage 7 schema upgrade: adds the priority column (Normal/Urgent) to the requests table
WITHOUT resetting the database. It is repeat-safe: the second run sees the column is
already there and changes nothing.

What it prints, so you can check the upgrade kept your data:
- the database path,
- whether the column was added or was already there,
- where the copy made before the upgrade is kept,
- a comparison of every request's original fields before and after.

The backend also runs the same upgrade when it starts, so an old database never breaks the app.
"""

from app import db
from app.config import get_db_path

ORIGINAL_FIELDS = (
    "request_id", "member_ref", "category", "summary", "status",
    "owner_id", "resolution_note", "created_at",
)


def snapshot():
    """Every request's original eight fields, read straight from the table."""
    with db.connect() as conn:
        rows = conn.execute(
            f"SELECT {', '.join(ORIGINAL_FIELDS)} FROM requests ORDER BY request_id"
        ).fetchall()
    return [tuple(row) for row in rows]


def main():
    print(f"Database: {get_db_path()}")
    with db.connect() as conn:
        conn.executescript(db.SCHEMA)  # make sure the tables exist (does not touch data)
    before = snapshot()
    print(f"Requests before: {len(before)}")

    added = db.upgrade_schema()
    if added:
        print("Added the priority column (existing requests get Normal).")
        print(f"Copy of the database before the upgrade: {db.backup_path()}")
    else:
        print("The priority column is already there. Nothing was changed.")

    after = snapshot()
    with db.connect() as conn:
        counts = dict(conn.execute("SELECT priority, COUNT(*) FROM requests GROUP BY priority").fetchall())
    print(f"Requests after:  {len(after)}")
    print("Original fields unchanged for every request:", "YES" if before == after else "NO - check!")
    print("Priorities now:", counts or "(no requests)")


if __name__ == "__main__":
    main()
