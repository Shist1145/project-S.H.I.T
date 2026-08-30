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
Teacher page: http://127.0.0.1:8000/teacher
```

The teacher page asks for the shared prototype passcode `teacher123` in an
in-page form. The launcher no longer places that value in the browser address
bar.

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

### Sprint 4 working refinement - 18 August 2026

The current local working tree adds a bounded student-page refinement based on
the real Sprint 3 warning that a lost private tracking reference cannot be
recovered safely:

- Keeps the submit button disabled until every required field is ready
- Keeps the previous reference visible if a later submission request fails
- Blocks another submission until the current reference is saved or confirmed
- Adds Copy reference and Download reminder actions
- Warns before refresh or close while a new reference is still unsaved
- Avoids `localStorage`, so the private reference is not left in persistent
  browser storage on a shared device
- Adds an explicit Python-path option and repeatable launcher check
- Adds focused automated checks for the new normal and protection paths

This technical prototype is preserved on `main` by commit `15103c6`. The
commit and automated checks do not by themselves prove student authorship,
teacher approval, a human trial, or another-device testing.

### Reliability refinement - 23 August 2026

An isolated HTTP audit used temporary databases and upload folders and found
backend failures that the earlier `25/25` suite did not cover. The Sprint 4
implementation preserved by commit `15103c6` now:

- starts a new database with no fake or demonstration reports;
- validates PNG, JPEG, and WebP container structure instead of accepting a
  filename or short signature alone;
- rejects unsupported request media types with HTTP `415`;
- rejects invalid Unicode and out-of-range SQLite report IDs with controlled
  HTTP `400` responses instead of disconnecting;
- keeps the submitted bearer reference out of the tracking response; and
- includes regression checks for every reproduced failure plus PNG, JPEG,
  `VP8`, `VP8L`, and `VP8X` containers with no real image payload.

This is genuine technical refinement evidence. It still does not prove a human
usability trial, teacher approval, student authorship, another-device testing,
or a production-ready release.

### Final interface refinement - 23 August 2026

A page-level review found that the teacher page depended on a blocking browser
prompt. In the local in-app browser used for this check, that prompt was not
supported and stopped the teacher script; prompt cancellation or a wrong value
also had no in-page retry route. The launcher additionally exposed the shared
prototype passcode in the page URL.

The current working tree now:

- uses a labelled, keyboard-accessible teacher passcode form;
- gives a clear wrong-passcode message and lets the teacher retry;
- removes a legacy launch key from the visible page URL;
- opens the teacher page without placing the passcode in the address bar;
- announces teacher load, status, delete, and connection results without
  replacing the selected report details;
- uses 16 px student form text and at least 44 px interactive targets; and
- explains the prototype privacy boundary beside student name, photo, and
  teacher access controls.

This is a real automated and page-level interface refinement. It is not a human
student/staff trial or proof of another physical device/browser, and the shared
passcode remains a prototype bearer secret rather than account authentication.

## Main Features

### Student Page

- Enter student name, location, issue type, priority, and description
- Check required fields before submission
- Show clear error and success messages
- Preview an optional JPEG, PNG, or WebP photo
- Limit each photo to 5 MB
- Use consistent 16 px controls and 44 px interaction targets
- Send the report to the backend with `fetch`
- Receive a random private tracking reference
- Copy or download the private reference before leaving the success state
- Prevent a new report from replacing an unsaved reference
- Check issue type, location, created time, and current status with that reference

### Teacher Page

- Enter the shared prototype passcode in an accessible page form
- Retry after a missing or incorrect passcode without reloading the page
- Load saved reports from SQLite
- View report details
- Filter and sort the report list
- Search reports by ID, student, location, issue, priority, status, or description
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
- Send the current teacher interface's passcode in a request header instead of
  placing it in API or photo URLs
- Keep older database files working through a small database migration
- Generate tracking references for both new and existing reports
- Return only issue type, location, status, and created time from the student
  tracking API without echoing the submitted bearer reference
- Reject unsupported JSON media types, invalid Unicode, and unsafe report IDs
- Check PNG, JPEG, and WebP structure before saving an uploaded photo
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

If Python exists in a non-standard location, set `SCHOOL_REPORT_PYTHON` to its
full `python.exe` path before running `START.bat`. The launcher can be checked
without starting the server:

```bat
set "SCHOOL_REPORT_PYTHON=C:\path\to\python.exe"
set "SCHOOL_REPORT_CHECK_ONLY=1"
START.bat
```

## Test Data

A new database starts empty. The server does not insert a fake report when the
program starts or when all reports have been deleted.

The historical unusual-value record remains in the saved Sprint evidence. The
current regression suite recreates unusual values only inside a temporary test
database and confirms that they remain readable. Existing real databases are
migrated in place; their saved reports are not replaced by the test fixture.

## Automated Checks

Run the Python regression suite:

```bash
py -3 -m unittest discover -s tests -p "test_*.py" -v
```

The suite uses temporary databases and upload folders. It does not change the real `data/reports.db` file.

If Node.js is available, also check both embedded JavaScript programs plus the
Iteration 4 student and teacher behaviour workflows:

```bash
node tests/check_javascript.mjs
```

The current local suite produces 25 Python PASS results plus four JavaScript
PASS results: two syntax checks and two Iteration 4 behaviour workflows, for
`29/29 PASS`. It
covers page delivery, security headers, teacher access,
valid and invalid reports, private tracking, status persistence, field
boundaries, null values, malformed and non-object JSON, strict request media
types, invalid Unicode, safe SQLite ID boundaries, structural image validation,
protected photos, deletion cleanup, path traversal, empty first-run data,
explicit unusual-value fixtures, tracking-response minimisation, and old-
database migration. The focused Iteration 4 checks also cover live submit
availability, unsaved-reference protection, copy/download controls, the unload
warning, the explicit Python launcher path, the in-page teacher access retry,
address-bar passcode minimisation, and the final control-size convention.

## Assessment Evidence

The repository publishes a reviewed subset of the Sprint evidence. Start with
[`docs/evidence/README.md`](docs/evidence/README.md), which maps each iteration
to its source commit and explains the evidence boundaries.

The public set includes the Sprint 1, Sprint 2, and Sprint 3 evidence packs and
test results, the 1 August remediation evidence and 21-check result file, the
Sprint 4 plan, and repeatable evidence commands. Sprint 1 and Sprint 2 tests are
clearly labelled as retrospective verification. The Sprint 3/remediation
implementation is preserved by commit `00100b5` and remote branch
`sprint-3-remediation`; the final Sprint 4 technical code is commit `15103c6`.

A separate local file, `Reliability Refinement Evidence - 23 August 2026.md`,
records the backend decision and retest cycle in more detail. The implemented
source and regression coverage are published in commit `15103c6`; the bulky
assessment working file remains under the normal local-document policy.

`Final Interface Refinement Evidence - 23 August 2026.md` separately records
the later teacher-access and digital-media-convention cycle so the earlier
`27/27` backend result is not rewritten as though all final interface work
already existed at that point.

Original assessment briefs, feedback forms, PowerPoint working copies, local
databases, uploaded photos, server logs, and screenshots containing private
tracking references remain local. Git publication is verified by commit
`15103c6` on `main` and branch `sprint-3-remediation`. Current student/staff
feedback, another browser or physical device, and the student's own final
evaluation remain outstanding and must not be invented.

## Prototype Limits

The teacher key is a simple shared prototype passcode, not a complete login
system. The current page keeps it out of the visible address bar and request
URLs by sending it in a request header; the server still accepts legacy
`?key=...` links for compatibility. Student tracking
references reduce predictable-ID exposure, but they are also prototype secrets
and should not be shared publicly. The server only listens on `127.0.0.1`, so
it is designed for local classroom testing.
