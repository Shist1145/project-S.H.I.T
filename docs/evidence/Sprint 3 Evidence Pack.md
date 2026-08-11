# Sprint 3 Evidence Pack

Verified on 31 July 2026 using a separate temporary SQLite database.
The real project database was not changed.

Snapshot boundary: this pack describes the Sprint 3 state verified on
31 July, before the 1 August student-tracking and accessibility remediation.
The later implementation is preserved by commit `00100b5` and documented in
`1 August Remediation Evidence Pack.md`.

## 1. Test Summary

All 15 tests passed.

| ID | Test | Expected result | Actual result | Result |
|---|---|---|---|---|
| T01 | Open student page | HTTP 200 | HTTP 200 | PASS |
| T02 | Open teacher API without key | HTTP 403 | HTTP 403 | PASS |
| T03 | Submit a valid report | HTTP 201 and Pending | HTTP 201, Pending | PASS |
| T04 | Load reports with teacher key | New report returned | HTTP 200, report returned | PASS |
| T05 | Submit unknown status | HTTP 400 | HTTP 400, Invalid status | PASS |
| T06 | Change report status | API and SQLite save Under Repair | API and database both saved Under Repair | PASS |
| T07 | Submit an empty required field | HTTP 400 | HTTP 400, All fields are required | PASS |
| T08 | Submit an 81-character student name | HTTP 400 | HTTP 400, studentName is too long | PASS |
| T09 | Rename a text file to fake.jpg | Reject the file | HTTP 400, not a valid image | PASS |
| T10 | Upload a valid PNG | HTTP 201 and random file name | File saved with a 32-character random name | PASS |
| T11 | Open uploaded photo | 403 without key, 200 with key | 403 without key, 200 with key | PASS |
| T12 | Delete report with photo | Report and photo removed | HTTP 204 and photo file removed | PASS |
| T13 | Attempt photo path traversal | HTTP 404 | HTTP 404 | PASS |
| T14 | Migrate old Completed status | Becomes Resolved | Resolved | PASS |
| T15 | Load unusual stored values | Values remain readable | ASIA, EMOTIONAL DAMAGE, FAILER | PASS |

Full machine-readable results:

`docs/evidence/Sprint 3 Test Results.json`

## 2. PPT Text: Testing and Debugging

### Short version

I tested the program with 15 expected, boundary, and invalid cases. All 15
tests passed. The tests checked report submission, teacher access, status
updates, SQLite persistence, empty fields, field length limits, fake images,
valid images, photo access, file deletion, path traversal, database migration,
and unusual stored values.

### Detailed version

The testing used a separate temporary SQLite database, so my real report data
was not changed. A valid report returned HTTP 201 and was saved with Pending
status. An invalid status returned HTTP 400. After a valid PATCH request, both
the API response and SQLite database contained Under Repair. This confirmed
that the front end and database used the same saved value.

Boundary testing found that an empty required field and an 81-character
student name were both rejected by the server. I also renamed a text file to
fake.jpg. The server rejected it because its file bytes did not match the JPEG
signature. A real PNG was accepted and saved with a random file name.

The uploaded photo returned HTTP 403 without the teacher key and HTTP 200 with
the key. When its report was deleted, the saved photo file was also removed.
This confirmed that the database and upload folder did not leave unused files.

## 3. Trial 1: Reload All Reports or Update One Local Report

### Option A - Sprint 2

The Sprint 2 code sent a PATCH request and then called `loadReports(reportId)`.
This created a second GET request and downloaded the full report list after
every status change.

```javascript
if (response.ok) {
  await loadReports(reportId);
}
```

Source: Git commit `252dc4d`, old `teacher.html`, lines 307-321.

### Option B - Sprint 3

The Sprint 3 code reads the changed report returned by PATCH. It replaces only
that report in the local array and redraws the current view.

```javascript
const updatedReport = await response.json();

reports = reports.map(function (report) {
  return report.id === updatedReport.id ? updatedReport : report;
});

updateReportView();
```

Source: `app/static/teacher.html`, lines 576-584.

### Selection and reason

I selected Option B. Option A used two network requests for one status change:
one PATCH request and one GET request. Option B uses only one PATCH request.
This reduced the number of requests per update from two to one. It also kept
the status filters, counts, selected report, and database value consistent
without reloading the page.

## 4. Trial 2: Three Buttons or One Direct Action

### Option A - Sprint 2

Every report showed three status buttons:

```javascript
Mark Pending
Mark In Progress
Mark Completed
```

This used more space and allowed the user to select the status the report
already had.

### Option B - Sprint 3

The program now chooses one action from the current status:

```javascript
Pending      -> Start Repair
Under Repair -> Resolve
Resolved     -> Reopen
```

Source: `app/static/teacher.html`, lines 369-393 and 465-476.

### Selection and reason

I selected one direct action. It reduces the number of visible controls from
three to one on each report. The button label describes the next action, so
staff do not need to decide between three status values every time.

## 5. Trial 3: Temporary Browser Data or SQLite

### Option A - Sprint 1

