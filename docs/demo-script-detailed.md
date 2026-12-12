# Demo script, step by step

Follow this from top to bottom. Every numbered step is **one action**. Lines in
**"quotes"** are what you say out loud. You can read them from this page, that's fine.

You need: your Mac, a web browser (Brave or Chrome), Terminal, and this page open on your
phone or a second screen (or printed).

---

# PART 1: Get ready (do this 15 minutes before the demo)

## A. Reset the app to clean practice data

1. Press **Cmd + Space**, type `Terminal`, press **Return**. A Terminal window opens.
   This is **Window 1 (backend)**.
2. Paste this and press Return:
   ```
   cd ~/Downloads/membership-request-tracker-main/backend
   ```
3. Paste this and press Return:
   ```
   source .venv/bin/activate
   ```
   The line now starts with `(.venv)`.
4. Paste this and press Return:
   ```
   python -m app.reset --yes
   ```
   It says `Reset done: 3 owners and 6 requests restored.`
   (This wipes your test requests so the demo starts clean. Your new request will be number 7.)
5. Paste this and press Return:
   ```
   uvicorn app.main:app --reload --port 8000
   ```
   Wait until it says `Application startup complete`. **Leave this window alone from now on.**

## B. Start the web page

6. Press **Cmd + N** to open a second Terminal window. This is **Window 2 (frontend)**.
7. Paste this and press Return:
   ```
   cd ~/Downloads/membership-request-tracker-main/frontend
   ```
8. Paste this and press Return:
   ```
   npm run dev
   ```
   It shows `Local: http://localhost:5173/`. **Leave this window alone too.**

## C. Get a third window ready (for showing the database)

9. Press **Cmd + N** again. This is **Window 3 (database)**.
10. Paste this and press Return:
    ```
    cd ~/Downloads/membership-request-tracker-main/backend
    ```
11. Paste this and press Return:
    ```
    source .venv/bin/activate
    ```
