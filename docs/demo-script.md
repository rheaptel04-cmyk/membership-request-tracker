# 5-minute demo script

> Talking points, not a speech to read. Say them in my own words. Practise once with a timer.

## Before the demo (10 minutes earlier)

1. Terminal 1: `cd backend`, `source .venv/bin/activate`, `python -m app.reset --yes`
   (clean practice data, 6 requests), then `uvicorn app.main:app --reload --port 8000`.
2. Terminal 2: `cd frontend`, `npm run dev`. Open <http://localhost:5173>.
3. Open the developer tools (`Cmd + Option + I`) → **Network** tab, so it is ready.
4. Have these open in the editor, in this order: `RequestForm.jsx`, `api.js`, `main.py`,
   `rules.py`, `db.py`. Also `docs/bug-investigation.md`.
5. Have a third Terminal in `backend/` with the venv active, for `python -m app.show`.

---

## Minute 1: the problem and the boundaries

- "A membership services team tracks requests in email and spreadsheets, so nobody can easily see
  what is open, who owns it, or how it was solved."
- "This app gives them one place: create a request, assign it, close it with a resolution note."
- "Boundaries: it is a local practice app. Fictional members and staff, no login, no real data,
  no hosting, no notifications."
- "Stack: React and Vite in the browser, a FastAPI backend in Python, one SQLite file. Only the
  backend opens the database."

## Minutes 2-3: the workflow, plus one rejected action

1. **Create:** Member `M300`, Category *Document request*, Priority **Urgent**, Summary
   "Replacement membership card". Submit. Point at "Request 7 saved." and the new row at the top
   (newest first). In the Network tab, click the POST: status **201**, payload has only the four
   fields.
2. **Assign:** detail view → Owner *Jamie Lee* → Save owner. The list row updates.
3. **Filter:** Show = *Open*, Priority = *Urgent* → only request 7. "The two filters combine."
   Put both back to *All*.
4. **Rejected action (pick one):**
   - Close with a note of only spaces → "A resolution note is required to close a request." It
     stays Open. *Or*
   - Better, to show the server checks too: in <http://127.0.0.1:8000/docs> send
     `POST /api/requests` with `"summary": "   "` → **422**, nothing saved.
5. **Close:** note "New card posted to member" → Close request. Status Closed, controls disabled,
   and the list row changes to Closed straight away (that is the Stage 6 fix).
6. Optional if time: in the docs page, `PATCH /api/requests/7/priority` → **409** (Closed is
   read-only).

## Minute 4: trace one request through the layers

Follow the create from step 1:

| Layer | Where | What to say |
|-------|-------|-------------|
| React component | `RequestForm.jsx`, `handleSubmit` (line 21) | "Quick checks for blank fields, then disables Submit and calls `createRequest(fields)`. If it fails, the typed values stay." |
| API call | `api.js`, `createRequest` (line 73) | "Sends JSON to `POST /api/requests`, and turns any error into a readable sentence." |
| API handler | `main.py`, `create_request` (line 89) | "FastAPI receives it. By the time this runs, the body has passed the rules." |
| Rule | `rules.py`, `RequestCreate` (line 26) | "Trims spaces, 1-20 characters for member, 1-200 for summary, only the three categories, priority Normal or Urgent. `extra=forbid` means the client cannot send status or an ID. Fails → 422." |
| SQL | `db.py`, `insert_request` (line 191) | "An `INSERT` with `?` parameters, never pasted text. Status is always Open. `commit()` runs before the API answers 201." |
| Database row | Terminal 3: `python -m app.show 7` | "Here is the stored row in `data/tracker.db`, with the same values. After a restart it is still there." |

## Minute 5: the bug and the change

**The bug (30 seconds):** "On a branch, I investigated a bug where the list still said Open after
closing. The Network tab showed the close returned 200 and *no* list request followed, and
`app.show` showed the row was Closed. So the data was right and the screen was stale: a frontend
problem. The close handler skipped the list refresh. I restored it and added a frontend test that
fails without the refresh, because backend tests could not catch a screen bug."

**The change (30 seconds):** "Staff asked for Normal/Urgent priority. It touched every layer: a
new database column, a rule allowing only two values, a filter and a new PATCH endpoint, and
controls in three components. I did *not* reset the database: an `ALTER TABLE` adds the column
with default Normal after saving a copy, and it checks first, so running it twice does nothing.
I compared every row before and after, and all 73 old tests still pass alongside 25 new ones."

---

## Be ready to answer (short answers)

**What did you ask the agent to do?** Build each stage from the assignment, one at a time, and
run the tests. I decided the behaviour (for example, closing without an owner is allowed), checked
results on my Mac, and wrote down what I saw.

**What output did you question or correct?** *(Pick a real one of my own before the demo.)*
Examples from this project: I asked for the SQL practice notes in plain text so I could add my
predictions; the test results file separates what Claude ran from what I saw on my Mac.

**What does this function do?** Good ones to know: `require_open()` (409 unless Open),
`insert_request()` (saves a new Open request and commits), `upgrade_schema()` (adds priority once),
`readableError()` in `api.js` (turns 422/404/409/5xx into a sentence).

**What will this query return?** `SELECT status, COUNT(*) FROM requests GROUP BY status` →
one row per status with its count. LEFT JOIN keeps unassigned requests with a NULL owner name;
INNER JOIN drops them. See `docs/sql-practice.md`.

**Why is validation repeated on the server?** The page's checks only help people using the page.
Anyone can send a request straight to the API (`/docs`, `curl`), so the backend must enforce every
rule. The database CHECK constraints are a last safety net.

**How do you know data was saved?** The API only answers after `commit()`. I can see the row with
`python -m app.show <id>` or `sqlite3 data/tracker.db`, and it is still there after restarting
the backend and reloading the page.

**What would need to change before real staff used it?**
- Login and permissions (who can assign or close).
- Protecting real member data: encryption, access logs, retention rules.
- Backups and a restore test; monitoring and error alerts.
- Hosting: the React files on a web server or CDN, the FastAPI backend on an app server, and the
  database on a managed database server, all over HTTPS inside the organisation's network.
- A server database (for example PostgreSQL or SQL Server) instead of one SQLite file, because
  many staff would write at the same time.
- Proper migrations (a numbered list of schema changes) instead of one upgrade function.

**Would it work with other tools?** The ideas transfer to Angular / C# .NET / SQL Server: a
component calls an API, the API checks rules, SQL with parameters saves the row. The syntax and
tools differ (for example, `TOP` instead of `LIMIT` in SQL Server).

**When would SharePoint and Power Automate fit?** For a small team with a simple workflow that
already uses Microsoft 365: a SharePoint list as the table, list views as filters, and a Power
Automate flow for notifications. No code to maintain, but less control over custom rules like
"only Open can change" and harder to test.
