# Sprint 2 Evidence Pack

Source version: Git commit `252dc4d`

The saved Sprint 2 version was tested again on 31 July 2026 using a separate
temporary SQLite database. This is retrospective verification of the saved Git
version. The original database and current project were not changed.

## 1. Actual Sprint 2 Outcome

Sprint 2 changed the single-page browser prototype into a connected system:

- Separate student and teacher pages
- A Python HTTP server
- SQLite database storage
- Student POST API
- Teacher GET API
- Status PATCH API
- Report DELETE API
- Client-side and server-side validation
- Prototype teacher-key checks
- Parameterised SQL
- Error responses for invalid and missing data

Basic status management and delete actions already existed in this Sprint 2
Git version. Sprint 3 later refined the status names, controls, and update
efficiency.

## 2. Test Summary

The saved Sprint 2 Git version passed 14 out of 14 regression tests.

| ID | Test | Expected result | Actual result | Result |
|---|---|---|---|---|
| S2T01 | Open student page | HTTP 200 | HTTP 200 | PASS |
| S2T02 | Open teacher page | HTTP 200 | HTTP 200 | PASS |
| S2T03 | Load reports without key | HTTP 403 | HTTP 403 | PASS |
| S2T04 | Submit valid report | HTTP 201 and Pending | HTTP 201 and Pending | PASS |
| S2T05 | Submit empty field | HTTP 400 | HTTP 400 | PASS |
| S2T06 | Submit 601-character description | HTTP 400 | HTTP 400 | PASS |
| S2T07 | Submit invalid JSON | HTTP 400 | HTTP 400 | PASS |
| S2T08 | Change status without key | HTTP 403 | HTTP 403 | PASS |
| S2T09 | Submit invalid status | HTTP 400 | HTTP 400 | PASS |
| S2T10 | Save valid status | API and DB contain In Progress | Both contained In Progress | PASS |
| S2T11 | Restart server | Report remains available | Report returned after restart | PASS |
| S2T12 | Delete missing report | HTTP 404 | HTTP 404 | PASS |
| S2T13 | Delete existing report | HTTP 204 and row removed | HTTP 204 and zero rows | PASS |
| S2T14 | Load unusual values | Values remain stored | Values remained stored | PASS |

Full results:

`docs/evidence/Sprint 2 Test Results.json`

## 3. PPT Text: Testing and Debugging

I later reran the saved Sprint 2 Git version with fourteen regression tests.
All fourteen tests passed. The tests checked both pages, report submission,
teacher access, required fields, maximum field lengths, invalid JSON, invalid
status values, SQLite persistence, server restart, missing report IDs, delete,
and unusual stored values.

A valid report returned HTTP 201 with Pending status. After the server was
stopped and started again, the report was still returned by the teacher API.
This confirmed that the data was stored in SQLite instead of only remaining in
browser memory.

Boundary and invalid tests also passed. An empty field, a 601-character
description, malformed JSON, and an unknown status all returned HTTP 400.
Teacher actions without the key returned HTTP 403. Deleting a missing report
returned HTTP 404 instead of crashing the server.

These tests were rerun later against commit `252dc4d`. They verify the saved
version but should not be described as a testing log made during the original
Sprint 2 dates.

## 4. Trial 1: One Page or Separate End-User Pages

### Option A - Sprint 1

The form, report list, details, and staff controls were placed on one HTML
page. This was fast for the first MVP, but it mixed student and teacher tasks.

### Evidence from end-user feedback

The Sprint 1 tester said the reports should move to a different page from the
form. The tester also suggested rearranging the page setup for Sprint 2.

### Option B - Sprint 2

Sprint 2 created a student submission page and a teacher dashboard. The Python
server served both pages and connected them to the same SQLite database.

### Selection and reason

I selected separate pages because the two end users perform different tasks.
Students need a short submission process. Teachers need to view, update, and
delete saved reports. Separating the pages reduced irrelevant controls for
students and gave staff a dedicated management area.

## 5. Trial 2: Temporary Array or SQLite

### Option A - Sprint 1

Reports were stored in a JavaScript array. This required no server or database,
but new reports disappeared when the page refreshed.

### Option B - Sprint 2

Reports were sent to a Python API and stored in SQLite. The teacher page loaded
the same records through the API.

