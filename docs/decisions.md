# Decisions

> **DRAFT in plain words. Change anything that does not sound like you, then delete this note.**

## 1. Vite development proxy instead of CORS (Stage 1)

React calls relative paths such as `/api/requests`, and Vite forwards anything under `/api` to
FastAPI on port 8000. The browser only ever talks to one address, so the backend needs no CORS
settings and the frontend has no hardcoded backend address. See README section 3.

## 2. A request can be closed without an owner (Stage 4)

**The rule in this version:** an Open request can be closed whether or not someone is assigned.
Closing keeps whatever owner it had, including none.

**Why:** this is the rule the assignment sets for this small version. It keeps closing simple:
some requests are quick (for example, a membership question answered on the spot) and nobody
needs to be assigned first just to close them. It also means closing never fails because of a
missing owner, so the only reasons a close can fail are: the request does not exist (404), it
is already Closed (409), or the resolution note is missing, blank or too long (422).

**The cost:** for a closed request with no owner, the record does not say who solved it.
A real team might decide that every closed request must show who was responsible.

**What would change if an owner became mandatory:**

- **Backend rule** (`backend/app/main.py`, `close_request`): before closing, check that the
  request has an `owner_id`; if not, refuse with a clear error (for example 409 "Assign an owner
  before closing this request").
- **Database (optional extra safety)** (`backend/app/db.py`): the `UPDATE` in `close_request`
  could also require `owner_id IS NOT NULL`, or a CHECK constraint could say a Closed row must
  have an owner. Existing closed rows with no owner would then need to be fixed first.
- **Frontend** (`frontend/src/components/RequestDetail.jsx`): disable "Close request" and
  explain why while the request is Unassigned.
- **Tests:** `test_close_without_owner_is_allowed` in `backend/tests/test_assign_close.py`
  would flip to expect an error, plus a new test that closing with an owner still works.
- **Docs:** this note, the acceptance criteria in `requirements.md`, and the README API table.

## 3. Which layer enforces the Open/Closed rule (Stage 4)

The detail view disables the owner and close controls for Closed requests, but that only helps
people using the page. Anyone can send a request straight to the API (for example from
`/docs` or `curl`), so the backend checks the rule itself:

- `require_open()` in `backend/app/main.py` answers **409** if the request is already Closed.
- The SQL in `db.update_owner()` and `db.close_request()` ends with
  `WHERE request_id = ? AND status = 'Open'`, so even if two closes arrive at the same moment,
  only one can change the row. The second one changes 0 rows and gets 409.

## 4. Errors the frontend shows

FastAPI sends errors in two shapes: a plain sentence (404, 409, unknown owner) or a list of field
problems (422 from validation). `frontend/src/api.js` (`readableError`) turns both into one
readable sentence, and a stopped backend becomes "The server is unavailable ... Check that the
backend is running."
