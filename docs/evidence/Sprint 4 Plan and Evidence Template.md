# Sprint 4 Plan and Evidence Template

Status on 18 August 2026: **LOCAL TECHNICAL REFINEMENT IMPLEMENTED AND
AUTOMATED CHECKS PASS; TEACHER GATE, STUDENT-OWNED ASSESSMENT EVIDENCE, HUMAN
TRIALS AND DEVICE EVIDENCE STILL OUTSTANDING**
Sprint start date shown in the portfolio: 10 August 2026

For the current verified baseline, four-iteration structure and final evidence
map, also use:

`Iteration 4 Working Evidence Pack - 17 August 2026.md`

Technical change and debugging evidence:

`Iteration 4 Technical Evidence - 18 August 2026.md`

This file is a working template. Do not describe a planned Sprint 4 task as
completed until the work occurs after the sprint begins and its evidence is
saved.

## 1. Pre-Sprint Remediation Already Completed

The following repairs were completed on 1 August after the Excellence audit.
They are current remediation evidence, not Sprint 4 evidence:

- private student report tracking with random references;
- migration references for existing database rows;
- limited student tracking API fields;
- keyboard-accessible teacher report selection;
- live student error, success, and tracking messages;
- required fields and client/server boundary alignment;
- response cache and browser security headers;
- saved repeatable Python and JavaScript checks; and
- 21/21 passing remediation checks.

Source:

`docs/evidence/1 August Remediation Evidence Pack.md`

## 2. Sprint 4 Goal

Reduce accidental tracking-reference loss, preserve privacy, use real end-user
and device evidence to evaluate the refinement, complete the version-control
history, update the repaired PowerPoint with only real evidence, and rerun
final program and slide quality assurance.

## 3. Baseline Before Sprint 4

The current working program provides:

- student report submission and optional photo upload;
- a private tracking reference returned after submission;
- limited student status lookup;
- separate student and teacher pages;
- server and SQLite validation;
- teacher report loading, selection, filtering, sorting, status, and deletion;
- protected photos and deletion cleanup;
- responsive layouts and keyboard-accessible teacher report selection;
- live student messages; and
- 21 passing saved remediation checks;
- a 76-slide working PowerPoint source with corrected implication evidence,
  honest Sprint 4 placeholders, assessment schedules and source notes; and
- passing overflow, template-fidelity, empty-placeholder, stale-text, and
  slide-by-slide visual checks for that repaired copy.

Remaining process and evidence limitations:

- no current student end-user trial;
- no current staff end-user trial;
- no recorded test on another browser or physical device;
- real Sprint 4 evidence has not yet been inserted into the repaired
  PowerPoint; and
- presentation QA must be rerun after the 17 August reference edit and again if
  real Iteration 4 evidence later changes the deck.

## 4. Proposed Backlog

| ID | Task | Reason | Status | Evidence link or note |
|---|---|---|---|---|
| S4B01 | Conduct a current student trial | Confirm submission, reference handling, and tracking are understandable | NOT STARTED | |
| S4B02 | Conduct a current staff trial | Confirm report selection, filtering, status, and deletion are understandable | NOT STARTED | |
| S4B03 | Test another browser or physical device | Complete cross-platform evidence beyond programmatic viewport checks | NOT STARTED | |
| S4B04 | Apply evidence-based final interface refinements | Respond to the real lost-reference feedback without adding a risky recovery route | TECHNICAL WORKING COPY COMPLETE; ASSESSMENT STATUS UNCONFIRMED | Copy/download/confirm gate, unload warning, live submit validation and launcher repair recorded in `Iteration 4 Technical Evidence - 18 August 2026.md` |
| S4B05 | Reconcile, commit, and push the working tree | Preserve the Sprint 3/remediation/final transition | COMPLETED | `00100b5` is published as `sprint-3-remediation`; final Sprint 4 code is `15103c6` on `main` |
| S4B06 | Update the repaired PowerPoint with real Sprint 4 evidence | Add only dated feedback, tests, refinements, and Git evidence that actually occur | TECHNICAL INSERTION COMPLETE; STUDENT/HUMAN GATES OPEN | Final 76-slide local copy contains the verified 23 August evidence and preserves protected teacher slides |
| S4B07 | Rerun final clean-start, regression, and slide QA | Confirm the final post-Sprint outcome and portfolio are complete | PARTIAL | `29/29` passes; final slide overflow/template/package QA passes; normal unconfigured startup and human/device evidence remain open |

## 5. Planned Tests

