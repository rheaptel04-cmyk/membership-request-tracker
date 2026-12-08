"""API entry point: creates the FastAPI app and defines the HTTP endpoints.

Start it from the backend/ folder with:  uvicorn app.main:app --reload --port 8000
"""

from datetime import datetime, timezone

from fastapi import FastAPI

app = FastAPI(title="Membership Request Tracker API")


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
