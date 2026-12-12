# Test results

> **How this file was filled in:** On 2026-12-08 Claude ran every check below on a copy of the
> project in its cloud environment, and wrote down what actually happened. The column
> **"Seen on my Mac"** is for me: tick it once I have repeated the check on my own computer.
> Checks that need my own eyes in my own browser are marked **"Still to do on my Mac"**.

## Automated tests

| Date | Where | Command | Result | Seen on my Mac |
|------|-------|---------|--------|----------------|
| 2026-12-08 | Claude's cloud copy | `cd backend && source .venv/bin/activate && python -m pytest -v` | 38 passed, 0 failed | |
| 2026-12-10 | Claude's cloud copy | same | 73 passed, 0 failed (adds 28 assign/close tests and 7 SQL practice tests) | |
| 2026-12-10 | Claude's cloud copy | `cd frontend && npm run build` | Built with no errors | |
| 2026-12-12 | Claude's cloud copy | `python -m pytest -v` | 98 passed, 0 failed (adds 25 priority tests) | |
| 2026-12-12 | Claude's cloud copy | `cd frontend && npm test` | 2 passed (list refresh after close; combined filters) | |
| 2026-12-12 | Claude's cloud copy | `cd frontend && npm run build` | Built with no errors | |

## Stage 1 manual checks

> Since Stage 3 the page shows the tracker instead of the health box. `GET /api/health` still
> exists; the "backend down" check now uses the request list (see 3.6).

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

## Stage 3 manual checks (browser, http://localhost:5173)

Claude ran these on 2026-12-10 with an automated browser after `python -m app.reset --yes`.

| # | Steps | Expected | Actual (Claude's cloud copy, 2026-12-10) | Pass/Fail | Seen on my Mac |
|---|-------|----------|-------------------------------------------|-----------|----------------|
| 3.1 | Open the page | List shows all requests, newest first, Unassigned for no owner | IDs 6, 5, 4, 3, 2, 1. Requests 2 and 6 show "Unassigned" | Pass | |
| 3.2 | Set **Show** to Open | Only Open requests | IDs 6, 4, 2, 1 | Pass | |
| 3.3 | Member M100, summary only spaces, Submit | Error, nothing sent, inputs kept | "Summary is required (spaces only do not count)." Member reference still M100 | Pass | |
| 3.4 | Fill a real summary "Change email address", Submit. Network tab: click the `requests` POST | 201, payload has only member_ref, category, summary; form clears; list refreshes and keeps the filter | Payload `{"member_ref":"M100","category":"Contact update","summary":"Change email address"}`. "Request 7 saved." Form cleared. Filter still Open, list 7, 6, 4, 2, 1. Detail view opened for request 7 | Pass | |
| 3.5 | Refresh the page | Request 7 still in the list | Still there after reload | Pass | |
| 3.6 | Stop the backend (Ctrl+C), fill M300 / "Backend down test", Submit | Readable error, inputs kept, Submit usable again | "The server is unavailable (HTTP 502). Check that the backend is running." Inputs kept, Submit enabled. Changing the filter also showed the error with a "Try again" button | Pass | |
| 3.7 | Restart the backend, click Submit again | Saved | "Request 8 saved." | Pass | |

## Stage 4 manual checks

| # | Steps | Expected | Actual (Claude's cloud copy, 2026-12-10) | Pass/Fail | Seen on my Mac |
|---|-------|----------|-------------------------------------------|-----------|----------------|
| 4.1 | Detail of request 7: Owner = Jamie Lee, Save owner. Network: PATCH payload | `{"owner_id":2}`, list shows Jamie Lee | Payload `{"owner_id":2}`, "Owner saved.", list row shows Jamie Lee | Pass | |
| 4.2 | Owner = Unassigned, Save owner | Payload `{"owner_id":null}`, list shows Unassigned | As expected | Pass | |
| 4.3 | Resolution note only spaces, Close request | Error, stays Open | "A resolution note is required to close a request." Still Open | Pass | |
| 4.4 | Note "Email updated in the system", Close request | Status Closed, note shown, controls disabled | "Request closed." Status Closed, note shown, owner dropdown and Save owner disabled, close form hidden, "This request is closed, so it is read-only." | Pass | |
| 4.5 | Refresh, Show = Closed, View 7 | Still Closed with the note | IDs 7, 5, 3; request 7 shows the note | Pass | |
| 4.6 | `/docs`: `PATCH /api/requests/1/owner` with `{"owner_id": 99}` | 422, owner unchanged | 422 "Owner 99 does not exist." (pytest also checks the row did not change) | Pass | |
| 4.7 | `/docs`: `POST /api/requests/7/close` again with a note | 409, first note kept | 409 "Request 7 is closed and cannot be changed." | Pass | |
| 4.8 | `/docs`: `PATCH /api/requests/7/owner` on the closed request | 409 | 409 (covered by `test_assign_closed_request_is_409_and_changes_nothing`) | Pass | |
| 4.9 | `/docs`: close with `{"resolution_note": "   "}` | 422, stays Open | 422 (covered by `test_close_bad_note_is_422_and_stays_open`) | Pass | |

## Stage 5 SQL practice

