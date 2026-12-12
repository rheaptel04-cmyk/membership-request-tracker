# Stage 6 bug investigation: list does not refresh after closing

> **DRAFT in plain words.** Claude ran these steps on 2026-12-12 and recorded the real output.
> Before the demo I should repeat the reproduction myself (section "Reproduce it yourself") so I
> can describe what I saw, not just what this file says.

## Why a deliberate bug

By Stage 6 no real failure was left in a required feature (73 backend tests passing and the
browser checks in `docs/test-results.md`). As page 10 allows, a small, reversible UI bug was
introduced on its own Git branch, `stage6-bug-list-refresh`, and investigated there.

Branch history (all merged into `main`, so the steps stay visible with `git log --graph`):

| Commit | What it did |
|--------|-------------|
| `7a9ffca` | Introduced the bug |
| `36a0a50` | Added a frontend test that **fails** on the bug |
| `f130400` | Fixed it; the same test now **passes** |
| `2267701` | Merged the branch into `main` |

## Symptom (what a staff member would notice)

I open request 1 (Open), type a resolution note and click **Close request**. The detail view says
"Request closed." and shows the badge **Closed**, but the list above still shows request 1 as
**Open**. After I refresh the page, the list shows Closed.

## Evidence, layer by layer

| Question | How I checked | What I found |
|----------|---------------|--------------|
| Did the click send anything? (frontend) | Network tab after clicking Close request | `POST /api/requests/1/close` → **200**. **No** `GET /api/requests` after it. |
| Did the API accept it? (backend) | The POST response body | `status: "Closed"`, `resolution_note: "Address updated by phone"` |
| Is it really saved? (database) | `python -m app.show 1` | Row 1 is `'status': 'Closed'`, note saved. |
| What does the list show? | Look at the row, then reload | Before reload: **Open**. After reload: **Closed**. |

## Which layer I suspected, and why

**The frontend, specifically the list refresh.** The backend and database are fine: the API
answered 200 with the closed record and the stored row is Closed. Reloading fixes the display,
which means fresh data from the API is correct. What is missing is the page asking for the list
again: after the POST there is no `GET /api/requests`. So the code that runs *after* a
successful close is the place to look.

## Cause

In `frontend/src/components/RequestDetail.jsx`, `runAction()` normally calls `onChanged()` after a
successful change. `onChanged` is `loadRequests` from `App.jsx`, which fetches the list again.
The bug added a `refreshList` flag, and the close handler passed `false`, with a comment claiming
the detail view was enough. So after a close, `App` never re-fetched the list.

## Fix

Remove the flag so every successful action (save owner, save priority, close) calls `onChanged()`
again. The diff of the fix is 3 lines in `RequestDetail.jsx` (`git show f130400`).

## Check that would catch it again

Backend tests cannot catch this: the API and database were correct the whole time. So the
regression check is a **frontend test**, `frontend/src/App.test.jsx`
(`closing a request refreshes the list so the row shows Closed`). It renders the real `App`
with a fake API, closes request 1 and checks that:

1. a `GET /api/requests` is sent after the close, and
2. the list row now says Closed without reloading.

Run it with `cd frontend && npm test`.

| Code | Result |
|------|--------|
| With the bug (commit `36a0a50`) | **Failed**: `expected [ 'POST /api/requests/1/close' ] to include 'GET /api/requests'` |
| With the fix (commit `f130400`) | **Passed** |

After the fix the browser workflow was re-run: the network log shows
`POST /api/requests/1/close -> 200` followed by `GET /api/requests -> 200`, and the list row says
Closed straight away.

## Reproduce it yourself (about 5 minutes)

1. In the project folder: `git checkout 7a9ffca` (the buggy version). Without Git, look at the
   diff on GitHub instead: commit `7a9ffca`.
2. Start backend and frontend as usual, open <http://localhost:5173>, open the developer tools
   (`Cmd + Option + I`) and the **Network** tab.
3. View request 1, type a note, Close request. Watch the Network tab and the list row.
4. In the backend Terminal (Ctrl+C first, or a new window): `python -m app.show 1`.
5. `git checkout main` to go back to the fixed version.

## What I would say in one breath

"The list kept saying Open after a close. The network tab showed the POST returned 200 and no list
request followed, and the database row was Closed, so the data was right and the screen was stale.
That pointed to the frontend. The close handler skipped the list refresh. I restored it and added
a frontend test that fails without the refresh."
