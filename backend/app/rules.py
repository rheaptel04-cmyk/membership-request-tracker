"""Business rules for request data (page 2 of the assignment).

FastAPI uses these Pydantic models to check incoming JSON before any SQL runs.
If a check fails, FastAPI answers 422 and nothing is saved.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StrictInt, StringConstraints

CATEGORIES = ("Contact update", "Membership question", "Document request")
STATUSES = ("Open", "Closed")
PRIORITIES = ("Normal", "Urgent")

Category = Literal["Contact update", "Membership question", "Document request"]
StatusFilter = Literal["Open", "Closed"]
# Stage 7: exactly these two values. "urgent", "High" or null are refused with 422.
Priority = Literal["Normal", "Urgent"]

# strip_whitespace trims first, so "   " becomes "" and then fails min_length=1.
MemberRef = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
Summary = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
ResolutionNote = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class RequestCreate(BaseModel):
    """The only fields a client may send when creating a request.

    extra="forbid" rejects anything else (for example status, request_id, owner_id or
    created_at), so the client cannot override server-controlled fields.
    """

    model_config = ConfigDict(extra="forbid")

    member_ref: MemberRef
    category: Category
    summary: Summary
    priority: Priority = "Normal"  # optional; if it is left out the request is Normal


class OwnerUpdate(BaseModel):
    """Body of PATCH /api/requests/{id}/owner.

    owner_id must be sent: a whole number (an owner) or null (Unassigned).
    StrictInt refuses "1", 1.5 or true, so only a real integer counts. Whether that
    owner exists is checked against the database in main.py (unknown owner -> 422).
    """

    model_config = ConfigDict(extra="forbid")

    owner_id: StrictInt | None


class CloseRequest(BaseModel):
    """Body of POST /api/requests/{id}/close: a resolution note, 1-500 characters after trimming."""

    model_config = ConfigDict(extra="forbid")

    resolution_note: ResolutionNote


class PriorityUpdate(BaseModel):
    """Body of PATCH /api/requests/{id}/priority: {"priority": "Normal"} or {"priority": "Urgent"}."""

    model_config = ConfigDict(extra="forbid")

    priority: Priority
