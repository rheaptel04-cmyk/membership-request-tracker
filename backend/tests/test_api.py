import pytest

from app import db

VALID = {"member_ref": "M100", "category": "Contact update", "summary": "Update phone number"}


def request_count():
    return len(db.list_requests())


# ---------- owners ----------

def test_owners_returns_three_staff(seeded, client):
    response = client.get("/api/owners")
    assert response.status_code == 200
    assert response.json() == [
        {"owner_id": 1, "display_name": "Alex Patel"},
        {"owner_id": 2, "display_name": "Jamie Lee"},
        {"owner_id": 3, "display_name": "Morgan Diaz"},
    ]


# ---------- list ----------

def test_list_all_newest_first(seeded, client):
    response = client.get("/api/requests")
    assert response.status_code == 200
    assert [r["request_id"] for r in response.json()] == [6, 5, 4, 3, 2, 1]


@pytest.mark.parametrize("status, expected_ids", [("Open", [6, 4, 2, 1]), ("Closed", [5, 3])])
def test_list_filtered_by_status(seeded, client, status, expected_ids):
    body = client.get("/api/requests", params={"status": status}).json()
    assert [r["request_id"] for r in body] == expected_ids
    assert all(r["status"] == status for r in body)


def test_list_breaks_created_at_ties_by_request_id(seeded, client):
    with db.connect() as conn:
        conn.execute("UPDATE requests SET created_at = '2026-11-10T09:00:00Z' WHERE request_id IN (2, 3)")
        conn.commit()
    ids = [r["request_id"] for r in client.get("/api/requests").json()]
    assert ids[:2] == [3, 2]


def test_list_empty_is_empty_array(client):
    response = client.get("/api/requests", params={"status": "Closed"})
    assert response.status_code == 200
    assert response.json() == []


def test_list_rejects_unknown_status(seeded, client):
    assert client.get("/api/requests", params={"status": "Pending"}).status_code == 422


def test_list_includes_owner_name(seeded, client):
    by_id = {r["request_id"]: r for r in client.get("/api/requests").json()}
    assert by_id[1]["owner_name"] == "Alex Patel"
    assert by_id[2]["owner_name"] is None


# ---------- detail ----------

def test_detail_returns_record(seeded, client):
    response = client.get("/api/requests/4")
    assert response.status_code == 200
    assert response.json() == {
        "request_id": 4,
        "member_ref": "M100",
        "category": "Membership question",
        "summary": "Practice request 4",
        "status": "Open",
        "priority": "Normal",  # Stage 7: existing records are Normal
        "owner_id": 2,
        "owner_name": "Jamie Lee",
        "resolution_note": None,
        "created_at": "2026-11-04T09:00:00Z",
    }


def test_detail_unknown_id_is_404(seeded, client):
    assert client.get("/api/requests/9999").status_code == 404


# ---------- create ----------

def test_create_valid_request(seeded, client):
    response = client.post("/api/requests", json=VALID)
    assert response.status_code == 201
    body = response.json()
    assert body["request_id"] == 7
    assert body["status"] == "Open"
    assert body["owner_id"] is None
    assert body["owner_name"] is None
    assert body["resolution_note"] is None
    assert body["created_at"].endswith("Z")
    # It was really saved: a separate GET reads it back from the database.
    assert client.get("/api/requests/7").json() == body
    assert client.get("/api/requests").json()[0]["request_id"] == 7


def test_create_trims_spaces(client):
    body = client.post(
        "/api/requests",
        json={"member_ref": "  M200 ", "category": "Document request", "summary": "  Need a letter  "},
    ).json()
    assert body["member_ref"] == "M200"
    assert body["summary"] == "Need a letter"


def test_create_allows_maximum_lengths(client):
    payload = {**VALID, "member_ref": "M" * 20, "summary": "s" * 200}
    assert client.post("/api/requests", json=payload).status_code == 201


def test_same_member_ref_can_be_used_twice(client):
    assert client.post("/api/requests", json=VALID).status_code == 201
    assert client.post("/api/requests", json=VALID).status_code == 201


@pytest.mark.parametrize(
    "change",
    [
        {"member_ref": ""},
        {"member_ref": "   "},
        {"member_ref": "M" * 21},
        {"member_ref": None},
        {"summary": ""},
        {"summary": "    "},
        {"summary": "s" * 201},
        {"category": "Billing"},
        {"category": "contact update"},
        {"status": "Closed"},
        {"request_id": 500},
        {"owner_id": 1},
        {"created_at": "2020-01-01T00:00:00Z"},
    ],
)
def test_create_rejects_invalid_input_without_saving(seeded, client, change):
    before = request_count()
    response = client.post("/api/requests", json={**VALID, **change})
    assert response.status_code == 422
    assert request_count() == before


@pytest.mark.parametrize("missing", ["member_ref", "category", "summary"])
def test_create_rejects_missing_field(seeded, client, missing):
    payload = {k: v for k, v in VALID.items() if k != missing}
    assert client.post("/api/requests", json=payload).status_code == 422
    assert request_count() == 6
