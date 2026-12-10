# Membership Request Tracker

A local practice application for a **fictional** membership services team. Staff create requests,
see them in one list, assign them to a staff member, and close them with a resolution note. All records and staff names
are fictional.

- **Frontend:** React + Vite (JavaScript), in `frontend/`
- **Backend:** Python + FastAPI, in `backend/`
- **Database:** SQLite through Python's built-in `sqlite3`, stored in `data/tracker.db`
- **Tests:** pytest, in `backend/tests/`

Current progress: Stages 1 to 5 are done (setup, database and API, screens, assign and close,
SQL practice). See `docs/progress.md`.

---

## 1. Prerequisites (macOS)

| Tool | Version needed | Check with | Version used to build this |
|------|----------------|------------|----------------------------|
| Python | 3.11 or newer (FastAPI needs 3.11+) | `python3 --version` | 3.13 |
| Node.js + npm | Node 20.19+ or 22.12+ (Vite 8 needs this) | `node --version` | Node 22.23, npm 10.9 |
| Git | any recent version | `git --version` | |
| sqlite3 command line (optional) | comes with macOS | `sqlite3 --version` | |

If `python3 --version` shows 3.9 (the old Apple version), install a newer Python from
<https://www.python.org/downloads/macos/> or with Homebrew (`brew install python@3.13`).
If Node is missing or too old, install the LTS version from <https://nodejs.org/> or with
`brew install node`.

Installed packages and their exact versions:

- Backend (`backend/requirements.txt`): fastapi 0.165.2, uvicorn 0.56.0, pytest 9.2.0, httpx2 2.18.1
- Frontend (`frontend/package.json`, locked in `frontend/package-lock.json`): react 19.3.1,
  react-dom 19.3.1, vite 8.4.1, @vitejs/plugin-react 6.3.1

Python's `sqlite3` module is part of Python itself, so there is nothing extra to install. Check it with:

```bash
python3 -c "import sqlite3; print(sqlite3.sqlite_version)"
```

## 2. One-time setup

Run these in Terminal from the project folder (the folder that contains this README).
New to Terminal? Follow `docs/mac-walkthrough.md` instead, which explains every step.

**Backend**

```bash
cd backend
python3 -m venv .venv               # create a private Python environment for this project
source .venv/bin/activate           # turn it on (your prompt shows "(.venv)")
pip install -r requirements.txt     # install FastAPI, uvicorn, pytest, httpx2
python -m app.seed                  # create data/tracker.db and add the practice records
cd ..
```

**Frontend**

```bash
cd frontend
npm install                         # install React and Vite into frontend/node_modules
cd ..
```

`backend/.venv/` and `frontend/node_modules/` are ignored by Git and are never committed.

## 3. Start the application (two Terminal windows)

**Terminal 1: backend**

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

The first lines it prints include `Using database: /…/data/tracker.db`, the absolute path of the
database file it is using.

**Terminal 2: frontend**

```bash
cd frontend
npm run dev
```

Stop either one with `Ctrl+C`.

| What | Address |
|------|---------|
| The app in your browser | <http://localhost:5173> |
| API (backend) | <http://127.0.0.1:8000/api/...> |
| Interactive API docs (try endpoints without the UI) | <http://127.0.0.1:8000/docs> |
| Health check | <http://127.0.0.1:8000/api/health> |

### Why two processes, and how the browser reaches the API

During development two programs run: **Vite** (port 5173) serves the React code to the
browser, and **uvicorn** (port 8000) runs the Python API. The browser runs React; only the
Python backend opens the database file.

This project uses a **Vite development proxy** (configured in `frontend/vite.config.js`).
React calls relative paths such as `/api/health`. The browser sends them to Vite on port 5173,
and Vite forwards anything starting with `/api` to `http://127.0.0.1:8000`. Because the browser
only ever talks to one address, it does not block the calls as "cross-origin", so the backend
needs no CORS settings and the frontend code contains no hardcoded backend address. Nothing in
this setup needs internet access once the dependencies are installed.

## 4. The database

- **Location:** `data/tracker.db` inside the project folder, for example
  `/Users/<you>/membership-request-tracker/data/tracker.db`. The path is calculated in
  `backend/app/config.py` from the code's own location, so the server, seed and reset commands
  always use the same file whatever folder you run them from.
