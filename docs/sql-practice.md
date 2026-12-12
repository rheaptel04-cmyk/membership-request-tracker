SQL PRACTICE (Stage 5)
======================

How to use this file: I wrote "My prediction" before running each query.
"Actual" is what the query really returned on the untouched practice data
(run by Claude on 2026-12-10). "How it compared" is for me to fill in.


NOTE AFTER STAGE 7 (2026-12-12)
-------------------------------

The priority change added a ninth column, priority, at the end of the requests
table (every practice row is Normal). So query A (SELECT *) now shows 9 columns
instead of 8. Every other answer below is unchanged, because those queries name
their columns.


HOW TO RUN THE PRACTICE SAFELY
------------------------------

Everything here uses a throwaway copy of the database, data/practice.db.
It never touches the app's real database, data/tracker.db.

In Terminal:

    cd ~/Downloads/membership-request-tracker-main/backend
    source .venv/bin/activate
    python -m app.practice run

That resets the copy and prints the result of every query below.

To type the queries myself instead:

    python -m app.practice reset
    cd ..
    sqlite3 -header -column data/practice.db

Paste a query and press Enter. Type .quit to leave.


THE PRACTICE DATA
-----------------

Staff (owners): 1 = Alex Patel, 2 = Jamie Lee, 3 = Morgan Diaz

Requests:
  ID 1 - member M100 - Contact update      - Open   - owner 1 (Alex)
  ID 2 - member M101 - Membership question - Open   - no owner
  ID 3 - member M102 - Document request    - Closed - owner 2 (Jamie)
  ID 4 - member M100 - Membership question - Open   - owner 2 (Jamie)
  ID 5 - member M103 - Contact update      - Closed - owner 1 (Alex)
  ID 6 - member M104 - Document request    - Open   - no owner

Created dates: ID 1 = Nov 1, ID 2 = Nov 2, ... ID 6 = Nov 6 (2026).


QUERY A - Show everything
-------------------------

    SELECT * FROM requests;

What it asks: show every column of every request.

My prediction:   6
Actual:          6 rows and 8 columns.
How it compared:

Notes:
- * means "every column".
- The status filter in the app does not change this query. It is a separate
  SQL statement with no WHERE, so it returns every row.
- Without ORDER BY, the order of the rows is not guaranteed.


QUERY B - Open requests only
----------------------------

    SELECT request_id, member_ref
    FROM requests
    WHERE status = 'Open'
    ORDER BY request_id;

What it asks: the ID and member of each Open request, smallest ID first.

My prediction:   m100, 101, 104
Actual:          ID 1 M100, ID 2 M101, ID 4 M100, ID 6 M104  (4 rows)
How it compared:

Same query with 'Closed' instead of 'Open':
Actual:          ID 3 M102, ID 5 M103  (2 rows)

Notes:
- SELECT request_id, member_ref chooses the COLUMNS.
- WHERE status = 'Open' chooses the ROWS.
- ORDER BY request_id sorts them.


QUERY C - Count by status
-------------------------

    SELECT status, COUNT(*) AS total
    FROM requests
    GROUP BY status
    ORDER BY status;

What it asks: how many requests there are of each status.

My prediction:   4, 3
Actual:          2 rows: Closed 2, Open 4
How it compared:

Notes:
- GROUP BY makes one result row per status. There are only two statuses,
  so there are 2 result rows.
- "total" counts the requests in each group (2 + 4 = 6 requests).


QUERY D - Each request with its owner's name
--------------------------------------------

    SELECT r.request_id, o.display_name
    FROM requests AS r
    LEFT JOIN owners AS o ON o.owner_id = r.owner_id
    ORDER BY r.request_id;

What it asks: each request with its owner's name, keeping requests that
have no owner.

My prediction:   wont show 2 and 6
Actual:          1 Alex Patel, 2 NULL, 3 Jamie Lee, 4 Jamie Lee,
                 5 Alex Patel, 6 NULL  (all 6 rows; 2 and 6 show NULL)
How it compared:

Same query with INNER JOIN instead of LEFT JOIN:
Actual:          1 Alex Patel, 3 Jamie Lee, 4 Jamie Lee, 5 Alex Patel
                 (2 and 6 disappear)

Notes:
- r is a short name (alias) for the requests table, o for owners.
- LEFT JOIN keeps every request, even with no matching owner (name is NULL).
- INNER JOIN keeps only requests that have a matching owner.
- The app uses LEFT JOIN (REQUEST_SELECT in backend/app/db.py), so that
  unassigned requests do not vanish from the list.


QUERY E - The two newest requests
---------------------------------

    SELECT request_id, created_at
    FROM requests
    ORDER BY created_at DESC, request_id DESC
    LIMIT 2;

What it asks: the two most recently created requests.

My prediction:   103 104
Actual:          ID 6 (2026-11-06), then ID 5 (2026-11-05)
How it compared:

Notes:
- DESC means newest first. request_id DESC breaks ties if two have the
  same time.
- LIMIT 2 keeps only the first two. SQL Server writes this as SELECT TOP 2.
- This is the same order the app's list uses.


ROLLBACK - A change I do not keep
---------------------------------

Run all of these in one sqlite3 session:

    BEGIN;
    UPDATE requests SET owner_id = 1 WHERE request_id = 2;
    SELECT request_id, owner_id FROM requests WHERE request_id = 2;
    ROLLBACK;
    SELECT request_id, owner_id FROM requests WHERE request_id = 2;

What it asks: give request 2 to Alex, look at it, then undo the change.

My prediction:   idk
Actual:          inside the transaction: owner_id 1
                 after ROLLBACK: owner_id NULL again
How it compared:

Notes:
- BEGIN starts a transaction. ROLLBACK throws away every change since BEGIN.
- If WHERE were missing, UPDATE requests SET owner_id = 1; would change
  EVERY row. Claude's run (also undone with ROLLBACK) changed all 6 rows.


INSERT EXERCISE
---------------

    INSERT INTO requests
        (member_ref, category, summary, status, owner_id, resolution_note, created_at)
    VALUES ('M105', 'Contact update', 'Practice request 7', 'Open', 3, NULL, '2026-11-07T09:00:00Z');
    SELECT COUNT(*) FROM requests;
    SELECT * FROM requests WHERE request_id = 7;

My prediction:
Actual:          new request_id is 7 (SQLite picks the next number);
                 the table now has 7 rows.
How it compared:


TARGETED DELETE EXERCISE
------------------------

    DELETE FROM requests WHERE request_id = 7;
    SELECT COUNT(*) FROM requests;
    SELECT * FROM requests WHERE request_id = 7;

My prediction:
Actual:          1 row deleted; the table has 6 rows again; row 7 is gone.
How it compared:


WHY DIRECT SQL SKIPS THE APP'S RULES
------------------------------------

The rules "only Open requests can be assigned" and "a request closes only
once" live in the API (backend/app/main.py). SQL typed straight into the
database never goes through the API, so nothing stops it.

Example (Claude's run, undone with ROLLBACK):
    UPDATE requests SET owner_id = 3 WHERE request_id = 3;
This changed Closed request 3. The API would have refused it with 409.

The database's own checks (allowed status and category values, note
length, and the owner must exist) still apply, but they are only a
safety net. That is why normal work always goes through the app.


AUTOMATED CHECK
---------------

backend/tests/test_sql_practice.py runs queries A to E, the rollback and
the INSERT/DELETE on a temporary copy and checks the expected results.
