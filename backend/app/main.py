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
from app.rules import CloseRequest, OwnerUpdate, Priority, PriorityUpdate, RequestCreate, StatusFilter


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ordinary startup only creates missing tables and adds missing columns (the Stage 7
    # priority upgrade). It never deletes or reseeds data.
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
def get_requests(status: StatusFilter | None = None, priority: Priority | None = None):
    """List requests, newest first.

    ?status=Open or ?status=Closed and ?priority=Normal or ?priority=Urgent filter the list;
    leave one out for All. Both together means a request must match both.
    FastAPI rejects any other value with 422 before the query runs.
    """
    return db.list_requests(status, priority)


def find_request_or_404(request_id):
    """Return the stored request, or stop with 404 if that ID does not exist."""
    found = db.get_request(request_id)
    if found is None:
        raise HTTPException(status_code=404, detail=f"Request {request_id} was not found.")
    return found


def require_open(request):
    """Business rule: only Open requests can be assigned, re-prioritised or closed (else 409)."""
    if request["status"] != "Open":
        raise closed_error(request["request_id"])


def closed_error(request_id):
    return HTTPException(status_code=409, detail=f"Request {request_id} is closed and cannot be changed.")


@app.get("/api/requests/{request_id}")
def get_request(request_id: int):
    """Return one request, or 404 if that ID does not exist."""
    return find_request_or_404(request_id)


@app.post("/api/requests", status_code=201)
def create_request(payload: RequestCreate):
    """Create a request. The body has already passed the rules in app/rules.py (else 422)."""
    return db.insert_request(payload.member_ref, payload.category, payload.summary, payload.priority)


@app.patch("/api/requests/{request_id}/owner")
def update_owner(request_id: int, payload: OwnerUpdate):
    """Assign an Open request to a staff member, or unassign it with owner_id null.

    404 unknown request, 409 request is Closed, 422 owner does not exist.
    """
    request = find_request_or_404(request_id)
    require_open(request)
    if payload.owner_id is not None and not db.owner_exists(payload.owner_id):
        raise HTTPException(status_code=422, detail=f"Owner {payload.owner_id} does not exist.")
    if not db.update_owner(request_id, payload.owner_id):
        # Safety net: the UPDATE only matches Open rows, so if it was closed in the meantime, 409.
        raise closed_error(request_id)
    return db.get_request(request_id)


@app.patch("/api/requests/{request_id}/priority")
def update_priority(request_id: int, payload: PriorityUpdate):
    """Stage 7: set an Open request to Normal or Urgent.

    404 unknown request, 409 request is Closed, 422 any other priority value.
    """
    request = find_request_or_404(request_id)
    require_open(request)
    if not db.update_priority(request_id, payload.priority):
        # Safety net: the UPDATE only matches Open rows, so if it was closed in the meantime, 409.
        raise closed_error(request_id)
    return db.get_request(request_id)


@app.post("/api/requests/{request_id}/close")
def close_request(request_id: int, payload: CloseRequest):
    """Close an Open request with a resolution note. The owner is kept, even if there is none.

    404 unknown request, 409 already Closed, 422 missing/blank/too long note.
    """
    request = find_request_or_404(request_id)
    require_open(request)
    if not db.close_request(request_id, payload.resolution_note):
        # Safety net: the UPDATE only matches Open rows, so if it was closed in the meantime, 409.
        raise closed_error(request_id)
    return db.get_request(request_id)