Results below distinguish completed technical checks from human, device, Git
and portfolio checks that have not occurred.

| ID | Test | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|
| S4T01 | Student end-user trial | User submits and tracks a report without assistance | NOT RUN | NOT RUN | |
| S4T02 | Staff end-user trial | User finds, understands, updates, and safely deletes a report without assistance | NOT RUN | NOT RUN | |
| S4T03 | Keyboard-only task trial | Student and teacher workflows can be completed without a mouse | NOT RUN | NOT RUN | |
| S4T04 | Another browser or physical device | Main workflow functions and remains readable | NOT RUN | NOT RUN | |
| S4T05 | Retest after evidence-led change | The selected refinement protects an unsaved reference without regression | Automated working-copy path passed; human retest not run | PARTIAL PASS | JavaScript behaviour workflow plus full regression |
| S4T06 | Clean-folder startup | `START.bat` starts the intended server and opens both pages | Explicit interpreter selection reported Python 3.12.13 and launcher check passed; normal unconfigured machine still lacks registered Python | PARTIAL PASS | `SCHOOL_REPORT_CHECK_ONLY=1`; configuration still required on this machine |
| S4T07 | Full saved regression suite | All Python and JavaScript checks pass | 25 Python PASS; two JavaScript syntax PASS; student and teacher behaviour workflows PASS | PASS | `RUN_ITERATION_4_CHECKS.bat` displayed `29/29 PASS` after the later 23 August interface refinement; the separate 18 August `25/25` and backend-cycle `27/27` results remain dated evidence |
| S4T08 | Rerun PowerPoint overflow after Sprint 4 edits | No content is outside the slide canvas | Final 23 August 76-slide copy returned no overflow | PASS | `slides_test.py` on the final local copy |
| S4T09 | Rerun final slide visual inspection after Sprint 4 edits | No overlap, placeholder text, unreadable copy, or unsupported current-result claim | All 76 slides rendered; all edited slides checked full-size; template fidelity 0 issues; placeholders/default prompts 0; protected slides 74-76 matched | PASS | Final renders, layout files and PPTX package scan |
| S4T10 | Final Git verification | Correct branch, intended files, commit hash, and remote push are verified | `main` = `15103c6`; `sprint-3-remediation` = `00100b5`; GitHub account and remote refs verified | PASS | `origin` remote verification after push |
| S4T11 | Isolated backend reliability probe | Reproduced malformed inputs return controlled responses without fake first-run data or secret echo | Baseline failures reproduced; refined source returned expected `400`/`415`, empty first-run data, and four-field tracking response; supplemental runtime audit passed 53/53 including 24 concurrent submissions | PASS | `Reliability Refinement Evidence - 23 August 2026.md` |

## 6. Implementation Log

Create one entry for every meaningful Sprint 4 change.

### Technical working-copy entry - 18 August 2026

**Date:** 18 August 2026<br>
**Backlog ID:** S4B04 and S4B07<br>
**Component:** Student submission success/reference protection and launcher<br>
**Problem or evidence:** Sprint 3 feedback warned that a lost reference cannot
be recovered; source review found that the previous reference was hidden at the
start of a later request and that the empty form submit control remained
enabled. The post-restart launcher also could not locate a registered Python.<br>
**Options considered:** Prevent loss with copy/download/confirmation versus an
identity/recovery route.<br>
**Selected change and reason:** Prevent loss; smaller scope and lower privacy
risk.<br>
**Files changed:** `app/static/student.html`, `START.bat`, focused tests,
README and local evidence.<br>
**Test IDs run:** S4T05, S4T06 and S4T07 technical portions.<br>
**Result:** 25/25 automated PASS results; explicit Python launcher check PASS.<br>
**Evidence:** `Iteration 4 Technical Evidence - 18 August 2026.md`.<br>
**Remaining limitation:** Gate 0, personal assessed explanation, human/device
trials, normal unconfigured startup, Git preservation and a repeat QA pass after
student-owned evidence/writing are inserted remain.

### Reliability working-copy entry - 23 August 2026

