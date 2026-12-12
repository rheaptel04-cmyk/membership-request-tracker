# Requirements

> **DRAFT in plain words. Change anything that does not sound like you, then delete this note.**

## The staff problem (3 sentences)

Right now the membership team keeps track of member requests in emails and spreadsheets.
That makes it hard to see which requests are still open and who is working on each one.
This app gives them one place to log a request, give it to a staff member, and close it
with a note saying how it was solved.

## Acceptance criteria

1. **Creating a request works.** If I fill in member M100, pick "Contact update" and type a
   short summary, the request is saved with a new ID. It starts as Open, with no one assigned
   and no resolution note.
2. **A bad request is refused (invalid submission).** If the summary is empty or only spaces,
   the request is not saved. I see an error message and what I typed is still in the form.
3. **Assigning works.** I can give an Open request to Alex, Jamie or Morgan, or set it back to
   Unassigned. A staff member that does not exist is refused.
4. **A bad closure is refused (invalid closure).** If I try to close a request without a
   resolution note (or with only spaces), it stays Open and nothing changes. A request that is
   already Closed cannot be closed again.
5. **The list is right and nothing gets lost.** The Open, Closed and All filters show only the
   matching requests, newest first. After I refresh the page or restart the app, my requests
   are still there.

## Stage 7 change request: Normal / Urgent priority

Written before any code was changed (2026-12-12).

**The request from staff:** mark requests as Normal or Urgent and filter the list by priority.
Existing records start as Normal. Only Open requests may have their priority changed.

**Acceptance criteria**

6. **Old records are kept and become Normal.** After the upgrade, every request that already
   existed has priority Normal, and its ID, member, category, summary, status, owner, resolution
   note and created time are exactly what they were before. Running the upgrade a second time
   changes nothing.
7. **New requests default to Normal.** If I do not choose, a new request is Normal. I can pick
   Urgent in the form. The API refuses any other value (for example "High", "urgent" or null)
   with 422 and saves nothing.
8. **Priority is visible.** The list and the detail view both show the priority.
9. **Only Open requests can change priority.** On an Open request I can switch between Normal
   and Urgent (`PATCH /api/requests/{id}/priority`). A Closed request answers 409 and keeps
   its priority. An unknown request answers 404; a bad value answers 422.
10. **The two filters work together.** The priority filter offers All, Normal and Urgent.
    Status Open + priority Urgent shows only requests that are both Open and Urgent.
11. **Nothing earlier breaks.** Creating, assigning, closing, the status filter, error messages
    and data surviving a restart all still work (all earlier tests still pass).

**Layers this touches:** database (new column + upgrade), API (create, list filter, new PATCH
endpoint, responses), rules (allowed values), React (form, list, filter, detail), tests, docs.

## Screen sketch (text)

```
+------------------------------------------------------------------+
| Membership Request Tracker                                       |
+------------------------------------------------------------------+
| NEW REQUEST                                                      |
|  Member reference [ M100          ]                              |
|  Category         [ Contact update        v]                     |
|  Summary          [ Change email address                    ]    |
|                   [ Submit ]   (disabled while saving)           |
|  ! error message appears here, inputs are kept                   |
+------------------------------------------------------------------+
| REQUESTS            Status: (All v) [All | Open | Closed]        |
|  ID | Member | Category            | Status | Owner      | Created|
|   7 | M100   | Contact update      | Open   | Unassigned | Dec 8  |
|   6 | M104   | Document request    | Open   | Unassigned | Nov 6  |
|   5 | M103   | Contact update      | Closed | Alex Patel | Nov 5  |
|  (click a row to open the detail view)                           |
|  "No requests match this filter." when empty                     |
+------------------------------------------------------------------+
| DETAIL: Request 7                                                |
|  Member M100 · Contact update · Open · created 2026-12-08 05:29  |
|  Summary: Change email address                                   |
|  Owner [ Unassigned v ]  [ Save owner ]       (Open only)        |
|  Resolution note [                          ]                    |
|  [ Close request ]                            (Open only)        |
|  Closed requests: note shown, controls disabled (read-only)      |
+------------------------------------------------------------------+
```

## Backlog

| # | Task | Stage | Status |
|---|------|-------|--------|
| 1 | Setup: folders, Git, Python venv, React + Vite, health endpoint and page, README | 1 | Done |
| 2 | Database: tables, constraints, seed and reset commands | 2 | Done |
| 3 | Create/list API: owners, create, list with status filter, detail | 2 | Done |
| 4 | React screens: form and list with status filter | 3 | Done |
| 5 | React screens: detail view | 3 | Done |
| 6 | Assign/close: owner and close endpoints, detail view controls, decisions.md note | 4 | Done |
| 7 | SQL practice: queries A to E, rollback, INSERT and DELETE exercises | 5 | Done |
| 8 | Verification: full pytest suite, browser checks, one bug investigation | 6 | Done |
| 9 | Later change: Normal/Urgent priority with a safe schema upgrade | 7 | Done |
