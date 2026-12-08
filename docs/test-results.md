# Test results

> **How this file was filled in:** On 2026-12-08 Claude ran every check below on a copy of the
> project in its cloud environment, and wrote down what actually happened. The column
> **"Seen on my Mac"** is for me: tick it once I have repeated the check on my own computer.
> Checks that need my own eyes in my own browser are marked **"Still to do on my Mac"**.

## Automated tests

| Date | Where | Command | Result | Seen on my Mac |
|------|-------|---------|--------|----------------|
| 2026-12-08 | Claude's cloud copy | `cd backend && source .venv/bin/activate && python -m pytest -v` | 38 passed, 0 failed | |

## Stage 1 manual checks

| # | Steps | Expected | Actual (Claude's cloud copy, 2026-12-08) | Pass/Fail | Seen on my Mac |
|---|-------|----------|-------------------------------------------|-----------|----------------|
| 1.1 | Start backend and frontend from the README. Open http://localhost:5173 | Page shows "Backend says: ok" and a server time that changes after "Check again" | Page showed "Backend says: ok, Server time (UTC): 2026-12-08T05:35:19Z". After "Check again" it showed 05:35:20Z, so the text comes from the backend, not hardcoded | Pass | |
| 1.2 | Developer tools → Network tab → click "Check again" → select the `health` request | URL `http://localhost:5173/api/health`, status 200, JSON body with `status: "ok"` | Request URL `http://localhost:5173/api/health`, status 200, body `{"status":"ok","service":"membership-request-tracker-api","server_time":"2026-12-08T05:35:19Z"}`. (Recorded by an automated browser; the Network tab itself is **still to do on my Mac**) | Pass | |
| 1.3 | Stop the backend (Ctrl+C), click "Check again" | Readable failure message, no crash | "The server is unavailable (HTTP 502). Check that the backend is running." | Pass | |
| 1.4 | Restart the backend, click "Check again" | "Backend says: ok" again | "Backend says: ok, Server time (UTC): 2026-12-08T05:35:25Z" | Pass | |

## Stage 2 manual checks (use http://127.0.0.1:8000/docs)

Claude sent these to the API directly (the same requests the /docs page sends). The database was
reset to the 6 practice records first, so the new request got ID 7.

| # | Steps | Expected | Actual (Claude's cloud copy, 2026-12-08) | Pass/Fail | Seen on my Mac |
|---|-------|----------|-------------------------------------------|-----------|----------------|
| 2.1 | `POST /api/requests` with `{"member_ref": "M100", "category": "Contact update", "summary": "Change email address"}` | 201, response has a new `request_id`, status Open | Status 201. `request_id` 7, status Open, created_at 2026-12-08T05:35:32Z | Pass | |
| 2.2 | `GET /api/requests/7` | Same values; `status` Open, `owner_id` null, `owner_name` null, `resolution_note` null | Same values as 2.1: Open, owner_id null, owner_name null, resolution_note null | Pass | |
| 2.3 | POST with `"summary": ""` | 422, nothing saved | 422 "String should have at least 1 character". Request count stayed 7 | Pass | |
| 2.4 | POST with `"summary": "     "` (spaces only) | 422, nothing saved | 422 "String should have at least 1 character" (spaces are trimmed first). Count stayed 7 | Pass | |
| 2.5 | POST with `"category": "Billing"` | 422, nothing saved | 422 "Input should be 'Contact update', 'Membership question' or 'Document request'". Count stayed 7 | Pass | |
| 2.6 | POST with an extra `"status": "Closed"` | 422 (server-controlled field cannot be set), nothing saved | 422 "Extra inputs are not permitted" on `status`. Count stayed 7 | Pass | |
| 2.7 | `GET /api/requests?status=Open` | Only Open requests, newest first | IDs 7, 6, 4, 2, 1, all Open | Pass | |
| 2.8 | `GET /api/requests?status=Closed` | Only Closed requests, newest first | IDs 5, 3, both Closed | Pass | |
| 2.9 | `GET /api/requests` (no status) | All requests, newest first | IDs 7, 6, 5, 4, 3, 2, 1 | Pass | |
| 2.10 | `GET /api/requests/99999` | 404 | 404 "Request 99999 was not found." | Pass | |
| 2.11 | Stop and restart the backend, then `GET /api/requests/7` | Record still there | Same record returned after restart. Startup printed `Using database: .../data/tracker.db` | Pass | |
| 2.12 | `python -m app.show 7` | Prints the absolute path of `data/tracker.db` and the matching row | Printed the database path ending in `/membership-request-tracker/data/tracker.db` and the row for ID 7 with the same values. (On my Mac the path will start with `/Users/<me>/...`; **still to do on my Mac**) | Pass | |
