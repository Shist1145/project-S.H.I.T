# Public Sprint Evidence

This folder contains the assessment evidence that is useful and safe to keep
with the source repository. It deliberately separates public, reproducible
Sprint evidence from private or bulky assessment working files.

## Version map

| Iteration | Source version | Evidence boundary |
|---|---|---|
| Sprint 1 | `f14bcca` | Original single-page prototype; tests were rerun retrospectively against the saved version. |
| Sprint 2 | `252dc4d` | Separate student/teacher pages and SQLite prototype; tests were rerun retrospectively against the saved version. |
| Sprint 3 | Pre-remediation working version verified on 31 July 2026 | The evidence pack defines this boundary; no separate Git commit for the exact pre-remediation snapshot was preserved. |
| Sprint 3 + remediation | `00100b5`; branch `sprint-3-remediation` | Sprint 3 workflow, student tracking, protected teacher features, accessibility repairs, and saved checks committed and pushed. |
| Sprint 4 | `15103c6` on `main` | The 18 August `25/25` and backend `27/27` results remain dated evidence. The final 23 August implementation passes `29/29`. Code publication is complete; Gate 0, student authorship, human/device trials and final student writing remain open. |

## Published evidence

- `Sprint 1 Evidence Pack.md` and `Sprint 1 Test Results.json`
- `Sprint 2 Evidence Pack.md` and `Sprint 2 Test Results.json`
- `Sprint 3 Evidence Pack.md` and `Sprint 3 Test Results.json`
- `1 August Remediation Evidence Pack.md`
- `1 August Remediation Test Results.json`
- `Sprint 4 Plan and Evidence Template.md`
- `RUN_21_CHECKS.bat` for the saved 19 Python and 2 JavaScript checks
- `RUN_ITERATION_4_CHECKS.bat` for the current 25 Python, 2 JavaScript syntax
  and 2 Iteration 4 behaviour checks
- `SHOW_403_EVIDENCE.bat` for a repeatable no-key teacher API request
- `SHOW_GIT_EVIDENCE.bat` for local commit and remote-branch verification
- GitHub commit `15103c6` for the final Sprint 4 technical implementation
- GitHub branch `sprint-3-remediation` for the preserved `00100b5` code state

## Evidence boundaries

- Sprint 1 and Sprint 2 results are retrospective verification, not tests
  claimed to have been run on the original Sprint dates.
- Sprint 3 and remediation tests used temporary databases and upload folders;
  the normal project database was not used as test evidence.
- Missing Sprint 2 feedback is recorded as missing and is not reconstructed.
- Sprint 4 planned work is not described as completed until dated evidence
  exists.
- Original assessment briefs, feedback forms, PowerPoint working copies,
  screenshots containing private tracking references, local databases,
  uploaded files, and server logs remain local and are not published here.

## Local final-sprint working material - updated 18 August 2026

Begin with `START HERE - Final Human and Submission Gates - 18 August 2026.md`.
It is a dated local record of the state on 18 August, including the invalid
GitHub token observed then. Before the 23 August upload, GitHub authentication
for account `Shist1145` was rechecked successfully.

The local assessment folder contains the Iteration 4 working evidence pack and
the 76-slide `Steven Shi - 12TDG Portfolio_ Iteration 4 Technical Working
Reference - Final QA - 18 August 2026.pptx`. The deck records the verified
technical refinement, the dated Sprint 3 baseline, the Gate 0 dependency, the
lost-reference options, two debugging chains, the evidence map and remaining
completion gates.

The technical working reference was checked on 18 August 2026: all 76 slide
XML files were present; the template-fidelity check passed with zero issues;
the slide overflow check passed; no empty structural placeholders or default
prompt text remained; and the targeted outdated-current-claim scan returned
zero hits. At that 18 August checkpoint, the project regression checks passed
22/22 Python tests,
two JavaScript syntax checks and one Iteration 4 behaviour workflow: `25/25
PASS`.

These checks verify the reference artifact and current technical baseline. They
must not be used to claim that Gate 0 was approved or that the student-owned
Iteration 4 implementation, debugging, human/device trials, Sprint review or
final evaluation has been completed. The PowerPoint remains local. Publication
of the new Markdown working pack requires a separate student/teacher decision
and explicit review.

## Reliability refinement - 23 August 2026

The local `Reliability Refinement Evidence - 23 August 2026.md` records a later,
genuine technical cycle: isolated baseline probe, decision, bounded repair,
regression retest, and limitations. Its detailed assessment working record
remains local, while the implemented source and tests are published in commit
`15103c6`. It does not rewrite the dated 18 August `25/25` result as though the
later checks or repairs existed then.

The 23 August backend reliability checkpoint passed 24 Python checks, two
JavaScript syntax checks, and one Iteration 4 behaviour workflow: `27/27 PASS`.
The new Python
coverage includes empty first-run data, incomplete image containers, strict
request media types, invalid Unicode, SQLite report-ID limits, and tracking-
response minimisation. Temporary databases and upload folders were used; the
normal `data/reports.db` was not used as test evidence.

This is technical reliability evidence only. Commit/push evidence is now
preserved by `15103c6`; local portfolio insertion and QA were completed
separately. Human student/staff trials, another browser or physical device,
teacher approval, student authorship, and the student's final evaluation remain
separate gates.

## Final interface refinement - 23 August 2026

The local `Final Interface Refinement Evidence - 23 August 2026.md` records the
later page-level cycle. The baseline teacher page used a blocking native prompt;
the observed in-app browser did not support it, the script stopped, and the
launcher exposed the shared prototype passcode in the visible teacher URL.

The selected refinement uses a labelled in-page passcode form, retryable error
state, legacy URL cleanup, action announcements, and measurable 16 px / 44 px
student control conventions. A fresh page-level retest showed no console error,
the wrong-key path remained recoverable, a legacy key disappeared from the page
address, and the student controls measured at the intended size.

The current saved runner now displays 25 Python checks, two JavaScript syntax
checks, and two behaviour workflows: `29/29 PASS`. This later result does not
replace the backend cycle's dated `27/27` evidence. It remains automated and
page-level proof, not a human/device acceptance trial or production-security
claim. The corresponding source and runner are published in commit `15103c6`.

The public repository is therefore evidence of the source versions, bounded
testing, technical decisions, and honest limitations. It is not a dump of the
student's complete private assessment folder.
