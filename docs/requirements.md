# Requirements

> **DRAFT — rewrite in your own words.** Claude wrote this starting point from the assignment.
> Replace the wording with your own before submitting, and delete this note.

## The staff problem (3 sentences)

The membership services team tracks member requests across email threads and spreadsheets, so
nobody has one reliable place to see what is still open. Because of that it is hard to tell who
is responsible for a request and easy for a request to be forgotten or handled twice. Staff need
one shared tracker that shows every request's status and owner, and records how each one was
resolved.

## Acceptance criteria

1. **Valid submission.** Given member reference `M100`, category `Contact update` and summary
   `Change email address`, when I submit the form, the request is saved with a new ID, status
   Open, no owner and no resolution note, and it appears at the top of the list.
2. **Invalid submission.** Given a summary that is only spaces (or a member reference longer
   than 20 characters, or a category not in the list), when I submit, the API answers 422, I see
   a readable error message, my typed values stay in the form, and no record is saved.
3. **Assignment.** Given an Open request, when I choose a staff member (or Unassigned) and save,
   the list and detail view show that owner name (or "Unassigned"). Choosing an owner that does
   not exist is rejected.
4. **Invalid closure.** Given an Open request, when I try to close it with an empty or
   spaces-only resolution note, it is rejected, the request stays Open and its owner does not
   change. Trying to close a request that is already Closed is rejected with 409.
5. **List and persistence.** When I filter by Open, Closed or All, I see only matching requests,
   newest first. After I refresh the browser or restart the backend, all saved requests and
   their notes are still there.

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
