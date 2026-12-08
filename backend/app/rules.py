"""Business rules for request data (page 2 of the assignment).

FastAPI uses these Pydantic models to check incoming JSON before any SQL runs.
If a check fails, FastAPI answers 422 and nothing is saved.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, StringConstraints

CATEGORIES = ("Contact update", "Membership question", "Document request")
STATUSES = ("Open", "Closed")

Category = Literal["Contact update", "Membership question", "Document request"]
StatusFilter = Literal["Open", "Closed"]

# strip_whitespace trims first, so "   " becomes "" and then fails min_length=1.
MemberRef = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
Summary = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


class RequestCreate(BaseModel):
    """The only fields a client may send when creating a request.

    extra="forbid" rejects anything else (for example status, request_id, owner_id or
    created_at), so the client cannot override server-controlled fields.
    """

    model_config = ConfigDict(extra="forbid")

    member_ref: MemberRef
    category: Category
    summary: Summary
