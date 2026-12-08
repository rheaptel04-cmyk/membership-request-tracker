"""Where the SQLite database file lives.

There is ONE documented application database:  <project folder>/data/tracker.db
The path is built from this file's location, so it is the same no matter which folder
you run a command from (the backend server, the seed command and the reset command
all use it).

Tests and practice copies can point somewhere else by setting the environment variable
TRACKER_DB_PATH, so they never touch the application database.
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "tracker.db"


def get_db_path() -> Path:
    """Return the absolute path of the database to use right now."""
    override = os.environ.get("TRACKER_DB_PATH")
    return Path(override).resolve() if override else DEFAULT_DB_PATH