- It is created automatically on first start or first seed, and it is ignored by Git.
- Starting the backend only creates missing tables. It never deletes or replaces data.

Run these from `backend/` with the virtual environment active:

| Command | What it does | Safe? |
|---------|--------------|-------|
| `python -m app.seed` | Adds the 3 fictional staff and 6 practice requests (assignment page 8) if they are missing. Running it again adds nothing and does not overwrite your changes. | Yes |
| `python -m app.show` | Prints the absolute database path and how many owners and requests it holds. | Yes |
| `python -m app.show 7` | Prints the absolute database path and the stored row for request 7. | Yes |
| `python -m app.reset` | Only explains what reset would do. | Yes |
| `python -m app.reset --yes` | **Deletes every request and owner**, then restores the exact practice dataset. | Destroys your own records |
| `python -m app.practice reset` | Creates a separate **disposable** copy, `data/practice.db`, with exactly the practice dataset. | Yes (never touches `tracker.db`) |
| `python -m app.practice run` | Resets that copy, then runs SQL queries A to E, the rollback and the INSERT/DELETE exercises and prints the results. See `docs/sql-practice.md`. | Yes |

To look at the file directly with the SQLite command line (optional):

```bash
sqlite3 data/tracker.db "SELECT * FROM requests;"     # from the project folder
```

## 5. Tests

```bash
cd backend
source .venv/bin/activate
python -m pytest -v
```

Each test uses its own temporary database file (set through the `TRACKER_DB_PATH` environment
variable in `backend/tests/conftest.py`), so running the tests never changes `data/tracker.db`.

To check the frontend compiles:

```bash
cd frontend
npm run build
```

## 6. Where things are

| Part | File |
|------|------|
| Frontend entry point | `frontend/src/main.jsx` (loads `App.jsx`) |
| Frontend API calls and error messages | `frontend/src/api.js` |
| Page layout and shared state (filter, selected request) | `frontend/src/App.jsx` |
| New request form | `frontend/src/components/RequestForm.jsx` |
| Request list and status filter | `frontend/src/components/RequestList.jsx` |
| Detail view, assign and close | `frontend/src/components/RequestDetail.jsx` |
| Proxy to the backend | `frontend/vite.config.js` |
| API entry point and endpoints | `backend/app/main.py` |
| Business rules for incoming data | `backend/app/rules.py` |
| Open-only rule for assign/close (409) | `require_open()` in `backend/app/main.py` |
| All SQL and the database connection | `backend/app/db.py` |
| Database path | `backend/app/config.py` |
| Seed, reset and inspect commands | `backend/app/seed.py`, `reset.py`, `show.py` |
| SQL practice on a disposable copy | `backend/app/practice.py` |
| Tests | `backend/tests/` |
| Notes (requirements, decisions, progress, test results, SQL practice) | `docs/` |
| Step-by-step Mac guide for beginners | `docs/mac-walkthrough.md` |

## 7. API

| Method and path | Result |
|-----------------|--------|
| `GET /api/health` | `{"status": "ok", ...}` when the backend is running |
| `GET /api/owners` | The three fictional staff members |
| `GET /api/requests` | All requests, newest first (`created_at` desc, then `request_id` desc). `?status=Open` or `?status=Closed` filters. `[]` when nothing matches. Any other status is 422. |
| `GET /api/requests/{id}` | One request, or 404 |
| `POST /api/requests` | Body `{"member_ref", "category", "summary"}`. Returns 201 and the saved request. Invalid or extra fields return 422 and nothing is saved. |

| `PATCH /api/requests/{id}/owner` | Body `{"owner_id": 2}` or `{"owner_id": null}` (Unassigned). Open requests only. Returns 200 and the updated request. |
| `POST /api/requests/{id}/close` | Body `{"resolution_note": "..."}` (1-500 characters after trimming). Open requests only; the owner is kept, even if none. Returns 200 and the updated request. |

Errors: **422** invalid fields or an unknown owner, **404** unknown request, **409** the request is
already Closed. Failed actions never change the stored record.

Every request in a response includes `owner_name` (null when unassigned).

## 8. Limitations

- Local practice app only: no login, no real member data, no hosting.
- Closed requests are read-only: there is no reopen, edit or delete.
- The disabled Submit button stops ordinary double clicks, but it does not guarantee that a
  retried request can never create a duplicate.
- The priority change (Stage 7) is not built yet.
