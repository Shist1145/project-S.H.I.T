# School Infrastructure Reporting System

## Project Overview

This project is a web-based school infrastructure reporting system for a Level 2 Digital Technologies assessment.

Students use one page to report damaged school facilities and privately check progress with a random tracking reference. Teachers and maintenance staff use a separate page to review reports, change their status, and remove reports.

The prototype stays small. It uses plain HTML, CSS, JavaScript, Python, and SQLite. It does not need an external framework or package.

## Quick Start

Double-click:

```text
START.bat
```

No terminal command is needed. The launcher starts the server and opens:

```text
Student page: http://127.0.0.1:8000/student
Teacher page: http://127.0.0.1:8000/teacher?key=teacher123
```

If the server is already running, `START.bat` only opens the two pages.

## Sprint Progress

### Sprint 1

- Created the first student report form
- Added required field checks
- Stored temporary report objects in a JavaScript array
- Displayed and managed temporary reports on one page

### Sprint 2

- Separated the student page and teacher page
- Added a Python backend server
- Added permanent SQLite storage
- Added client-side and server-side validation
- Confirmed that reports stay after a page refresh

### Sprint 3

The updated Sprint 3 plan requires a status field, direct status actions, a front-end `fetch` request, and a database update.

The current prototype now:

- Uses `Pending`, `Under Repair`, and `Resolved`
- Shows one direct status action on each teacher report
- Saves every status change in SQLite
- Updates the report, filters, and counts without reloading the whole page
- Filters reports by status
- Sorts reports by newest, oldest, or priority
- Uses a smaller header and a green interface
- Allows an optional report photo
- Shows the photo in the teacher detail view
- Returns a private tracking reference after submission
- Lets a student check limited report progress without opening teacher data
- Improves keyboard access and live form messages

## Main Features

### Student Page

- Enter student name, location, issue type, priority, and description
- Check required fields before submission
- Show clear error and success messages
- Preview an optional JPEG, PNG, or WebP photo
- Limit each photo to 5 MB
- Send the report to the backend with `fetch`
- Receive a random private tracking reference
- Check issue type, location, created time, and current status with that reference

### Teacher Page

- Load saved reports from SQLite
- View report details
- Filter and sort the report list
- See status totals
- Move a report through the three status values
- View an attached report photo
- Delete a report and its saved photo

### Backend

- Validate report data again before saving it
- Create, read, update, and delete reports through API routes
- Save reports in SQLite
- Save photos with random file names
- Protect teacher actions and uploaded photos with the prototype teacher key
- Keep older database files working through a small database migration
- Generate tracking references for both new and existing reports
- Return only limited fields from the student tracking API
- Send no-store and basic browser security headers

## Project Structure

```text
project-S.H.I.T/
|-- app/
|   |-- server.py
|   `-- static/
|       |-- student.html
|       `-- teacher.html
|-- data/
|   |-- reports.db
|   `-- uploads/
|-- docs/
|   |-- assessment-briefs/
|   |-- evidence/
|   |-- notes/
|   `-- archive/
|-- tests/
|   |-- test_app.py
|   |-- test_static_assets.py
|   `-- check_javascript.mjs
|-- START.bat
|-- README.md
`-- .gitignore
```

- `app/` contains the working program.
- `data/` contains local reports and photos.
- `docs/` contains local assessment documents plus a curated public Sprint
  evidence set under `docs/evidence/`.
- `tests/` contains repeatable API, database, migration, security, accessibility, and static checks.
- `START.bat` is the normal way to run the prototype.

The `data/` folder and unselected assessment documents under `docs/` are
ignored by Git. Reports, uploaded photos, PowerPoint working copies, assessment
briefs, and private screenshots stay on this computer. Only the reviewed Sprint
evidence files listed in `docs/evidence/README.md` are intentionally tracked.

## Manual Start

The manual command is:

```bash
py -3 app/server.py
```

If the Python launcher is not available, use the installed Python program directly. `START.bat` checks the common Windows Python locations automatically.

## Test Data

When a completely empty database is created, the server adds one unusual-value test report. This report checks that:

- An unknown priority value does not break the teacher page
- A non-standard location can still be displayed
- A non-standard issue type can still be displayed
- Unknown priority text uses the safe high-priority style

Normal users cannot create these values through the student form. They would need to change the request or database directly.

## Automated Checks

Run the Python regression suite:

```bash
py -3 -m unittest discover -s tests -p "test_*.py" -v
```

The suite uses temporary databases and upload folders. It does not change the real `data/reports.db` file.

If Node.js is available, also check both embedded JavaScript programs:

```bash
node tests/check_javascript.mjs
```

The current suite covers page delivery, security headers, teacher access,
valid and invalid reports, private tracking, status persistence, field
boundaries, null values, malformed and non-object JSON, image validation,
protected photos, deletion cleanup, path traversal, unusual stored values, and
old-database migration.

## Assessment Evidence

The repository publishes a reviewed subset of the Sprint evidence. Start with
[`docs/evidence/README.md`](docs/evidence/README.md), which maps each iteration
to its source commit and explains the evidence boundaries.

The public set includes the Sprint 1, Sprint 2, and Sprint 3 evidence packs and
test results, the 1 August remediation evidence and 21-check result file, the
Sprint 4 plan, and repeatable evidence commands. Sprint 1 and Sprint 2 tests are
clearly labelled as retrospective verification. The Sprint 3/remediation
implementation is preserved by commit `00100b5`.

Original assessment briefs, feedback forms, PowerPoint working copies, local
databases, uploaded photos, server logs, and screenshots containing private
tracking references remain local. Current student/staff feedback, another
browser or physical device, and later real Sprint 4 refinement evidence are
still outstanding and must not be invented.

## Prototype Limits

The teacher key is a simple prototype passcode, not a complete login system. Student tracking references reduce predictable-ID exposure, but they are also prototype secrets and should not be shared publicly. The server only listens on `127.0.0.1`, so it is designed for local classroom testing.
