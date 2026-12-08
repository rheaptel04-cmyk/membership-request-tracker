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
| 4 | React screens: form and list with status filter | 3 | To do |
| 5 | React screens: detail view | 3 | To do |
| 6 | Assign/close: owner and close endpoints, detail view controls, decisions.md note | 4 | To do |
| 7 | SQL practice: queries A to E, rollback, INSERT and DELETE exercises | 5 | To do |
| 8 | Verification: full pytest suite, browser checks, one bug investigation | 6 | To do |
| 9 | Later change: Normal/Urgent priority with a safe schema upgrade | 7 | To do |