**Date:** 23 August 2026<br>
**Backlog ID:** S4B04 and S4B07<br>
**Component:** Backend input, upload, first-run data, and tracking-response
reliability<br>
**Problem or evidence:** An isolated probe against the exact saved baseline
source reproduced an automatic fake record, corrupt PNG/WebP acceptance,
out-of-range ID and invalid-Unicode disconnects, acceptance of `text/plain`
JSON, and tracking-reference echo. The first combined retest also exposed an
intermittent Windows connection abort on rejected request bodies.<br>
**Options considered:** Keep the permissive prototype paths; add a large image
decoding dependency; or make bounded standard-library checks and minimise the
tracking response.<br>
**Selected change and reason:** Use an empty first-run database, structural
image checks, strict media types, explicit Unicode/SQLite bounds, minimum
tracking fields, and bounded rejected-body draining. This directly addresses
the reproduced failures without adding accounts, recovery data, or a runtime
package.<br>
**Files changed:** `app/server.py`, focused Python tests, runner, README and
dated evidence/source-of-truth records.<br>
**Test IDs run:** S4T07 and S4T11.<br>
**Result:** 24 Python PASS, two JavaScript syntax PASS, one behaviour PASS;
`27/27 PASS`. The final paired rejection tests completed 40 focused executions
with 0 failures, and five consecutive broader audits each passed 53/53.<br>
**Evidence:** `Reliability Refinement Evidence - 23 August 2026.md`.<br>
**Remaining limitation at this checkpoint:** Structural image checks are not a
full pixel decoder; human/device trials, teacher approval, student authorship,
final evaluation, commit/push and post-insertion PowerPoint QA remained open.
The Git and local PowerPoint QA gates were completed later under S4T08-S4T10.

### Final interface working-copy entry - 23 August 2026

**Date:** 23 August 2026<br>
**Backlog ID:** S4B04 and S4B07<br>
**Component:** Teacher entry/retry flow and student digital-media conventions<br>
**Problem or evidence:** A page-level check showed that `/teacher` depended on
a native prompt. The observed in-app browser reported `prompt() is not
supported` and stopped the script. The launcher also exposed the shared
prototype passcode in the visible teacher URL. Measured student controls used
13.3333/15 px text with mostly 35-37 px targets.<br>
**Options considered:** Keep the prompt and URL convenience, or use a labelled
in-page form with retry and URL cleanup; keep compact controls, or use a
measurable 16 px / 44 px convention.<br>
**Selected change and reason:** Use the in-page form and larger convention to
improve compatibility, privacy minimisation, keyboard/error handling, and touch
usability without claiming accounts or human acceptance.<br>
**Files changed:** `app/static/student.html`, `app/static/teacher.html`,
`START.bat`, focused tests, runner, README and dated evidence.<br>
**Test IDs run:** S4T05 and S4T07 technical portions.<br>
**Result:** Fresh no-key load had no console error; wrong-key and legacy-URL
paths were recoverable; visible student controls measured 16 px and at least
44 px; `29/29 PASS`.<br>
**Evidence:** `Final Interface Refinement Evidence - 23 August 2026.md`.<br>
**Remaining limitation:** The passcode remains a shared bearer value used by
local API/photo requests; no human student/staff or physical-device trial,
teacher approval or student evaluation is claimed. Code commit/push and the
local post-edit PowerPoint QA were completed later under S4T08-S4T10.

### Entry Template

**Date:**  
**Backlog ID:**  
**Component:**  
**Problem or evidence:**  
**Options considered:**  
**Selected change and reason:**  
**Files changed:**  
**Test IDs run:**  
**Result:**  
**Screenshot, log, feedback, or commit evidence:**  
**Remaining limitation:**

## 7. End-User Feedback Log

### Student Trial

**Date:**  
**Version or commit:**  
**Task given:**  
**Exact feedback:**  
**Observed difficulty:**  
**Decision made:**  
**Change completed:**  
**Retest result:**

### Staff Trial

**Date:**  
**Version or commit:**  
**Task given:**  
**Exact feedback:**  
**Observed difficulty:**  
**Decision made:**  
**Change completed:**  
**Retest result:**

## 8. Debugging Evidence Log

Use real Sprint 4 examples only.

### Debugging Example 1 - reference hidden too early

**Initial failure:** A prior private reference could disappear from the visible
page when a later submission began, even if the later network request failed.<br>
**Expected result:** Keep the current reference visible until it is saved or a
replacement report is successfully created.<br>
**Actual result:** The baseline submit handler set
`createdTrackingBox.hidden = true` before awaiting the response.<br>
**Cause found:** Success-state cleanup occurred at request start instead of
confirmed success.<br>
**Code or design change:** Removed the early hide and added copy, download,
confirmation, new-submission gating and unload protection.<br>
**Retest result:** Behaviour workflow PASS and full 25/25 result.<br>
**Evidence:** `Iteration 4 Technical Evidence - 18 August 2026.md`.

