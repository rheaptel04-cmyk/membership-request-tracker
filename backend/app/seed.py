"""Seed command:  python -m app.seed   (run from the backend/ folder)

Adds the fictional practice owners and requests from page 8 if they are missing.
Running it twice does not create duplicates and does not overwrite your changes.
"""

from app import db
from app.config import get_db_path

if __name__ == "__main__":
    owners_added, requests_added = db.seed_practice_data()
    print(f"Database: {get_db_path()}")
    print(f"Added {owners_added} owners and {requests_added} requests (existing rows were kept).")
