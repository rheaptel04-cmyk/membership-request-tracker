"""API entry point: creates the FastAPI app and defines the HTTP endpoints.

Start it from the backend/ folder with:  uvicorn app.main:app --reload --port 8000

Layers, so each part is easy to find:
- this file:   endpoints (URLs, status codes, turning results into HTTP responses)
- app/rules.py: business rules for incoming data (what a valid request looks like)
- app/db.py:    every SQL statement and the database connection
"""

from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException

from app import db
from app.config import get_db_path
from app.rules import RequestCreate, StatusFilter


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ordinary startup only creates missing tables. It never deletes or reseeds data.
    db.init_schema()
    print(f"Using database: {get_db_path()}")
    yield


app = FastAPI(title="Membership Request Tracker API", lifespan=lifespan)


@app.get("/api/health")
def health():
    """Prove the backend process is running and answering HTTP requests.

    The server time changes on every call, so the page can show it is a live response,
    not hardcoded text. It says nothing yet about the database.
    """
    return {
        "status": "ok",
        "service": "membership-request-tracker-api",
        "server_time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


@app.get("/api/owners")
def get_owners():
    """Return the staff members who can own a request."""
    return db.list_owners()


@app.get("/api/requests")
def get_requests(status: StatusFilter | None = None):
    """List requests, newest first. ?status=Open or ?status=Closed filters; omit it for All.

    FastAPI rejects any other status value with 422 before the query runs.
    """
    return db.list_requests(status)


@app.get("/api/requests/{request_id}")
def get_request(request_id: int):
    """Return one request, or 404 if that ID does not exist."""
    found = db.get_request(request_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Request {request_id} was not found.")
    return found


@app.post("/api/requests", status_code=201)
def create_request(payload: RequestCreate):
    """Create a request. The body has already passed the rules in app/rules.py (else 422)."""
    return db.insert_request(payload.member_ref, payload.category, payload.summary)
