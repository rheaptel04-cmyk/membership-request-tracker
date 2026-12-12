# Stage 7 change summary: Normal / Urgent priority

> **DRAFT in plain words.** Claude built and checked this on 2026-12-12 on the branch
> `stage7-priority`, merged into `main` after all checks passed. Rewrite it in my own words.

## What changed

Staff can mark a request Normal or Urgent and filter the list by priority. Existing requests
became Normal. Only Open requests can change priority.

| Layer | File | Change |
|-------|------|--------|
| Database | `backend/app/db.py` | New column `priority TEXT NOT NULL DEFAULT 'Normal' CHECK (priority IN ('Normal','Urgent'))`, added by `upgrade_schema()` only if it is missing. `list_requests()` can filter by priority; new `update_priority()` only changes Open rows. |
| Upgrade command | `backend/app/upgrade.py` | `python -m app.upgrade` runs the upgrade and compares every row before and after. |
| Rules | `backend/app/rules.py` | `Priority = Literal["Normal", "Urgent"]`; optional on create (default Normal); `PriorityUpdate` body. |
| API | `backend/app/main.py` | `?priority=` filter on `GET /api/requests`; new `PATCH /api/requests/{id}/priority` (422 / 404 / 409). |
| React | `RequestForm.jsx`, `RequestList.jsx`, `RequestDetail.jsx`, `App.jsx`, `api.js` | Priority dropdown in the form, Priority column and filter in the list, priority shown and changeable in the detail view (disabled when Closed). |
| Tests | `backend/tests/test_priority.py`, `frontend/src/App.test.jsx` | 25 new backend tests and one frontend test for the combined filters. Two older tests updated because responses now include `priority` and `SELECT *` has 9 columns. |

## Why it touched several layers

A request is stored in the database, checked and served by the API, and shown by React. A new
field has to exist in all three places: a column to store it, rules and endpoints to accept and
return it, and controls to show and change it. The rule "only Open requests can change" lives in
the backend (`require_open()` and the `WHERE status = 'Open'` in the SQL), because someone could
call the API without the page. The page only disables the control to help.

## Why an upgrade is different from a reset

- **Reset** (`python -m app.reset --yes`) deletes every row and puts back the practice data. Staff
  would lose all their real requests.
- **Upgrade** (`ALTER TABLE ... ADD COLUMN`) changes the table's shape and leaves every row where it
  is. SQLite fills the new column with the default, Normal, so IDs, owners, statuses and notes do
  not change.
- **Repeat-safe:** the upgrade first checks `PRAGMA table_info(requests)`. If `priority` is already
  there it does nothing, so running it twice (or the backend starting many times) is harmless.
- **Copy first:** before changing anything it saves `data/tracker.before-priority.db`.

## How it was checked

**Upgrade on a real pre-Stage-7 database** (the cloud copy of `data/tracker.db` after the Stage 6
work, with 6 requests in the old 8-column shape, request 1 already closed):

```
=== run 1
Requests before: 6
Added the priority column (existing requests get Normal).
Copy of the database before the upgrade: .../data/tracker.before-priority.db
Requests after:  6
Original fields unchanged for every request: YES
Priorities now: {'Normal': 6}
=== run 2
Requests before: 6
The priority column is already there. Nothing was changed.
Requests after:  6
Original fields unchanged for every request: YES
Priorities now: {'Normal': 6}
```

**Automated tests:** `python -m pytest -v` → 98 passed (73 earlier tests still pass as regression
checks, plus 25 new). `npm test` → 2 passed. `npm run build` → no errors.

**Browser workflow (page 11), automated browser, 2026-12-12:**

| Step | Result |
|------|--------|
| Create M300, Document request, **Urgent** | 201, payload included `"priority":"Urgent"`; list row 7 shows Urgent |
| Show = Open, Priority = Urgent | Only request 7; request sent was `GET /api/requests?status=Open&priority=Urgent` |
| Show = Open, Priority = Normal | 6, 4, 2, 1 |
| Show = Closed, Priority = Urgent | "No requests match this filter." |
| Change 7 to Normal, then back to Urgent | `PATCH .../7/priority` 200 each time; list updated |
| Close 7 | Status Closed, priority still Urgent, priority dropdown disabled |
| `PATCH /api/requests/7/priority` sent without the UI | **409** "Request 7 is closed and cannot be changed." |
| Restart backend, reload | Request 7 still Closed + Urgent |

## Limitations

- Only two values; no "High" or due dates.
- Priority cannot change after closing (as required). There is no history of who changed it.
- The upgrade code handles this one column. A real system would use a migration tool (for
  example Alembic) that keeps a numbered list of changes.
- The SQL practice answers on page 9 still hold, except `SELECT *` now returns 9 columns.