### Debugging Example 2 - launcher could not find Python

**Initial failure:** The normal launcher stopped because `py -3` reported that
no Python was installed.<br>
**Expected result:** A valid non-standard interpreter can be selected and
verified without starting the app.<br>
**Actual result:** The baseline launcher had no explicit interpreter setting
and searched a narrow path set.<br>
**Cause found:** Interpreter discovery was incomplete.<br>
**Code or design change:** Added `SCHOOL_REPORT_PYTHON`, broader standard path
checks and `SCHOOL_REPORT_CHECK_ONLY`.<br>
**Retest result:** `Python 3.12.13` and `Python launcher check passed.`<br>
**Evidence:** `Iteration 4 Technical Evidence - 18 August 2026.md`.

### Debugging Example 3 - accepted headers were not valid images

**Initial failure:** A PNG signature plus arbitrary bytes and a WebP `VP8X`
canvas with no image payload both received HTTP `201`.
**Expected result:** Only a structurally plausible image of the declared type
is saved.
**Actual result:** The baseline checked only a short signature/container name.
**Cause found:** File-type identification was being used as image validation.
**Code or design change:** Added bounded PNG chunk/CRC, JPEG marker, and WebP
RIFF/image-payload checks. `VP8X` no longer counts as image data by itself.
**Retest result:** Both incomplete containers return HTTP `400`; genuine PNG,
JPEG, and WebP diagnostic files are accepted.
**Evidence:** `Reliability Refinement Evidence - 23 August 2026.md`.

### Debugging Example 4 - controlled `415` could intermittently disconnect

**Initial failure:** The first complete 23 August runner stopped when a wrong-
content-type request ended with Windows error `10053` instead of HTTP `415`.
**Expected result:** Every rejected media-type request receives a stable JSON
error response.
**Actual result:** 2 of 12 focused repetitions aborted the connection.
**Cause found:** The rejected request body was left unread before the server
closed the connection.
**Code or design change:** Drain small rejected bodies and explicitly close
oversized/invalid-body connections.
**Retest result:** The first targeted change passed 30 focused repetitions. A
broader audit then exposed the same cause on an invalid-ID early return. After
all early POST/PATCH/DELETE rejections used the bounded drain, 40 focused test
executions produced 0 failures; five consecutive broader audits each passed
53/53 and the full runner displayed `27/27 PASS`.
**Evidence:** `Reliability Refinement Evidence - 23 August 2026.md`.

## 9. Version-Control Evidence

The implementation preservation action has succeeded. Sprint 3/remediation and
the final Sprint 4 implementation are kept as separate, traceable remote refs.

**Branch:** `main`  
**Implementation commit:** `00100b57f38d2b4a54421493be83573058049223`  
**Commit message:** `Complete Sprint 3 workflow and remediation checks`  
**Sprint 3/remediation branch:** `sprint-3-remediation`
**Final Sprint 4 commit:** `15103c68329000121418a38f279fa487db9c09d1`
**Final Sprint 4 commit message:** `Finalize Sprint 4 reliability and interface refinements`
**Push destination:** `https://github.com/Shist1145/StevenShi-Year12-Project`  
**Evidence publication commit:** the Git commit containing this file  
**GitHub screenshot path:** stored locally with the portfolio evidence  
**Project-board screenshot path:** `capture-output/iteration-4-2026-08-18/01-project-board-idea.png`

### Version-Control Reflection

> On 11 August I reviewed the ignored assessment folder and published only the
> Sprint evidence that was useful, reproducible, and safe for the public source
> repository. The implementation was already preserved by commit `00100b5`.
> Original assessment briefs, PowerPoint working copies, private tracking
> screenshots, databases, uploads, and server logs remained local. This made
> the Git history more useful without exposing the complete private assessment
> folder.

On 23 August, the final technical code was published as commit `15103c6` on
`main`. Commit `00100b5` was also exposed through the accurately named remote
branch `sprint-3-remediation`. The exact 31 July pre-remediation snapshot was
not given a fabricated branch because no separate Git commit for that boundary
was preserved.

## 10. Sprint 4 Review

Complete this only after Sprint 4 evidence exists.

### Review Prompts

- What did the student and staff trials reveal?
- Which feedback changed the outcome?
- What alternative was considered and why was the final option selected?
- What failed and how was it debugged?
- How did the final changes improve quality?
- Which implications were addressed?
- What limitation remains?

### Final Sprint 4 Review

> [NOT WRITTEN - COMPLETE AFTER THE SPRINT]
