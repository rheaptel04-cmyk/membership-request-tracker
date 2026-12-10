# SQL practice (Stage 5)

> **DRAFT. Fill in "My prediction" BEFORE running each query, then compare.** The "Actual"
> column is what Claude got on 2026-12-10 on the untouched practice dataset. The short answers
> under each query are there to check myself against; rewrite them in my own words.

## How to run the practice safely

Everything here uses a **disposable copy**, `data/practice.db`, never the app's `data/tracker.db`.

```bash
cd backend
source .venv/bin/activate
python -m app.practice reset      # (re)create data/practice.db with exactly the page 8 dataset
python -m app.practice run        # reset, then run every query and exercise below and print results
```

To type the SQL myself (macOS has `sqlite3` built in), from the project folder:

```bash
sqlite3 -header -column data/practice.db      # after running the reset above
```

Inside `sqlite3`, paste a query and press Enter. Type `.quit` to leave. Run
`python -m app.practice reset` again any time to get back to the exact dataset.

## The practice dataset (assignment page 8)

Owners: 1 Alex Patel, 2 Jamie Lee, 3 Morgan Diaz.

| ID | Member | Category | Status | Owner |
|----|--------|----------|--------|-------|
| 1 | M100 | Contact update | Open | 1 |
| 2 | M101 | Membership question | Open | NULL |
| 3 | M102 | Document request | Closed | 2 |
| 4 | M100 | Membership question | Open | 2 |
| 5 | M103 | Contact update | Closed | 1 |
| 6 | M104 | Document request | Open | NULL |

## A. Retrieve records

```sql
SELECT * FROM requests;
```

| My prediction | Actual |
|---------------|--------|
| | 6 rows, 8 columns (request_id, member_ref, category, summary, status, owner_id, resolution_note, created_at) |

- `*` means "every column".
- The status filter in the app does **not** change this query: it is a separate SQL statement
  with no WHERE, so it returns every row.
- No ORDER BY means **no promised order**. The rows happened to come back 1 to 6, but SQLite is
  allowed to return them in any order.

## B. Filter and sort

```sql
SELECT request_id, member_ref
FROM requests
WHERE status = 'Open'
ORDER BY request_id;
```

| Version | My prediction | Actual |
|---------|---------------|--------|
| `'Open'` | | 1 M100, 2 M101, 4 M100, 6 M104 |
| `'Closed'` | | 3 M102, 5 M103 |

- `SELECT request_id, member_ref` chooses the **columns**.
- `WHERE status = 'Open'` chooses the **rows**.
- `ORDER BY request_id` sorts them.

## C. Count by status

```sql
SELECT status, COUNT(*) AS total
FROM requests
GROUP BY status
ORDER BY status;
```

| My prediction | Actual |
|---------------|--------|
| | 2 rows: Closed 2, Open 4 |

- GROUP BY makes **one result row per status value**, and there are only two values, so 2 rows.
- `total` is how many requests are in each group (2 + 4 = 6), which is why it differs from the
  number of result rows.

## D. Keep unassigned requests

```sql
SELECT r.request_id, o.display_name
FROM requests AS r
LEFT JOIN owners AS o ON o.owner_id = r.owner_id
ORDER BY r.request_id;
```

| Version | My prediction | Actual |
|---------|---------------|--------|
| LEFT JOIN | | 1 Alex Patel, 2 NULL, 3 Jamie Lee, 4 Jamie Lee, 5 Alex Patel, 6 NULL |
| INNER JOIN | | 1 Alex Patel, 3 Jamie Lee, 4 Jamie Lee, 5 Alex Patel (2 and 6 disappear) |

- `r` is a short name (alias) for the `requests` table, `o` for `owners`.
- LEFT JOIN keeps **every request**, even when there is no matching owner (name shows NULL).
- INNER JOIN keeps only rows that have a match on both sides, so the unassigned requests 2 and
  6 disappear. That is why the app uses LEFT JOIN (`REQUEST_SELECT` in `backend/app/db.py`):
  otherwise unassigned requests would vanish from the list.

## E. Find the latest two requests

```sql
SELECT request_id, created_at
FROM requests
ORDER BY created_at DESC, request_id DESC
LIMIT 2;
```

| My prediction | Actual |
|---------------|--------|
| | 6 (2026-11-06T09:00:00Z), then 5 (2026-11-05T09:00:00Z) |

- `DESC` means newest first; `request_id DESC` breaks ties if two have the same time.
- `LIMIT 2` keeps only the first two. SQL Server writes this as `SELECT TOP 2 ...` instead.
- This is the same order the app's list uses.

## Rollback (a change I do not keep)

Use **one** connection for the whole thing (one `sqlite3` session):

```sql
BEGIN;
UPDATE requests SET owner_id = 1 WHERE request_id = 2;
SELECT request_id, owner_id FROM requests WHERE request_id = 2;
ROLLBACK;
SELECT request_id, owner_id FROM requests WHERE request_id = 2;
```

| Step | My prediction | Actual |
|------|---------------|--------|
| Inside the transaction | | 2, 1 |
| After ROLLBACK | | 2, NULL |

- `BEGIN` starts a transaction; `ROLLBACK` throws away every change since then.
- **If WHERE were missing:** `UPDATE requests SET owner_id = 1;` changes **every** row.
  Claude's run (also undone with ROLLBACK) changed 6 rows, so all owners became 1.

## INSERT exercise

```sql
INSERT INTO requests
    (member_ref, category, summary, status, owner_id, resolution_note, created_at)
VALUES ('M105', 'Contact update', 'Practice request 7', 'Open', 3, NULL, '2026-11-07T09:00:00Z');
SELECT COUNT(*) FROM requests;
SELECT * FROM requests WHERE request_id = 7;
```

| Check | My prediction | Actual |
|-------|---------------|--------|
| New request_id | | 7 (SQLite picks the next number because request_id is not given) |
| Row count | | 7 |

## Targeted DELETE exercise

```sql
DELETE FROM requests WHERE request_id = 7;
SELECT COUNT(*) FROM requests;
SELECT * FROM requests WHERE request_id = 7;
```

| Check | My prediction | Actual |
|-------|---------------|--------|
| Rows deleted | | 1 |
| Row count | | 6 |
| Row 7 | | gone (no result) |

## Why direct SQL bypasses the business rules

The rules "only Open requests can be assigned" and "a request closes only once" live in the
**API** (`backend/app/main.py`). SQL typed straight into the database never goes through the
API, so nothing stops it. Example (Claude's run, undone with ROLLBACK):
`UPDATE requests SET owner_id = 3 WHERE request_id = 3;` changed Closed request 3, which the API
would refuse with 409. The database's own CHECK constraints (allowed status and category values,
note length) and the foreign key still apply, but they are only a safety net. That is why the
normal workflow always goes through the app and the API.

## Automated check

`backend/tests/test_sql_practice.py` runs queries A to E, the rollback and the INSERT/DELETE on a
temporary copy and checks the expected results from page 9.