The first prototype stored reports in a JavaScript array. It was fast to build,
but reports disappeared when the page was closed or refreshed. The student
form and staff dashboard were also in the same HTML page.

Evidence: Git commit `f14bcca`.

### Option B - Sprint 2 and Sprint 3

The later version uses a Python server and SQLite. The student and teacher
pages use API requests to share the same stored report data. Reports remain
available after the page is refreshed.

Evidence: Git commit `252dc4d` and `app/server.py`.

### Selection and reason

I selected SQLite because permanent shared data was required for the teacher
workflow. SQLite does not need a separate database program or external
package, so it kept the prototype small while making the reports persistent.

## 6. Advanced Programming Evidence

### Collections

The teacher page stores report objects in an array. It filters, sorts, finds,
maps, and removes reports. The status update uses `map()` to replace one
object without rebuilding every object.

Source: `app/static/teacher.html`.

### Functions with parameters and return values

Examples include:

- `getStatusAction(status)`
- `getStatusClass(status)`
- `clean_report_data(data)`
- `photo_signature_is_valid(photo_data, content_type)`
- `get_report(connection, report_id)`

These functions separate validation, database work, display logic, and status
logic into smaller sections.

### GUI events

The student form responds to submit, file selection, and remove-photo events.
The teacher page responds to report selection, filtering, sorting, status
buttons, refresh, and delete actions.

### Data integrity and error handling

The server checks required fields, maximum field lengths, valid status values,
upload size, image type, image signature, report IDs, teacher access, and
database errors. SQL values are passed as parameters instead of being joined
into SQL text.

## 7. Relevant Implications

### Functionality

Functionality was addressed with client-side checks, server-side validation,
SQLite transactions, status validation, database migration, and deletion
cleanup. Test T06 confirmed that the API and SQLite database saved the same
status. All 15 tests passed.

### Usability

The student and teacher tasks were separated into different pages. The teacher
page uses one direct status action instead of three status buttons. Reports
can be filtered and sorted, and the status totals update without a page
reload.

### Privacy

Uploaded photos are stored outside the static HTML folder. The server requires
the prototype teacher key before it sends a report list or photo. Photo
responses use `Cache-Control: private, no-store` and
`X-Content-Type-Options: nosniff`.

This only reduces casual access during local testing. The hard-coded teacher
key is not a complete login system. A production version would require proper
accounts, password storage, and permission management.

## 8. PPT Text: Sprint 3 Reflection

Sprint 3 improved both functionality and efficiency. The main planned change
was an interactive status workflow. I trialled two front-end update methods.
The old method sent PATCH and then downloaded every report again. The selected
method uses the report returned by PATCH and replaces one item in the local
array. This reduced each status update from two network requests to one while
keeping the filters, totals, detail view, and SQLite value consistent.

I also replaced three status buttons with one action based on the current
status. This reduced repeated controls and made the next step clearer for
staff. Photo upload was added as extra work. Testing showed that checking only
the selected file type was not enough, so the server also checks the actual
file signature. A text file renamed as fake.jpg was rejected during testing.

Fifteen expected, boundary, and invalid tests passed. These tests confirmed
that reports were stored, status changes persisted, invalid input was
rejected, photos were protected, and deleted reports did not leave photo files.
The outcome is more reliable than the earlier prototype because the important
decisions are supported by comparison and testing rather than only visual
changes.

## 9. PPT Text: Final Evaluation

Planning divided the outcome into a student form, teacher interface, server,
database, status workflow, validation, and photo handling. This made it
possible to develop and test one component at a time. Feedback from Sprint 1
showed that student submission and staff management should not remain on one
page, so Sprint 2 separated the two end-user workflows and added permanent
SQLite storage.

During Sprint 3, trialling improved the status component. The first method
reloaded all reports after every PATCH request. The selected method updates one
object in the local reports array. It uses one request instead of two and still
updates the report list, filters, totals, detail panel, and database. I also
replaced three status buttons with one direct action to reduce unnecessary
controls.

Testing was used to confirm these decisions. Fifteen tests covered expected
inputs, boundary values, invalid data, permissions, database migration, image
validation, and file deletion. All tests passed. The fake-image test showed
that an extension check alone was not reliable, so the server checks image
signatures. The deletion test confirmed that removing a report also removes
its photo.

The final prototype is a high-quality local classroom outcome because it is
functional, persistent, simple to start, and divided around the needs of
students and staff. Its main limitation is that the teacher key is only a
prototype passcode. A future version should use proper user accounts and give
students a way to check the status of their own reports.

## 10. Version-Control Evidence

The following commits prove the saved iteration history:

- `f14bcca` - Add school report system prototype
- `252dc4d` - Organize project files and add database prototype
- `00100b5` - Complete Sprint 3 workflow and remediation checks

Commit `00100b5` was authored by Steven Shi on 5 August 2026 and pushed to
`origin/main`. It preserves the current Python server, separate student and
teacher interfaces, JavaScript syntax checks, and regression tests. A live
GitHub commit page or screenshot of that commit can be used as the online
version-control evidence.
