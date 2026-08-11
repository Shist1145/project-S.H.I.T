# Sprint 1 Evidence Pack

Source version: Git commit `f14bcca`

The saved Sprint 1 version was tested again on 31 July 2026. This is
retrospective verification of the original Git version. It should not be
described as testing that happened on the original Sprint 1 date.

## 1. Actual Sprint 1 Outcome

Sprint 1 created a single-page minimum viable product. It contained:

- A student report form
- Student name, location, issue type, priority, and description fields
- Required-field validation
- A JavaScript array for temporary report data
- A report list and report detail view
- Status totals
- Basic status update and delete actions
- Safe text display with `escapeText()`
- One unusual-value test report

The reports were not permanent. Refreshing the page returned the array to its
original state.

## 2. Test Summary

The saved Sprint 1 Git version passed 10 out of 10 regression tests.

| ID | Test | Expected result | Actual result | Result |
|---|---|---|---|---|
| S1T01 | Load the initial report list | One report card | One report card | PASS |
| S1T02 | Display unusual priority | Unknown value uses safe high class | `high` | PASS |
| S1T03 | Display HTML-like text | Characters are encoded | HTML characters escaped | PASS |
| S1T04 | Submit an empty field | Show error, add no report | Error shown, array unchanged | PASS |
| S1T05 | Submit a valid report | Report 101, Pending | Report 101, Pending | PASS |
| S1T06 | Show submission feedback | Success shown, error hidden | Correct messages shown | PASS |
| S1T07 | Change report status | In Progress | In Progress | PASS |
| S1T08 | Update status total | One In Progress | One In Progress | PASS |
| S1T09 | Delete report 101 | Report removed | Remaining ID was 100 | PASS |
| S1T10 | Generate next report ID | 101 | 101 | PASS |

Full results:

`docs/evidence/Sprint 1 Test Results.json`

## 3. PPT Text: Sprint 1 Testing

I later reran the saved Sprint 1 Git version using ten regression tests. All
ten tests passed. A valid form submission created report 101 with Pending
status. An empty required field showed an error and did not add a report.
Changing a report to In Progress updated both the report object and the status
total. Deleting the report removed it from the array.

I also tested unusual and unsafe-looking text. The priority value FAILER used
the safe high-priority style instead of breaking the interface. HTML-like text
was converted into normal text by `escapeText()`. This stopped report text from
being interpreted as HTML.

These tests confirm the behaviour of the saved Sprint 1 version. They were
rerun later, so they are regression evidence rather than an original Sprint 1
testing log.

## 4. End-User Feedback Evidence

Feedback source:

`docs/evidence/Steven Shi - Sprint 1_ End-User Feedback Sheet.docx`

The end user said:

- The purpose was clear.
- The outcome was "very straightforward".
- The pending report list was a useful interactive feature.
- The text was easy to read against the white background.
- The page was still raw HTML and needed visual design.
- The reports should move to a different page from the form.

## 5. How Feedback Informed Sprint 2

The feedback showed that the basic form was understandable, so I kept the main
form fields and simple submission process. However, the report list and form
were used by different end users. Students needed to submit reports, while
staff needed to review them.

I used this information to plan two separate pages for Sprint 2. I also planned
to improve the visual layout because the first version was described as raw
HTML. This was a functional change based on end-user roles, not only a colour
change.

## 6. Technical Evidence

### Required-field validation

```javascript
if (!studentName || !location || !issueType ||
    !priority || !description) {
  errorBox.style.display = "block";
  successBox.style.display = "none";
  return;
}
```

This stopped incomplete reports from being added to the array.

### Modifying data in a collection

```javascript
reports.unshift(newReport);

const report = reports.find(item => item.id === reportId);
report.status = newStatus;

reports = reports.filter(report => report.id !== reportId);
```

The program added, found, changed, and removed objects in a JavaScript array.
This is evidence of modifying data stored in a collection.

### Functions with parameters and return values

```javascript
function getPriorityClass(priority) {
  if (priority === "Medium") return "medium";
  if (priority === "Low") return "low";
  return "high";
}
```

The function receives a priority value and returns the CSS class required by
the interface.

### Safe text handling

```javascript
function escapeText(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
```

This was tested with HTML-like input and stopped the input from being treated
as page code.

## 7. PPT Text: Task 1

### Task 1: Create the Report Form and Validation

I created a single HTML page containing a school issue report form. The form
collected student name, location, issue type, priority, and description. I
added a submit event listener so JavaScript could read and check the values.

The first component I tested was required-field validation. When one field was
empty, the program displayed an error and returned before creating a report.
When all fields contained values, the program created a report object with a
new ID, Pending status, and the current time.

This produced the minimum working reporting process required for the first
MVP. It was simple enough for classmates to test before I added permanent
storage or separate user interfaces.

## 8. PPT Text: Task 2

### Task 2: Display and Manage Temporary Reports

I stored report objects in a JavaScript array and used functions to draw the
report list, details, and status totals. Users could select a report, change
its status, and delete it. The interface redrew itself after each change.

I included one test report containing non-standard location, issue type,
priority, and date values. This checked that unexpected stored text did not
break the interface. Unknown priority text used the safe high-priority style.
The `escapeText()` function also converted HTML characters before displaying
user-controlled text.

The limitation was that the array only existed in the browser. Refreshing or
closing the page removed new reports. This result directly created the need
for permanent database storage in Sprint 2.

## 9. PPT Text: Sprint 1 Review

Sprint 1 produced a functional single-page MVP. Students could complete a
report form, receive validation feedback, and create a temporary report.
Reports could be selected, viewed, updated, and deleted from a JavaScript
array.

End-user feedback confirmed that the purpose was clear and the interaction was
straightforward. The user also said the page looked like raw HTML and that the
report list should be separated from the form. This feedback identified both
a visual weakness and a problem with combining student and staff workflows.

The main technical limitation was temporary storage. New reports disappeared
after a refresh because they only existed in the JavaScript array. Based on
testing and feedback, Sprint 2 would separate the student and teacher pages,
add a Python server, and store reports in SQLite.

## 10. Correction Required in the Existing PPT

The current Sprint 1 backlog and Task 2 slide say that water leaks and broken
windows were automatically marked high priority, and that the form recorded
student involvement.

Those features are not present in Git commit `f14bcca`. The saved code uses a
manual priority field and does not contain an involvement field. Keep the
claims only if a matching original source file can be recovered. Otherwise,
replace them with the Task 2 text in this evidence pack so the PPT matches the
available code evidence.
