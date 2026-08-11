# Public Sprint Evidence

This folder contains the assessment evidence that is useful and safe to keep
with the source repository. It deliberately separates public, reproducible
Sprint evidence from private or bulky assessment working files.

## Version map

| Iteration | Source version | Evidence boundary |
|---|---|---|
| Sprint 1 | `f14bcca` | Original single-page prototype; tests were rerun retrospectively against the saved version. |
| Sprint 2 | `252dc4d` | Separate student/teacher pages and SQLite prototype; tests were rerun retrospectively against the saved version. |
| Sprint 3 | Pre-remediation working version verified on 31 July 2026 | The Sprint 3 pack records the state before the later tracking and accessibility remediation. |
| Remediation/current implementation | `00100b5` | Sprint 3 workflow, student tracking, protected teacher features, accessibility repairs, and saved checks committed and pushed. |
| Sprint 4 | Started 10 August 2026 | The plan remains explicit about which human feedback and device evidence is still outstanding. |

## Published evidence

- `Sprint 1 Evidence Pack.md` and `Sprint 1 Test Results.json`
- `Sprint 2 Evidence Pack.md` and `Sprint 2 Test Results.json`
- `Sprint 3 Evidence Pack.md` and `Sprint 3 Test Results.json`
- `1 August Remediation Evidence Pack.md`
- `1 August Remediation Test Results.json`
- `Sprint 4 Plan and Evidence Template.md`
- `RUN_21_CHECKS.bat` for the saved 19 Python and 2 JavaScript checks
- `SHOW_403_EVIDENCE.bat` for a repeatable no-key teacher API request
- `SHOW_GIT_EVIDENCE.bat` for local commit and remote-branch verification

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

The public repository is therefore evidence of the source versions, bounded
testing, technical decisions, and honest limitations. It is not a dump of the
student's complete private assessment folder.