### Selection and reason

I selected SQLite because permanent shared data was required for the teacher
workflow. It worked with Python's standard library and did not require a
separate database application. Test S2T11 confirmed that a submitted report
remained available after the server restarted.

## 6. Trial 3: Direct File Opening or Local Server

At first, opening the HTML file directly did not connect correctly to the
backend API. The final Sprint 2 method served both HTML pages through the
Python server at `127.0.0.1`. This gave the pages and API one consistent local
origin.

I selected the server method because it allowed the browser pages, Python
routes, and SQLite database to operate as one system. `START.bat` was added to
reduce the difficulty of starting the prototype.

## 7. Advanced Programming Evidence

### Database connection and transaction handling

```python
@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
```

This reused one connection pattern and handled commit, rollback, and close.

### Server-side validation

```python
for field, max_length in MAX_FIELD_LENGTHS.items():
    value = str(data.get(field, "")).strip()
    if not value:
        return None, "All fields are required."
    if len(value) > max_length:
        return None, f"{field} is too long."
```

The same loop validates several fields using a dictionary of length limits.

### Parameterised SQL

```python
cursor = connection.execute(
    "UPDATE reports SET status = ? WHERE id = ?",
    (new_status, report_id),
)
```

Data values are passed separately from the SQL statement.

### Converting database data for JavaScript

```python
def row_to_report(row):
    return {
        "id": row["id"],
        "studentName": row["student_name"],
        "location": row["location"],
        "status": row["status"],
    }
```

This function converts SQLite column names into the object names expected by
the browser pages.

## 8. PPT Text: Task 1

### Task 1: Separate the Student and Teacher Workflows

Sprint 1 feedback said that the report list should move away from the student
form. I used this feedback to create two purpose-specific pages. The student
page focused on entering and submitting a report. The teacher page focused on
loading, viewing, updating, and deleting reports.

Both pages were served by the same Python server. This made the page structure
clearer for each end user and prepared the program for shared database data.
The change addressed usability and end-user requirements because students no
longer saw staff management controls.

## 9. PPT Text: Task 2

### Task 2: Add SQLite Storage and a Python API

The Sprint 1 array was useful for a first MVP, but reports disappeared after a
refresh. I replaced the temporary array as the main storage method with an
SQLite database. The student page sent POST requests to the Python API, and the
teacher page used GET requests to load saved reports.

I added server-side validation because browser validation could be bypassed.
The server rejected missing fields, over-length fields, malformed JSON,
unknown status values, invalid IDs, and unauthorised teacher actions.
Parameterized SQL was used when inserting, updating, selecting, and deleting
records.

Testing confirmed that a submitted report remained available after the server
restarted. This showed that SQLite solved the persistence limitation found in
Sprint 1.

## 10. PPT Text: Sprint 2 Review

Sprint 2 changed the outcome from a temporary single-page prototype into a
connected reporting system. Sprint 1 feedback directly informed the decision
to separate student submission from teacher management. This created clearer
interfaces for two different end-user roles.

The main technical trial compared temporary browser data with SQLite. SQLite
was selected because reports needed to survive refreshes and server restarts.
The saved Sprint 2 version later passed fourteen regression tests, including
normal, boundary, malformed, unauthorised, and not-found cases.

The front end, API, and database worked together, but the basic teacher status
interface still displayed three buttons and downloaded the full report list
after each status update. These limitations became clear targets for Sprint 3:
use clearer status names, show one direct action, and update one local report
without a second GET request.

## 11. Correction Required in the Existing PPT

The current Sprint 2 backlog says that report details, status management, and
teacher-only actions were moved to the next sprint. However, commit `252dc4d`
already contains a detail view, status PATCH route, teacher-key checks, and
delete actions.

Describe these as basic Sprint 2 features. Sprint 3 should be described as
refining their usability, workflow, validation, photo support, and efficiency.

## 12. Missing Sprint 2 Feedback Sheet

The Sprint 2 feedback file previously mentioned in Downloads is not currently
present in Downloads or the project evidence folder. This pack does not invent
feedback that cannot be verified.

If the file is found again, add its exact comments and show which Sprint 3
changes responded to them. Until then, use the Git comparison and the verified
Sprint 2 tests as the main evidence.
