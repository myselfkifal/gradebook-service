# AI Usage

## What AI generated

Codex transcribed the starter report.py and tests/test_report.py from the Lab 07 manual, supplied setup instructions, ran the test suite and created the Task 1 commits. PDF line wrapping was adjusted to valid Python without changing the supplied behavior.

## What I checked

The automated project test run completed with 56 passed, including all four supplied report tests. The original variable names, grade thresholds, duplicate grading logic and report output were retained for the later refactoring tasks. No existing tests were changed. These checks were performed by Codex; student review is still to be completed.

## What I rejected and why

No AI suggestions have been rejected so far. Refactoring has been deferred until the later tasks so that this commit preserves the starter implementation.


### Task 2 assistance

Codex inspected build_report and generated the four-row code-smell table appended to NOTES.md, mapping each smell to the refactoring required by the manual. Existing lab notes were preserved. No production code or tests were changed in Task 2. Automated verification ran the full suite successfully with 56 passing tests. No generated suggestions have been rejected for this task; student review of the table is pending.

### Task 3 assistance

Codex renamed only Python variable identifiers in report.py: r to student, t to score, g to grade, m to mark, sum_all to total_score, avg to average, ag to average_grade and text to report. String contents, calculations, grade thresholds and control flow were preserved. The full suite passed with 56 tests; tests/test_report.py was unchanged. No suggestions were rejected for this task.

### Task 4 assistance

Codex extracted the existing mark-accumulation loop into weighted_score(marks), with parameter and return type hints. build_report now calls that helper. The arithmetic and order of accumulation were preserved. The full suite passed with 56 tests, and tests/test_report.py remained unchanged. No suggestions were rejected for this task.

### Task 5 assistance

Codex extracted the duplicate grading chains into letter_grade(score) and used it for both student scores and the class average. The unchanged thresholds are named GRADE_A = 85, GRADE_B = 70 and GRADE_C = 50. All 56 tests passed; tests/test_report.py remained unchanged. No suggestions were rejected for this task.

### Task 6 assistance

Codex replaced the student and class-average string concatenation with f-strings while preserving round(..., 1), spaces and newline characters. Final verification: 56 tests passed; ruff check . reported All checks passed; mypy report.py succeeded. git log for tests/test_report.py showed only its original addition in 194b6a5, and comparison against that commit showed no test changes. No suggestions were rejected for this task. The refactor branch is merged into main and both branches are published as the manual requires.

## Lab 08

### What AI generated

Codex read the Lab 08 manual, provided Task 1 instructions, verified the repository baseline and appended this AI usage entry. The existing legacy-seams branch was reused because it already pointed to the latest main commit, c5fe55a.

### What I checked

Codex fetched origin and verified that local main, origin/main and the starting legacy-seams branch all pointed to c5fe55a. The working tree was clean before this entry. The baseline command .\.venv\Scripts\python.exe -m pytest -q completed with 56 passed in 3.50 seconds. No service code, report code or tests were changed in Task 1. Student terminal verification can be recorded after it is performed.

### What I rejected and why

No AI suggestions have been rejected for Task 1. Recreating the branch was unnecessary because legacy-seams already existed at the correct baseline.

### Task 2 assistance

Codex inspected the existing HTTP fixture, send helper and report handler, then added test_report_lists_students_and_percentages_in_insertion_order. The test preserves the actual nested response and numeric values; the flat string-valued example in the manual does not match this repository. This difference was documented in NOTES.md instead of changing gradebook.py. The targeted test passed and the full suite passed with 57 tests. Changing the production response merely to match the manual example was rejected because characterisation must preserve current behavior.

### Task 3 assistance

Codex searched all pct calls in gradebook.py and tests and documented every call site and both service routes in NOTES.md. The routes were checked directly: neither calls pct in this repository. The analysis rejects adding percentage fields or replacing the numeric /report calculation with string-valued pct output because doing so would change the captured HTTP contract. No source or test behavior was changed in Task 3.

### Task 4 assistance

Codex added and ran the explicit-state test, observed its initial TypeError, updated pct and every existing test call, and removed the global patch from the property test. The formula, one-decimal rounding and no-marks string were preserved. Automated verification: 58 tests passed, including the unchanged HTTP characterisation test. No new HTTP response changes were introduced.

### Task 5 assistance

