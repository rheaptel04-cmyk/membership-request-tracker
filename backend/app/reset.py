"""Reset command:  python -m app.reset --yes   (run from the backend/ folder)

DELETES every request and owner in the database, then restores the exact fictional
practice dataset from page 8. Without --yes it only explains what it would do.
"""

import sys

from app import db
from app.config import get_db_path

if __name__ == "__main__":
    path = get_db_path()
    if "--yes" not in sys.argv[1:]:
        print(f"This would DELETE all requests and owners in {path}")
        print("and restore the practice dataset. To do it, run:  python -m app.reset --yes")
        sys.exit(1)
    owners_added, requests_added = db.reset_practice_data()
    print(f"Database: {path}")
    print(f"Reset done: {owners_added} owners and {requests_added} requests restored.")
