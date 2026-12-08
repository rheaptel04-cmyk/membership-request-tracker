"""Inspect command:  python -m app.show [request_id]   (run from the backend/ folder)

Prints the absolute database path, then either one stored row or a count of rows.
Useful to prove a record is really in the database file after a restart.
"""

import sys

from app import db
from app.config import get_db_path

if __name__ == "__main__":
    print(f"Database: {get_db_path()}")
    if len(sys.argv) > 1:
        row = db.get_request(int(sys.argv[1]))
        print(row if row else f"No request with ID {sys.argv[1]}")
    else:
        print(f"{len(db.list_owners())} owners, {len(db.list_requests())} requests")