Codex added a test with independent deep-copied states and repeated interleaved percentage calls, including assertions that neither dictionary is mutated. Final automated checks passed: 59 tests, Ruff and mypy gradebook.py. report.py was verified unchanged. The response/rounding policy difference was documented rather than changed. The completed legacy-seams branch is merged into main and both branches are published as required by the manual.


## Lab 9

### What AI generated

AI assistance transcribed the supplied export module and tests and will implement the six lab tasks in separate green commits. PDF line wrapping and import spacing were adapted without changing behavior.

### What I checked

The latest main baseline passed 59 tests. The supplied export tests passed 3 tests and the full Task 1 suite passed 62 tests. These automated checks were performed by the assistant; student terminal checks are pending.

### What I rejected and why

No suggestions have been rejected so far. Unrequested classes and format behavior changes will be avoided to preserve the manual's output contract.


### Lab 9 Task 2

AI assistance implemented separate csv and json rendering responsibilities and ran the complete test suite successfully. The supplied three export tests were retained. No extra classes or unrequested formats were introduced. Student review and terminal verification can be recorded after they are performed.


### Lab 9 Task 3

AI assistance implemented select formatters through a strategy dictionary and ran the complete test suite successfully. The supplied three export tests were retained. No extra classes or unrequested formats were introduced. Student review and terminal verification can be recorded after they are performed.


### Lab 9 Task 4

AI assistance implemented add plain text format using insertions only and ran the complete test suite successfully. The supplied three export tests were retained. No extra classes or unrequested formats were introduced. Student review and terminal verification can be recorded after they are performed.


### Lab 9 Task 5

AI assistance implemented inject the file writer and test without files and ran the complete test suite successfully. The supplied three export tests were retained. No extra classes or unrequested formats were introduced. Student review and terminal verification can be recorded after they are performed.

### Lab 9 Task 6

AI assistance documented how Tasks 2-5 apply Single Responsibility, Open/Closed and Dependency Inversion, and explained why function strategies are sufficient without an abstract class hierarchy. Final checks: 65 tests passed; Ruff passed; mypy export.py tests succeeded in 13 source files. The three supplied tests were verified unchanged from their initial commit; subsequent tests were appended. The solid branch is merged into main and both branches are pushed as the manual requires. No reports or screenshots are uploaded.


## Lab 10

### What AI generated

AI assistance transcribed the supplied starter files (`result.py`, `tests/test_result.py`, `make_history.py`, `ranking.py`, `tests/test_ranking.py`) from the Lab 10 manual and helped execute each Git workflow step (small commits, merge conflict resolution, rebase, bisect, code review, and final checks).

### What I checked

Verified that the latest Lab 09 commits were preserved on `main`, and ran `pytest` before every commit. All new code and review findings are checked against the manual rules, plus `ruff check .` and `mypy`.

### What I rejected and why

No AI suggestions were rejected during setup. `make_history.py` is kept untracked and deleted after Task 4 as required, and no reports or screenshots are committed to GitHub.


## Lab 11

### What AI generated

AI assistance transcribed `lock.py` and the `pyproject.toml` project metadata from the Lab 11 manual, updated `.gitignore`, `.gitattributes`, `README.md`, and `NOTES.md`, and ran the build, lockfile, drift, wheel, and fresh-clone verification steps.

### What I checked

Verified that all Lab 10 commits were preserved on `main`, and ran `pytest`, `ruff check .`, and `mypy` across the project modules and tests.

### What I rejected and why

No AI suggestions were rejected. Build artifacts (`dist/`, `build/`, `*.egg-info/`), `.venv/`, reports, and screenshots are excluded from Git.


## Lab 12

### What AI generated

AI assistance created the GitHub Actions workflow `.github/workflows/ci.yml`, added the `ruff` and `mypy` quality gates, configured the Python 3.11/3.12/3.13 matrix and pip cache, added the CI status badge to `README.md`, and documented the Lab 12 checks and reflections in `NOTES.md`.

### What I checked

Ran `pytest`, `ruff check .`, and `mypy lock.py result.py attendance.py ranking.py export.py tests` locally before pushing each workflow change. Verified YAML indentation and pushed the branches to GitHub.

### What I rejected and why

No AI suggestions were rejected. Reports and screenshots remain local and are not committed to GitHub.
