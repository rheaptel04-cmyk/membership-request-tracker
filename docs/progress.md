# Progress

> **DRAFT — personalise.** Claude keeps this log as it builds. Add your own notes on what you
> checked yourself and what you did not understand at first.

Each entry: the task, what passed, what failed, and the next step.

## 2026-12-08 — Stage 1: setup

- **Task:** project folders, `.gitignore`, Python virtual environment with FastAPI, React + Vite
  frontend, `GET /api/health`, a React page that calls it, README.
- **Passed (in Claude's environment):** health test passes; `npm run build` succeeds; the page
  shows the live server time from the backend; with the backend stopped the page shows
  "The server is unavailable (HTTP 502). Check that the backend is running." and recovers after
  restart and "Check again".
- **Failed / not checked yet:** not yet run on my Mac. Network tab check still to do by me.
- **Decision:** Vite dev proxy for `/api` instead of CORS (see README section 3).
- **Next step:** database and API.

## 2026-12-08 — Stage 2: database and API

- **Task:** `owners` and `requests` tables with CHECK constraints and a foreign key, foreign keys
  turned on for every connection, idempotent seed, explicit reset, owners/list/detail/create
  endpoints.
- **Passed (in Claude's environment):** 38 pytest tests (`python -m pytest`), covering seed
  idempotency, reset, foreign keys, CHECK constraints, ordering and tie-breaks, status filter,
  404, 201 create, and 422 for blank, spaces-only, too long, wrong category, missing fields and
  attempts to send `status`, `request_id`, `owner_id` or `created_at`. A created record was
  still returned after restarting the backend.
- **Failed / not checked yet:** my own manual checks in `/docs` (see `docs/test-results.md`).
- **Next step:** Stage 3, the request form and list screens.

## 2026-12-10 — Stage 3: screens

- **Task:** request form, list with All/Open/Closed filter, detail view. Components are in
  `frontend/src/components/` (`RequestForm.jsx`, `RequestList.jsx`, `RequestDetail.jsx`);
  `App.jsx` holds the shared state; every API call is in `frontend/src/api.js`.
- **Passed (in Claude's environment, automated browser):** create, blank-summary error with inputs
  kept, Submit disabled while saving, list refresh keeping the filter, "Unassigned" for no owner,
  data still there after a page reload, readable error when the backend is stopped, retry works
  after restart (`docs/test-results.md` 3.1 to 3.7).
- **Changed:** the Stage 1 health box was replaced by the tracker page (`/api/health` still works).
- **Failed / not checked yet:** my own checks on my Mac, including the Network tab.
- **Next step:** Stage 4.

## 2026-12-10 — Stage 4: assign and close

- **Task:** `PATCH /api/requests/{id}/owner` and `POST /api/requests/{id}/close`, then the owner
  dropdown (with Unassigned = null) and the close form in the detail view.
- **Passed:** 28 new pytest tests (73 in total): assign, reassign, unassign, unknown owner 422,
  bad bodies 422, closed request 409 for owner and close, second closure 409 keeping the first
  note, blank/too long note 422, closing with no owner allowed, and that failed actions leave the
  stored row unchanged. Browser workflow create → assign → unassign → close → reload passed.
- **Decision:** closing without an owner is allowed; see `docs/decisions.md`.
- **Failed / not checked yet:** my own checks on my Mac.
- **Next step:** Stage 5.

## 2026-12-10 — Stage 5: SQL practice

- **Task:** disposable practice database (`data/practice.db`), queries A to E, rollback, INSERT
  and targeted DELETE. Command: `python -m app.practice run`. Notes in `docs/sql-practice.md`.
- **Passed:** every result matches the expected table on page 9; 7 pytest tests check them.
- **Failed / not checked yet:** my own predictions (fill in "My prediction" before running) and
  running the SQL myself in `sqlite3` on my Mac.
- **Next step:** Day 3, Stage 6 (test and debug) and Stage 7 (priority change).

## 2026-12-12 — Stage 6: test and debug

- **Task:** fill in the page 10 check table and investigate one bug on a Git branch.
- **Passed:** every page 10 check (see `docs/test-results.md`, "Stage 6"). No real failure was
  left, so a small UI bug was introduced on branch `stage6-bug-list-refresh`: the list did not
  refresh after closing. Investigated with the network log and the stored row, fixed, and a
  frontend test (`npm test`) added that fails on the bug and passes on the fix. Write-up:
  `docs/bug-investigation.md`.
- **New tool:** Vitest with jsdom for the frontend test, because backend tests cannot see the screen.
- **Failed / not checked yet:** browser checks on my Mac; reproducing the bug myself.
- **Next step:** Stage 7.

## 2026-12-12 — Stage 7: priority change

- **Task:** Normal/Urgent priority with a repeat-safe schema upgrade, on branch `stage7-priority`.
  Acceptance criteria were written first (`docs/requirements.md`, 6 to 11).
- **Passed:** upgrade on an existing database kept every row and made them Normal; second run
  changed nothing. 98 backend tests (73 old ones as regression checks) and 2 frontend tests pass.
  Browser workflow: create Urgent, combined filters, change while Open, close, 409 after closing,
  kept after restart. Summary: `docs/priority-change.md`.
- **Failed / not checked yet:** upgrading my own Mac database and the browser workflow on my Mac.
- **Next step:** demo practice with `docs/demo-script.md`.
