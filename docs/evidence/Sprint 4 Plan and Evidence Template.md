# Sprint 4 Plan and Evidence Template

Status on 11 August 2026: **IN PROGRESS - VERSION CONTROL RECONCILED; HUMAN
AND DEVICE EVIDENCE STILL OUTSTANDING**  
Sprint start date shown in the portfolio: 10 August 2026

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

Use real end-user and device evidence to refine the repaired outcome, complete
the version-control history, update the repaired PowerPoint with only real
Sprint 4 evidence, and rerun final program and slide quality assurance.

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
- a repaired 53-slide PowerPoint copy with corrected sprint history, final
  evaluation, honest Sprint 4 placeholders, and source notes; and
- passing overflow, template-fidelity, empty-placeholder, stale-text, and
  slide-by-slide visual checks for that repaired copy.

Remaining process and evidence limitations:

- no current student end-user trial;
- no current staff end-user trial;
- no recorded test on another browser or physical device;
- real Sprint 4 evidence has not yet been inserted into the repaired
  PowerPoint; and
- presentation QA must be rerun if later Sprint 4 evidence changes the deck.

## 4. Proposed Backlog

| ID | Task | Reason | Status | Evidence link or note |
|---|---|---|---|---|
| S4B01 | Conduct a current student trial | Confirm submission, reference handling, and tracking are understandable | NOT STARTED | |
| S4B02 | Conduct a current staff trial | Confirm report selection, filtering, status, and deletion are understandable | NOT STARTED | |
| S4B03 | Test another browser or physical device | Complete cross-platform evidence beyond programmatic viewport checks | NOT STARTED | |
| S4B04 | Apply evidence-based final interface refinements | Respond to actual Sprint 4 trial results | NOT STARTED | |
| S4B05 | Reconcile, commit, and push the working tree | Preserve the Sprint 3/remediation/final transition | COMPLETED | Implementation commit `00100b5`; curated Sprint evidence published on 11 August 2026 |
| S4B06 | Update the repaired PowerPoint with real Sprint 4 evidence | Add only dated feedback, tests, refinements, and Git evidence that actually occur | NOT STARTED | Current repaired copy already passes pre-Sprint QA |
| S4B07 | Rerun final clean-start, regression, and slide QA | Confirm the final post-Sprint outcome and portfolio are complete | NOT STARTED | |

## 5. Planned Tests

Actual results must remain `NOT RUN` until the Sprint 4 work is performed.

| ID | Test | Expected result | Actual result | Status | Evidence |
|---|---|---|---|---|---|
| S4T01 | Student end-user trial | User submits and tracks a report without assistance | NOT RUN | NOT RUN | |
| S4T02 | Staff end-user trial | User finds, understands, updates, and safely deletes a report without assistance | NOT RUN | NOT RUN | |
| S4T03 | Keyboard-only task trial | Student and teacher workflows can be completed without a mouse | NOT RUN | NOT RUN | |
| S4T04 | Another browser or physical device | Main workflow functions and remains readable | NOT RUN | NOT RUN | |
| S4T05 | Retest after user-driven change | The selected refinement solves the observed problem without regression | NOT RUN | NOT RUN | |
| S4T06 | Clean-folder startup | `START.bat` starts the intended server and opens both pages | NOT RUN | NOT RUN | |
| S4T07 | Full saved regression suite | All Python and JavaScript checks pass | NOT RUN | NOT RUN | |
| S4T08 | Rerun PowerPoint overflow after Sprint 4 edits | No content is outside the slide canvas | NOT RUN | NOT RUN | Pre-Sprint repaired copy passed on 1 August |
| S4T09 | Rerun final slide visual inspection after Sprint 4 edits | No overlap, placeholder text, unreadable copy, or unsupported claim | NOT RUN | NOT RUN | Pre-Sprint repaired copy passed on 1 August |
| S4T10 | Final Git verification | Correct branch, clean intended state, commit hash, and remote push are verified | NOT RUN | NOT RUN | |

## 6. Implementation Log

Create one entry for every meaningful Sprint 4 change.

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

### Debugging Example 1

**Initial failure:**  
**Expected result:**  
**Actual result:**  
**Cause found:**  
**Code or design change:**  
**Retest result:**  
**Evidence:**

### Debugging Example 2

**Initial failure:**  
**Expected result:**  
**Actual result:**  
**Cause found:**  
**Code or design change:**  
**Retest result:**  
**Evidence:**

## 9. Version-Control Evidence

The implementation preservation action has succeeded. Later Sprint 4 code
changes must add their own commit evidence rather than replacing this record.

**Branch:** `main`  
**Implementation commit:** `00100b57f38d2b4a54421493be83573058049223`  
**Commit message:** `Complete Sprint 3 workflow and remediation checks`  
**Push destination:** `https://github.com/Shist1145/StevenShi-Year12-Project`  
**Evidence publication commit:** the Git commit containing this file  
**GitHub screenshot path:** stored locally with the portfolio evidence  
**Project-board screenshot path:** not yet recorded

### Version-Control Reflection

> On 11 August I reviewed the ignored assessment folder and published only the
> Sprint evidence that was useful, reproducible, and safe for the public source
> repository. The implementation was already preserved by commit `00100b5`.
> Original assessment briefs, PowerPoint working copies, private tracking
> screenshots, databases, uploads, and server logs remained local. This made
> the Git history more useful without exposing the complete private assessment
> folder.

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