| # | Steps | Expected (page 9) | Actual (Claude's cloud copy, 2026-12-10) | Pass/Fail | Seen on my Mac |
|---|-------|-------------------|-------------------------------------------|-----------|----------------|
| 5.1 | `python -m app.practice run` | A: 6 rows, 8 columns. B: Open 1, 2, 4, 6; Closed 3, 5. C: Closed 2, Open 4. D: 2 and 6 NULL; INNER JOIN drops 2 and 6. E: 6 then 5 | All exactly as expected (full output in `docs/sql-practice.md`) | Pass | |
| 5.2 | Rollback block | Inside: owner 1. After ROLLBACK: NULL | (2, 1) then (2, None) | Pass | |
| 5.3 | INSERT then targeted DELETE | New ID 7, 7 rows; then 1 deleted, 6 rows | As expected | Pass | |

## Stage 6: the page 10 check table

Claude ran everything on 2026-12-12 on the final code (after Stage 7). "API tests" means
`python -m pytest -v`; test names are in `backend/tests/`. Browser checks were done with an
automated browser after `python -m app.reset --yes`; the ones marked **still to do on my Mac**
need my own eyes.

| Check | Expected | Actual | Pass/Fail | How it was checked | Seen on my Mac |
|-------|----------|--------|-----------|--------------------|----------------|
| Valid creation | 201; one new Open record; survives restart | 201, Open, no owner, no note; still there after backend restart | Pass | `test_create_valid_request`, `test_full_workflow_survives_new_connection`, `test_priority_survives_backend_restart`; browser: create request 7, restart backend, reload | |
| Invalid creation | Missing / spaces-only / too long / bad category rejected; no insert | 422 for each; request count unchanged | Pass | `test_create_rejects_invalid_input_without_saving`, `test_create_rejects_missing_field`, `test_create_rejects_other_priorities_without_saving` | |
| Assignment | Valid owner and null accepted; unknown owner rejected without change | 200 for owner and null; 422 for owner 99, row unchanged | Pass | `test_assign_open_request`, `test_unassign_with_null`, `test_assign_unknown_owner_is_422_and_changes_nothing` | |
| Closure | Valid note closes; blank / too long rejected; failed action keeps values | Closes with note, owner kept; 422 for blank and 501 chars, still Open | Pass | `test_close_open_request_keeps_owner`, `test_close_bad_note_is_422_and_stays_open` | |
| Closed record | Repeat close and owner change return 409 without mutation | 409 for both (and for priority), first note and owner kept | Pass | `test_second_closure_is_409_and_keeps_first_note`, `test_assign_closed_request_is_409_and_changes_nothing`, `test_change_priority_of_closed_request_is_409_and_changes_nothing` | |
| Unknown request | Detail, assignment, closure return 404 | 404 for each (and priority) | Pass | `test_detail_unknown_id_is_404`, `test_assign_unknown_request_is_404`, `test_close_unknown_request_is_404`, `test_change_priority_unknown_request_is_404` | |
| Filtering and ordering | Correct subset, newest first, `[]` for no matches | Correct; ties broken by ID; `[]` when empty. Browser: Open + Urgent showed only 7; Closed + Urgent showed "No requests match this filter." | Pass | `test_list_filtered_by_status`, `test_list_breaks_created_at_ties_by_request_id`, `test_list_empty_is_empty_array`, `test_priority_filter_alone_and_combined_with_status`; browser | |
| Browser failure | Backend down: readable error, inputs kept, retry works | "The server is unavailable (HTTP 502). Check that the backend is running."; M301 / "Backend down test" kept; Submit enabled; after restart "Request 8 saved." | Pass | Browser: stop backend, Submit, restart, Submit | **Still to do on my Mac** |
| Persistence and display | Saved record and resolution visible after refresh and restart | Request 7 still Closed, Urgent, with its note after backend restart and reload | Pass | Browser | **Still to do on my Mac** |
| Usability | Labels readable; keyboard reaches controls; loading and empty states clear | Every field has a visible label. Tab order: Member reference → Category → Priority → Summary → Submit → Show → Priority filter → View buttons. "Loading requests…" and "No requests match this filter." shown | Pass | Browser (Tab key) | **Still to do on my Mac** (try Tab and Enter myself) |
| Bug regression | List refreshes after closing | Fails on the bug, passes on the fix | Pass | `npm test`; see `docs/bug-investigation.md` | |

## Stage 7: priority change

Full details in `docs/priority-change.md`.

| # | Steps | Expected | Actual (Claude's cloud copy, 2026-12-12) | Pass/Fail | Seen on my Mac |
|---|-------|----------|-------------------------------------------|-----------|----------------|
| 7.1 | `python -m app.upgrade` on a pre-Stage-7 database with 6 requests | Column added, copy saved, every original field unchanged, all Normal | "Added the priority column", copy at `data/tracker.before-priority.db`, "Original fields unchanged for every request: YES", `{'Normal': 6}` | Pass | |
| 7.2 | Run `python -m app.upgrade` again | Harmless | "The priority column is already there. Nothing was changed." | Pass | |
| 7.3 | Create M300 as Urgent | 201, Urgent in list | Request 7, Urgent | Pass | |
| 7.4 | Show = Open, Priority = Urgent | Only Open + Urgent | Only 7 | Pass | |
| 7.5 | Change 7 to Normal and back while Open | 200, list updates | As expected | Pass | |
| 7.6 | Close 7, then try to change priority (UI and API) | UI control disabled; API 409, still Urgent | Disabled; 409 | Pass | |
| 7.7 | Restart backend, reload | Priority kept | Still Urgent | Pass | |
| 7.8 | POST with `"priority": "High"` | 422, nothing saved | 422 (`test_create_rejects_other_priorities_without_saving`) | Pass | |
