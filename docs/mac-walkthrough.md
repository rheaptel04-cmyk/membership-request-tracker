# Running the project on my Mac (step by step)

You only do Part A once. After that, use Part C every time.

## Part A: check your tools (once)

1. Open **Terminal**: press `Cmd + Space`, type `Terminal`, press Enter.
2. Paste this and press Enter:

   ```bash
   python3 --version
   ```

   You need **Python 3.11 or higher**. If it shows 3.9, says "command not found", or a box pops up
   asking to install developer tools, install Python from <https://www.python.org/downloads/macos/>
   (click the big yellow download button, open the file, click through the installer). Then quit
   Terminal (`Cmd + Q`), open it again and repeat this step.
3. Paste this and press Enter:

   ```bash
   node --version
   ```

   You need **v20.19 or higher**. If it is lower or "command not found", install the **LTS**
   version from <https://nodejs.org/>, then quit and reopen Terminal.

## Part B: get the code and install (once)

1. Go to <https://github.com/rheaptel04-cmyk/membership-request-tracker>, click the green
   **Code** button, then **Download ZIP**.
2. Open your **Downloads** folder and double-click the ZIP. You get a folder called
   `membership-request-tracker-main`.
3. In Terminal, paste these lines and press Enter. It takes a minute or two.

   ```bash
   cd ~/Downloads/membership-request-tracker-main/backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python -m app.seed
   python -m pytest
   ```

   The last line should end with **98 passed**.
4. Open a **second** Terminal window with `Cmd + N`, then paste:

   ```bash
   cd ~/Downloads/membership-request-tracker-main/frontend
   npm install
   ```

## Part C: start the app (every time)

1. **Window 1 (backend):**

   ```bash
   cd ~/Downloads/membership-request-tracker-main/backend
   source .venv/bin/activate
   uvicorn app.main:app --reload --port 8000
   ```

   Leave it running. You should see `Using database: /Users/.../data/tracker.db`.
2. **Window 2 (frontend):**

   ```bash
   cd ~/Downloads/membership-request-tracker-main/frontend
   npm run dev
   ```

   Leave it running too.
3. Open <http://localhost:5173> in your browser. You should see the **New request** form and the
   **Requests** list with the 6 practice requests.
4. Open <http://127.0.0.1:8000/docs> to try the API.
5. To stop: click each Terminal window and press `Ctrl + C`.

## Part D: the checks to see with your own eyes

- **Network tab:** at <http://localhost:5173> press `Cmd + Option + I`, click **Network**, then
  create a request in the form. Click the `requests` line with method POST. Look at the
  **Payload** (what React sent), the status (201) and the **Response** (the saved request with its ID).
- **Backend down:** press `Ctrl + C` in Window 1, fill in the form and click **Submit**: you see an
  error message and your typing is still there. Run `uvicorn app.main:app --reload --port 8000`
  again and click **Submit** again: it saves.
- **Assign and close (Stage 4):** click **View** on your request. Pick an owner, **Save owner**;
  pick **Unassigned**, **Save owner**; type a resolution note, **Close request**. Refresh the page:
  it is still Closed and the controls are greyed out. Try closing with only spaces: you get an error.
- **SQL practice (Stage 5):** in a third window run `python -m app.practice run` from `backend/`
  (with `source .venv/bin/activate` first), or type the queries yourself as explained in
  `docs/sql-practice.md`.
- **Your own record:** in `/docs`, open **POST /api/requests**, click **Try it out**, paste
  `{"member_ref": "M100", "category": "Contact update", "summary": "Change email address"}`,
  click **Execute**. Note the ID it gives you (7 on a fresh database).
- **Proof it is saved:** stop the backend, start it again, and in a third window run:

  ```bash
  cd ~/Downloads/membership-request-tracker-main/backend
  source .venv/bin/activate
  python -m app.show 7
  ```

  It prints where the database file is and your record.

Then tick the "Seen on my Mac" column in `docs/test-results.md`.

## Part E: Day 3 on my Mac (Stage 6, Stage 7 and the upgrade)

The new code comes as a new ZIP. The trick is to bring my **old** database along, so I can watch
the upgrade keep my records instead of starting fresh.

1. Rename the old folder so the new ZIP does not clash: in Finder, rename
   `membership-request-tracker-main` in Downloads to `tracker-day2`.
2. Download the ZIP again from GitHub (green **Code** → **Download ZIP**) and double-click it.
3. Copy my old database into the new folder (one line):

   ```bash
   mkdir -p ~/Downloads/membership-request-tracker-main/data && cp ~/Downloads/tracker-day2/data/tracker.db ~/Downloads/membership-request-tracker-main/data/
   ```

4. Install, then run the upgrade **before** starting the backend:

   ```bash
   cd ~/Downloads/membership-request-tracker-main/backend
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python -m app.upgrade
   ```

   It should say "Added the priority column", where it saved a copy, and
   "Original fields unchanged for every request: YES". Run `python -m app.upgrade` **again**: now
   it says "Nothing was changed".
5. Tests: `python -m pytest` should end with **98 passed**.
6. Frontend, in a second window:

   ```bash
   cd ~/Downloads/membership-request-tracker-main/frontend
   npm install
   npm test
   ```

   `npm test` should say **2 passed**. Then start everything as in Part C.
7. In the browser: create an Urgent request, set Show = Open and Priority = Urgent, change its
   priority, close it, and see the priority control greyed out. Restart the backend and reload.
8. Stage 6 by hand: stop the backend and submit (error, typing kept), restart and submit again.
   Press **Tab** from the top of the page and check you can reach every control.
9. Optional: reproduce the bug yourself, see "Reproduce it yourself" in `docs/bug-investigation.md`
   (needs Git; otherwise read commit `7a9ffca` on GitHub).
10. Practise the demo with `docs/demo-script.md`.