12. Paste this but **do NOT press Return yet** (you'll press it during the demo):
    ```
    python -m app.show 7
    ```

## D. Open the browser tabs

You will show the code on GitHub in the browser, so you don't need any code editor. GitHub shows
line numbers and highlights the right lines for you.

13. Open your browser. In **tab 1**, go to `http://localhost:5173`.
    You see "Membership Request Tracker" and a list of 6 requests.
14. Still in tab 1, press **Cmd + Option + I**. A developer panel opens (at the side or bottom).
15. In that panel, click the word **Network** at the top. Leave it open. It may be empty; that's fine.
16. Open **tab 2** (Cmd + T) and paste this link, then press Return (sign in to GitHub if asked):
    ```
    https://github.com/rheaptel04-cmyk/membership-request-tracker/blob/main/frontend/src/components/RequestForm.jsx#L21-L39
    ```
    Lines 21 to 39 are highlighted in yellow.
17. Open **tab 3** with this link:
    ```
    https://github.com/rheaptel04-cmyk/membership-request-tracker/blob/main/frontend/src/api.js#L73-L75
    ```
18. Open **tab 4** with this link:
    ```
    https://github.com/rheaptel04-cmyk/membership-request-tracker/blob/main/backend/app/rules.py#L26-L38
    ```
19. Open **tab 5** with this link:
    ```
    https://github.com/rheaptel04-cmyk/membership-request-tracker/blob/main/backend/app/main.py#L88-L91
    ```
20. Open **tab 6** with this link:
    ```
    https://github.com/rheaptel04-cmyk/membership-request-tracker/blob/main/backend/app/db.py#L191-L210
    ```
21. Click back on **tab 1** (the app). You're ready.

If a highlighted spot ever looks wrong, press **Cmd + F** on that page and search for:
`handleSubmit` (tab 2), `createRequest` (tab 3), `class RequestCreate` (tab 4),
`def create_request` (tab 5), `def insert_request` (tab 6).

---

# PART 2: The demo (5 minutes)

## Minute 1: What the app is for (just talk, no clicking)

22. Say:
    **"This is a Membership Request Tracker. Right now, the membership team tracks member
    requests in emails and spreadsheets, so it's hard to see what's still open, who is working
    on it, and how it was solved."**
23. Say:
    **"This app puts it all in one place. Staff can create a request, assign it to someone,
    and close it with a note saying how it was resolved."**
24. Say:
    **"It's a practice app that runs only on my computer. The members and staff are made up.
    There's no login, no real data and no hosting. Those are outside the scope."**
25. Say:
    **"It has three parts: a React web page, a Python backend made with FastAPI, and a SQLite
    database file. Only the backend touches the database."**

## Minutes 2 and 3: Show it working

### Create a request

26. In tab 1, click the **Member reference** box and type: `M300`
27. Click the **Category** dropdown and choose **Document request**.
28. Click the **Priority** dropdown and choose **Urgent**.
29. Click the **Summary** box and type: `Replacement membership card`
30. Say: **"I'll create a new urgent request."**
31. Click **Submit**.
    You see "Request 7 saved." and request 7 at the top of the list, marked Urgent.
32. Say: **"It's saved as request 7. New requests are always Open with no owner, and the
    newest ones show at the top."**
33. In the Network panel, click the line that says **requests** (if there are two, pick the one
    whose Method or Type is POST; you may need to hover to see it).
34. Say: **"Here you can see the browser sent the form to the backend, and the backend answered
    201, which means created."** (Point at the status 201.)

### Assign it

35. In the list, on the row for request 7, click **View**. The details appear below the list.
    (Scroll down if you can't see them.)
36. In the details, click the **Owner** dropdown and choose **Jamie Lee**.
37. Click **Save owner**. It says "Owner saved." and the list shows Jamie Lee.
38. Say: **"Now it's assigned to Jamie Lee."**

### Filter

39. Scroll up to the list. Click the **Show** dropdown and choose **Open**.
40. Click the **Priority** dropdown right under it and choose **Urgent**.
    Only request 7 is left.
41. Say: **"The two filters work together: this shows only requests that are both Open and
    Urgent."**
42. Set **Show** back to **All**, and **Priority** back to **All**.

### Show a rejected action

43. Scroll down to the details of request 7. Click in the **Resolution note** box.
44. Press the **space bar** 3 times (only spaces, no letters).
45. Click **Close request**.
    A red message says "A resolution note is required to close a request."
46. Say: **"If I try to close it without a real note, it's refused, and the request stays Open.
    The backend checks this rule too, so it can't be skipped by going around the page."**

### Close it

47. Click in the **Resolution note** box, delete the spaces (press Backspace 3 times), and type:
    `New card posted to member`
48. Click **Close request**.
    It says "Request closed.", the status is Closed, and the dropdowns are greyed out.
49. Say: **"Now it's closed with the note. A closed request is read-only, so it can't be
    reassigned or changed. You can see the list updated straight away too."**

## Minute 4: Follow the request through the code

50. Say: **"Now I'll follow that request from the page to the database."**
51. Click **tab 2** (RequestForm.jsx).
52. Say: **"This is the form on the page. When I click Submit, this handleSubmit function runs.
    It checks nothing is blank, disables the Submit button while it saves, and calls
    createRequest."**
53. Click **tab 3** (api.js).
54. Say: **"createRequest sends the form as JSON to the backend address /api/requests."**
55. Click **tab 4** (rules.py).
56. Say: **"On the backend, these are the rules. Spaces are trimmed, the member reference has to
    be 1 to 20 characters, the summary 1 to 200, the category has to be one of the three, and
    priority is Normal or Urgent. 'Forbid' means the browser can't sneak in other fields like
    the status. If any rule fails, the answer is a 422 error and nothing is saved."**
57. Click **tab 5** (main.py).
58. Say: **"This is the endpoint that receives the request. It only runs once the rules have
    passed, and then it calls the database code."**
59. Click **tab 6** (db.py).
60. Say: **"This is the SQL. It's an INSERT with question-mark placeholders, so what the user
    types is never pasted straight into the SQL. The status is always set to Open. And commit
    saves it to the file before the backend says it worked."**
61. Click on **Window 3** (the Terminal where you pasted `python -m app.show 7`). Press **Return**.
    It prints the database file location and request 7 with its status, priority and note.
62. Say: **"And here is the actual row in the database file. Because it's saved in the file,
    it's still there after I restart the app or refresh the page."**

## Minute 5: The bug and the change

63. Say: **"For the testing stage, there were no real bugs left, so the assignment says to add a
    small bug on purpose and investigate it. I added one where the list didn't update after
    closing a request."**
64. Say: **"To find it, I looked at three things. In the Network tab, the close request
    succeeded with 200, but no request to reload the list came after it. In the database, the
    row already said Closed. And refreshing the page showed it correctly."**
65. Say: **"So the data was right and only the screen was out of date. That pointed to the
    front end. The code after closing skipped the step that refreshes the list. I put that step
    back, and added a front-end test that fails if the refresh is missing."**
66. Say: **"Then the change request: staff wanted to mark requests Normal or Urgent and filter
    by it."**
67. Say: **"That touched every part: a new column in the database, a rule that only allows
    Normal or Urgent, a filter and a new endpoint in the backend, and the dropdowns and column
    on the page."**
68. Say: **"I didn't reset the database, because that would delete everyone's requests. An
    upgrade adds the column, sets all existing requests to Normal, and saves a copy first. If you
    run it twice, the second time it does nothing. I checked every old request was unchanged,
    and all the old tests still pass along with the new ones."**
69. Say: **"That's the demo. Happy to take questions."**

---

# PART 3: Questions they might ask (short answers to say)

**"What did you ask the AI to do?"**
"I gave it the assignment and had it build one stage at a time. I ran each stage on my Mac,
checked the results, and asked questions when something didn't make sense."

**"What did you question or correct?"**
"At one point the AI told me to delete my old project folder before downloading the new version.
I asked why, because my work was in it. It agreed and changed the step to renaming the folder
instead, so nothing was lost."
You can also say: "In the SQL practice, I predicted the LEFT JOIN would drop the requests with no
owner, but it kept them with a blank owner. Only the INNER JOIN drops them. That taught me the
difference."

**"Why is validation repeated on the server?"**
"The checks on the page only help people using the page. Someone could send data straight to
the backend, so the backend has to check every rule itself."

**"How do you know the data was saved?"**
"The backend only says success after it commits to the database file. I can see the row with
`python -m app.show`, and it's still there after restarting."

**"What would need to change for real staff?"**
"A login with permissions, protection for real member data, backups, monitoring, hosting it on
proper servers, and a bigger database like SQL Server or PostgreSQL, because many people would
use it at the same time."

**"What does require_open do?"**
"It checks a request is Open before assigning, changing priority or closing. If it's Closed, it
answers with a 409 error."

If you don't know an answer, it's okay to say: **"I'm not sure, but I'd check it in [file]."**

---

# After the demo

70. In Window 1 and Window 2, press **Ctrl + C** to stop the app.
