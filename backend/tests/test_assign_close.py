"""Stage 4: assigning owners and closing requests (rules on page 2 of the assignment).

Practice data used here: request 1 is Open with owner 1, request 2 is Open and unassigned,
request 3 is Closed with owner 2.
"""

import pytest

from app import db


def stored(request_id):
    """Read the row straight from the database, to prove what was (or was not) saved."""
    return db.get_request(request_id)


# ---------- assign / unassign ----------

def test_assign_open_request(seeded, client):
    response = client.patch("/api/requests/2/owner", json={"owner_id": 3})
    assert response.status_code == 200
    body = response.json()
    assert body["owner_id"] == 3
    assert body["owner_name"] == "Morgan Diaz"
    assert body["status"] == "Open"
    assert stored(2)["owner_id"] == 3


def test_reassign_to_another_owner(seeded, client):
    response = client.patch("/api/requests/1/owner", json={"owner_id": 2})
    assert response.status_code == 200
    assert response.json()["owner_name"] == "Jamie Lee"


def test_unassign_with_null(seeded, client):
    response = client.patch("/api/requests/1/owner", json={"owner_id": None})
    assert response.status_code == 200
    assert response.json()["owner_id"] is None
    assert response.json()["owner_name"] is None
    assert stored(1)["owner_id"] is None


def test_assign_unknown_owner_is_422_and_changes_nothing(seeded, client):
    before = stored(1)
    response = client.patch("/api/requests/1/owner", json={"owner_id": 99})
    assert response.status_code == 422
    assert response.json()["detail"] == "Owner 99 does not exist."
    assert stored(1) == before


@pytest.mark.parametrize("body", [{}, {"owner_id": "1"}, {"owner_id": 1.5}, {"owner_id": True},
                                  {"owner_id": 1, "status": "Closed"}])
def test_assign_bad_body_is_422(seeded, client, body):
    before = stored(1)
    assert client.patch("/api/requests/1/owner", json=body).status_code == 422
    assert stored(1) == before


def test_assign_closed_request_is_409_and_changes_nothing(seeded, client):
    before = stored(3)
    response = client.patch("/api/requests/3/owner", json={"owner_id": 1})
    assert response.status_code == 409
    assert stored(3) == before


def test_unassign_closed_request_is_409(seeded, client):
    assert client.patch("/api/requests/3/owner", json={"owner_id": None}).status_code == 409
    assert stored(3)["owner_id"] == 2


def test_assign_unknown_request_is_404(seeded, client):
    assert client.patch("/api/requests/999/owner", json={"owner_id": 1}).status_code == 404


# ---------- close ----------

def test_close_open_request_keeps_owner(seeded, client):
    response = client.post("/api/requests/1/close", json={"resolution_note": "  Updated the phone number  "})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "Closed"
    assert body["resolution_note"] == "Updated the phone number"  # trimmed
    assert body["owner_id"] == 1
    assert body["owner_name"] == "Alex Patel"
    assert stored(1)["status"] == "Closed"


def test_close_without_owner_is_allowed(seeded, client):
    response = client.post("/api/requests/2/close", json={"resolution_note": "Answered by phone"})
    assert response.status_code == 200
    assert response.json()["status"] == "Closed"
    assert response.json()["owner_id"] is None


@pytest.mark.parametrize("body", [{}, {"resolution_note": ""}, {"resolution_note": "    "},
                                  {"resolution_note": "x" * 501}, {"resolution_note": None},
                                  {"resolution_note": "ok", "status": "Open"}])
def test_close_bad_note_is_422_and_stays_open(seeded, client, body):
    before = stored(1)
    assert client.post("/api/requests/1/close", json=body).status_code == 422
    assert stored(1) == before


def test_close_note_of_500_characters_is_allowed(seeded, client):
    response = client.post("/api/requests/1/close", json={"resolution_note": "x" * 500})
    assert response.status_code == 200


def test_second_closure_is_409_and_keeps_first_note(seeded, client):
    assert client.post("/api/requests/2/close", json={"resolution_note": "First note"}).status_code == 200
    response = client.post("/api/requests/2/close", json={"resolution_note": "Second note"})
    assert response.status_code == 409
    assert response.json()["detail"] == "Request 2 is closed and cannot be changed."
    assert stored(2)["resolution_note"] == "First note"


def test_close_already_closed_seed_request_is_409(seeded, client):
    assert client.post("/api/requests/3/close", json={"resolution_note": "Again"}).status_code == 409
    assert stored(3)["resolution_note"] == "Completed in practice"


def test_close_unknown_request_is_404(seeded, client):
    assert client.post("/api/requests/999/close", json={"resolution_note": "Done"}).status_code == 404


def test_closed_request_cannot_be_reassigned_after_closing_through_api(seeded, client):
    client.post("/api/requests/1/close", json={"resolution_note": "Done"})
    assert client.patch("/api/requests/1/owner", json={"owner_id": 2}).status_code == 409
    assert stored(1)["owner_id"] == 1


def test_full_workflow_survives_new_connection(seeded, client):
    created = client.post("/api/requests", json={"member_ref": "M200", "category": "Document request",
                                                 "summary": "Send renewal letter"}).json()
    rid = created["request_id"]
    client.patch(f"/api/requests/{rid}/owner", json={"owner_id": 2})
    client.patch(f"/api/requests/{rid}/owner", json={"owner_id": None})
    client.post(f"/api/requests/{rid}/close", json={"resolution_note": "Letter sent"})
    # db.get_request opens a fresh connection, so this proves the changes were committed.
    row = stored(rid)
    assert (row["status"], row["owner_id"], row["resolution_note"]) == ("Closed", None, "Letter sent")


# ---------- database functions directly ----------

def test_db_update_owner_does_not_touch_closed_rows(seeded):
    assert db.update_owner(3, 1) is False
    assert stored(3)["owner_id"] == 2


def test_db_close_request_does_not_touch_closed_rows(seeded):
    assert db.close_request(3, "Overwrite") is False
    assert stored(3)["resolution_note"] == "Completed in practice"
