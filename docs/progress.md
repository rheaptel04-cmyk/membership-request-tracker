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
