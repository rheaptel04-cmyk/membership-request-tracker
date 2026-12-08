# Test results

> **TEMPLATE — fill in yourself.** The Expected column comes from the assignment. Run each check
> yourself and write what actually happened in the Actual column, then Pass/Fail. Mark anything
> you could not run as **Unverified**.

## Automated tests

| Date | Command | Result |
|------|---------|--------|
| | `cd backend && source .venv/bin/activate && python -m pytest -v` | e.g. "38 passed" |

## Stage 1 manual checks

| # | Steps | Expected | Actual | Pass/Fail |
|---|-------|----------|--------|-----------|
| 1.1 | Start backend and frontend from the README. Open http://localhost:5173 | Page shows "Backend says: ok" and a server time that changes after "Check again" | | |
| 1.2 | Developer tools → Network tab → click "Check again" → select the `health` request | URL `http://localhost:5173/api/health`, status 200, JSON body with `status: "ok"` | | |
| 1.3 | Stop the backend (Ctrl+C), click "Check again" | Readable failure message, no crash | | |
| 1.4 | Restart the backend, click "Check again" | "Backend says: ok" again | | |

## Stage 2 manual checks (use http://127.0.0.1:8000/docs)

| # | Steps | Expected | Actual | Pass/Fail |
|---|-------|----------|--------|-----------|
| 2.1 | `POST /api/requests` with `{"member_ref": "M100", "category": "Contact update", "summary": "Change email address"}` | 201, response has a new `request_id` (write it here), status Open | Submitted JSON: <br> Status: <br> ID: | |
| 2.2 | `GET /api/requests/{that id}` | Same values; `status` Open, `owner_id` null, `owner_name` null, `resolution_note` null | | |
| 2.3 | POST with `"summary": ""` | 422, nothing saved | | |
| 2.4 | POST with `"summary": "     "` (spaces only) | 422, nothing saved | | |
| 2.5 | POST with `"category": "Billing"` | 422, nothing saved | | |
| 2.6 | POST with an extra `"status": "Closed"` | 422 (server-controlled field cannot be set), nothing saved | | |
| 2.7 | `GET /api/requests?status=Open` | Only Open requests, newest first | | |
| 2.8 | `GET /api/requests?status=Closed` | Only Closed requests, newest first | | |
| 2.9 | `GET /api/requests` (no status) | All requests, newest first | | |
| 2.10 | `GET /api/requests/99999` | 404 | | |
| 2.11 | Stop and restart the backend, then `GET /api/requests/{your id}` | Record still there | | |
| 2.12 | `python -m app.show {your id}` | Prints the absolute path of `data/tracker.db` and the matching row | Path: | |

"Nothing saved" check: count the list before and after, or run `python -m app.show`.
