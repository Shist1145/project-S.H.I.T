# 1 August Remediation Evidence Pack

Date completed: 1 August 2026  
Status: verified current working files and repaired portfolio copy; the
implementation was committed and pushed as `00100b5` on 5 August 2026

## 1. Reason for the Remediation

The audit found that the current program was technically strong but did not
fully meet the original requirement that students could track their submitted
report. It also found accessibility, repeatability, security-header, evidence,
and Portfolio problems.

The remediation was completed through source editing and automated command-line
testing. No browser, PowerPoint window, or other desktop interface was
controlled.

## 2. Completed Program Changes

### Private student status tracking

- Every new report receives a random 32-character tracking reference.
- Existing database rows receive a reference through a non-destructive schema
  migration when the updated server starts.
- The student page displays the private reference after a successful report.
- A separate tracking form sends the reference to `POST /api/track`.
- The tracking API returns only issue type, location, created time, and status.
- It does not return student name, description, photo, teacher key, teacher
  controls, or the full report list.
- Deleting a report also removes access through its tracking reference.

### Accessibility and interaction

- Student errors use an assertive live alert.
- Student success and tracking results use polite live status regions.
- Required fields and server length boundaries are reflected in the HTML.
- Input, select, textarea, and button focus indicators are explicit.
- Teacher report selection now uses a real button instead of a mouse-only
  clickable `div`.
- Inline `onclick` handlers were removed from teacher detail actions.
- Delete now requires confirmation and updates the local report collection
  without downloading the full report list again.

### Security and privacy controls

- JSON and page responses use `Cache-Control: no-store`.
- Responses include `X-Content-Type-Options: nosniff`.
- Responses include `X-Frame-Options: DENY`.
- Responses include `Referrer-Policy: no-referrer`.
- HTML responses include a local-only Content Security Policy compatible with
  the current embedded styles and scripts.
- The tracking reference is sent in a POST body rather than placed in a URL.

### Repeatable testing

The project now contains:

- `tests/test_app.py`
- `tests/test_static_assets.py`
- `tests/check_javascript.mjs`

The Python suite uses temporary databases and upload folders. It does not
change the real report database.

## 3. Verification Summary

| Group | Result |
|---|---|
| Python integration, migration, security, and static tests | 19/19 PASS |
| Student JavaScript syntax | PASS |
| Teacher JavaScript syntax | PASS |
| Total saved automated checks | 21/21 PASS |

Machine-readable results:

`docs/evidence/1 August Remediation Test Results.json`

### Presentation repair and QA

Repaired output:

`docs/evidence/Steven Shi - 12TDG Portfolio_ Project Planning & Development - Repaired 1 August 2026.pptx`

The original Sprint 3 Updated PowerPoint was preserved. The repaired copy:

- corrects the Sprint 1 and Sprint 2 history against commits `f14bcca` and
  `252dc4d`;
- removes internal/template prompts, `Task #` footers, and the unexplained AI
  link;
- adds an honest future Sprint 4 plan without invented results;
- adds the final evaluation and self-checklist;
- adds local `[Sources]` blocks to edited evidence slides; and
- preserves the source master, layouts, fonts, colours, screenshots,
  assessment tables, order, and 53-slide structure.

Presentation verification:

| Check | Result |
|---|---|
| Render and visual review | 53/53 slides reviewed |
| Original-canvas overflow | PASS |
| Template fidelity | PASS, 0 issues |
| Empty slide placeholders | PASS, 0 empty placeholders |
| Stale template/false-claim search | PASS |

## 4. Important Verified Behaviours

- Student and teacher pages return HTTP 200.
- Teacher report data remains protected without the prototype key.
- New submissions return Pending status and a valid private reference.
- Valid tracking returns only a limited five-field result.
- Invalid references return HTTP 400 and unknown valid-format references return
  HTTP 404.
- A teacher status change is immediately visible through student tracking.
- Missing or null fields, over-length names, malformed or non-object JSON,
  invalid statuses, and invalid IDs are rejected without a server exception.
- A text file renamed to `.jpg` is rejected.
- A valid PNG is protected without the teacher key and removed when its report
  is deleted.
- Upload path traversal is not exposed.
- Existing unusual values remain readable.
- An old database receives photo, tracking, and status-name migration without
  deleting its report.
- The teacher API does not reveal tracking references.
- HTML, JSON, photo, and 204 responses use the intended cache/security headers.

## 5. Assessment Meaning

### AS91896

The program now responds more completely to the specified task because both
student submission and private student progress tracking are present. The
tracking design uses a random collection key, a database migration, a limited
API representation, browser events, server validation, and error handling.
The saved automated tests improve the evidence for comprehensive testing,
robustness, and maintainability.

### AS91897

The remediation demonstrates that audit information was used to improve the
outcome. The requirement traceability review identified missing tracking. The
accessibility review identified a mouse-only report card. The evidence review
identified that previous tests were not stored as repeatable project tests.
Each finding led to a specific implementation and passing retest.

### AS91893

The student interface now contains submission and tracking as two related
tasks. The teacher report-selection control is keyboard accessible, and status
continues to use text as well as colour. The current responsive layout still
needs final screenshots and external end-user/device evidence for the
Portfolio.

## 6. Remaining Evidence and Process Work

The following items are not solved by the automated remediation:

- current student end-user feedback;
- current staff end-user feedback;
- testing on another browser or physical device;
- the formal Sprint 4 work after its scheduled start date.

If later Sprint 4 evidence changes the repaired PowerPoint, the presentation
checks above must be rerun before submission.

## 7. Copy-Ready Remediation Reflection

> A requirements and evidence audit found that the program did not yet let a
> student track a submitted report, even though tracking was part of the
> original scope. I added a random private reference to each report and a
> limited tracking API that returns only issue type, location, created time,
> and status. Existing database rows receive references through migration, so
> old reports are preserved. The same audit found that teacher report cards
> were mouse-only, so I changed report selection to a real keyboard-accessible
> button and added live regions for student messages. I also saved repeatable
> integration and static tests in the project. Nineteen Python tests and two
> JavaScript syntax checks passed. This remediation improved requirement fit,
> privacy, accessibility, robustness, and the quality of the assessment
> evidence without changing the real report database.

## 8. Copy-Ready Portfolio Repair Reflection

> I also audited the assessed PowerPoint against the saved Git versions, current
> code, test evidence, and visual renders. I corrected unsupported Sprint 1 and
> Sprint 2 claims, removed template instructions and unexplained links, added an
> honest future Sprint 4 plan, inserted the final evaluation and checklist, and
> shortened slides that overflowed or overlapped their footer. I preserved the
> original deck and exported a repaired copy. All 53 slides were rendered and
> inspected. The overflow, template-fidelity, empty-placeholder, and stale-text
> checks passed. Future Sprint 4 feedback, device results, and Git evidence are
> still excluded until they actually occur.
