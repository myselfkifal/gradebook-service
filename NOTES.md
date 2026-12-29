# Lab 04: Unit Testing with pytest and Test Doubles

## Task 8: Proving Tests Can Fail & Test Doubles Analysis

### Mutation Failure Output
When temporarily changing `/` to `*` in `gradebook.py` within `pct()`:
```
======================== 3 failed, 25 passed in 0.36s =========================
```

---

### Test Doubles Analysis Questions

1. **Which test uses a stub?**
   - `tests/test_add_mark.py` uses a **stub clock** (`stub_clock()`) that returns a fixed deterministic timestamp (`"2026-10-12 09:00:00"`) instead of invoking the real non-deterministic system clock.

2. **Which test uses a fake?**
   - `tests/test_add_mark.py` uses the `state` fixture (and `tests/test_pct.py` uses `loaded`) as a **fake gradebook**—a lightweight in-memory dictionary providing a working data store without hitting the disk.

3. **Which test uses a mock?**
   - `tests/test_add_mark.py` uses `unittest.mock.Mock()` for the `save` parameter to record and verify behavior (asserting `save` is called exactly once on valid marks and never called on bad marks).

4. **Why you did not mock pct()?**
   - `pct()` is pure domain logic whose calculation accuracy is what we are testing; mocking `pct()` would replace the actual formula with hardcoded behavior and test nothing of value.

5. **Why you did not mock the file in Task 5?**
   - Task 5 is designed to verify real disk storage behavior (file creation, JSON serialization, and corrupt JSON decoding); mocking file I/O can hide operating system quirks or syntax errors, whereas using `tmp_path` tests real files safely in an isolated temporary directory.

# Lab 05: Test-Driven Development and Boundary Cases

## Task 1: Baseline Test Coverage
- **Total coverage**: 50%
- **File with lowest coverage**: `gradebook.py` (36% coverage, 93 missing statements)

## Task 2: TDD Cycles for ensure_weight_fits

### Cycle 1 Failure Message:
`	ext
ModuleNotFoundError: No module named 'rules'
(ImportError while importing test module 'tests/test_rules.py')
`

### Cycle 2 Failure Message:
`	ext
FAILED tests/test_rules.py::test_weight_exceeds_100_raises_validation_error - Failed: DID NOT RAISE ValidationError
`

### Cycle 3 Status:
Cycle 3 (([60], 40)) did **not** fail first. Because sum([60]) + 40 equals exactly 100 and the rule > 100 already allowed an exact sum of 100, the test passed immediately, pinning down the upper boundary.

### Cycle 4 Failure Message:
`	ext
FAILED tests/test_rules.py::test_weight_floating_point_imprecision_fits - errors.ValidationError: Total assessment weight cannot exceed 100
`
(Caused by floating-point addition 9.3 + 27.3 + 33.7 + 29.7 producing 100.00000000000001 > 100; solved with tolerance 1e-9.)

## Task 5: Coverage Analysis and Quality Limitations
- **New Total Coverage after Task 4**: 53%
- **What coverage told us**: Code coverage told us exactly which statements and branches were executed during test execution.
- **What coverage could not tell us**: Coverage could not tell us whether any assertions were made or whether the program logic was actually correct, as shown by a test without assertions achieving near-complete line coverage of a mutated, broken pct() calculation.
- **Function in `gradebook.py` with no test at all**: `handle_get()` (and `main()`).

## Task 6: Boundary Value Analysis
- **Failing Boundary Test upon mutating > to >= in dd_mark**:
  `tests/test_boundaries.py::test_add_mark_score_boundaries_accepted[20.0]`
- **Failure Cause**: Mutating the operator to >= caused valid boundary score 20 on an assessment with total 20 to be rejected with `ValidationError: score is above total`, proving the boundary test catches off-by-one errors.

## Task 7: Property-Based Testing with Hypothesis
- **Hypothesis Counterexample**:
  `scores = [1, 20]` (produced `float('10.5') > 10.0`)
- **Defect Explanation**:
  When multiple marks are submitted for the same student and assessment, `add_mark` appends each mark instead of overwriting the previous one.
  Consequently, `pct()` aggregates multiple marks for the same assessment, causing the student's weighted percentage to exceed the assessment's maximum allocated weight.

## Task 8: Defect Fix, Verification & Final Coverage
- **Fix Description**: Updated `add_mark()` to remove any existing mark for the same student and assessment prior to adding the new mark, enforcing the single-mark-per-assessment rule.
- **Verification**:
  - Re-enabled property test `test_student_pct_never_exceeds_assessment_weight` (removed `xfail`); passed cleanly.
  - Added and passed `test_new_mark_replaces_old_mark_for_same_student_and_assessment`.
  - All 47 test cases in test suite passed in 3.83s.
- **Static Analysis Results**:
  - `ruff check .` -> All checks passed!
  - `mypy gradebook.py` -> Success: no issues found.
  - `mypy --strict errors.py models.py rules.py` -> Success: no issues found.
- **Final Total Coverage**: 54%


## Lab 06 Debugging and Regression Tests

| Bug | Cause | Fix | Test |
| --- | --- | --- | --- |
| A: Student URL with trailing slash | Student lookup included the trailing slash or query string in the ID | Remove query string and trailing slash before extracting the ID | test_student_is_found_with_url_variants: all three URLs return 200 |
| B: Failed assessment save leaves a trace | Assessment added to memory before save failed | Delete the new assessment on OSError, log a warning and re-raise | test_failed_save_leaves_no_trace |
| C: Invalid UTF-8 request returns 500 | UTF-8 decoding error escaped into the generic 500 handler | Convert UnicodeDecodeError to ValidationError in _read_json | test_body_that_is_not_utf8_is_a_bad_request expects 400 |

### Lab 06 Task 3 Bug A evidence

- Reproduced with the untracked `check_trailing_slash.py`: HTTP 404, exit code 1.
- The helper uses this project's `GradebookHandler` name instead of the manual's `Handler`.
- Started `git bisect` and marked HEAD (`1b31f32`) bad.
- Checked the suggested `HEAD~6` baseline (`e205531`) separately: it also returned HTTP 404 and exit code 1. Its original `path.split("/students/", 1)[1]` retains the trailing slash, just like `removeprefix`.
- Therefore the manual's assumed good baseline is not good in this project. No first bad commit was established; no failing commit was falsely marked good. `git bisect reset` restored `bug-hunt`. A later investigation found a genuinely good older baseline; see the completed bisection evidence below.
- Before the fix, HTTP regression tests: 2 failed, 1 passed (slash and query variants returned 404).
- Smallest fix: remove query text and trailing slash from the URL before extracting the student ID.
- After the fix: all 50 tests passed; trailing-slash helper returned HTTP 200 and exit code 0.

### Lab 06 Task 4 Bug B evidence

- Added `test_failed_save_leaves_no_trace` using `Assessment("A3", "Final", 10.0, 50.0)` and a save function raising `OSError("disk full")`.
- Before fixing: the test failed because A3 remained in the assessments dictionary.
- Inserted a temporary breakpoint immediately before save, ran pytest with `-s`, and inspected:
  - `p assessment.id` -> `'A3'`
  - `p list(state["assessments"])` -> `['A1', 'A2', 'A3']`
  - `c` continued execution and reproduced the failing assertion.
- Cause: in-memory state was changed before disk persistence, without rollback when persistence failed.
- Removed the breakpoint. The fix catches OSError, deletes the inserted assessment, logs the rollback warning and re-raises the original error.
- After the fix: all 51 tests passed.

### Lab 06 Task 5 Bug C evidence

- Created `bad.bin` with bytes `80 81 82` (hex).
- Sent it with curl.exe to the real GradebookHandler on a free local port: HTTP 500 with `{"error": "internal error"}`. Used a free port instead of 8000 to avoid interfering with other local services.
- Last traceback line: `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x80 in position 0: invalid start byte`.
- Added `test_body_that_is_not_utf8_is_a_bad_request` first: failed because status was 500 rather than 400.
- Cause: UTF-8 decoding failed before JSON parsing and reached the generic unexpected-error handler.
- Fix: catch UnicodeDecodeError inside _read_json and raise ValidationError with the original cause. Existing dispatch maps ValidationError to HTTP 400; existing JSON parsing already handles JSONDecodeError.
- After the fix: all 52 tests passed, including HTTP 400 for invalid UTF-8.

### Completed Bug A historical bisection

The suggested HEAD~6 baseline was bad, so bisection was completed in an isolated local clone with the same untracked helper (adapted to support both Handler and GradebookHandler).

- Verified good baseline: `bbef50b` (HTTP 200, helper exit 0).
- Bad endpoint before the fix: `1b31f32`.
- First bad commit: `c32641005457a190cde75e531c2b0116cec2db1a` — Task 6 & 7: Add error boundary, logging, fail fast port check and type hints.
- Last tested good predecessor: `b685097`.
- The defect predates Lab 06; the Task 2 removeprefix refactor did not introduce it.
- Ran git bisect reset after the investigation.

Bisection terminal evidence:

```text
$ git checkout --detach bbef50b
HEAD is now at bbef50b initial

$ D:\software-construction-lab\gradebook-service\.venv\Scripts\python.exe check_trailing_slash.py
GET /students/S1/ -> 200

$ git bisect start 1b31f32 bbef50b
Bisecting: 23 revisions left to test after this (roughly 5 steps)
[178b73e00f78a07baab1b2f190050436383d1fae] Task 1: Add pytest.ini with pythonpath and testpaths

$ git bisect run D:\software-construction-lab\gradebook-service\.venv\Scripts\python.exe check_trailing_slash.py
running 'D:\software-construction-lab\gradebook-service\.venv\Scripts\python.exe' 'check_trailing_slash.py'
127.0.0.1 - - [24/Nov/2026 13:44:13] "GET /students/S1/ HTTP/1.1" 404 -
GET /students/S1/ -> 404
Bisecting: 11 revisions left to test after this (roughly 4 steps)
[8252afb78e601dac94faddd8d9e37784e4de1508] final v2
running 'D:\software-construction-lab\gradebook-service\.venv\Scripts\python.exe' 'check_trailing_slash.py'
GET /students/S1/ -> 200
Bisecting: 5 revisions left to test after this (roughly 3 steps)
[d9784b72aca33f3737f2cd7cf49573c8c56f701c] Task 4: Add Student, Assessment, and Mark frozen dataclasses with validation
running 'D:\software-construction-lab\gradebook-service\.venv\Scripts\python.exe' 'check_trailing_slash.py'
GET /students/S1/ -> 200
Bisecting: 2 revisions left to test after this (roughly 2 steps)
[3aca196788f312d551430c3447986fe16f6008c3] Task 8: Add unit tests for models and parsers
running 'D:\software-construction-lab\gradebook-service\.venv\Scripts\python.exe' 'check_trailing_slash.py'
127.0.0.1 - - [24/Nov/2026 13:44:16] "GET /students/S1/ HTTP/1.1" 404 -
GET /students/S1/ -> 404
Bisecting: 0 revisions left to test after this (roughly 1 step)
[c32641005457a190cde75e531c2b0116cec2db1a] Task 6 & 7: Add error boundary, logging, fail fast port check and type hints
running 'D:\software-construction-lab\gradebook-service\.venv\Scripts\python.exe' 'check_trailing_slash.py'
127.0.0.1 - - [24/Nov/2026 13:44:17] "GET /students/S1/ HTTP/1.1" 404 -
GET /students/S1/ -> 404
Bisecting: 0 revisions left to test after this (roughly 0 steps)
[b685097d836979c32177270bdac6931b30c7efaa] Task 5: Add parse functions to models.py
running 'D:\software-construction-lab\gradebook-service\.venv\Scripts\python.exe' 'check_trailing_slash.py'
GET /students/S1/ -> 200
c32641005457a190cde75e531c2b0116cec2db1a is the first bad commit
commit c32641005457a190cde75e531c2b0116cec2db1a
Author: myselfkifal <myselfkifal@gmail.com>
Date:   Tue Oct 6 23:44:43 2026 +0500

    Task 6 & 7: Add error boundary, logging, fail fast port check and type hints

 gradebook.py | 315 ++++++++++++++++++++++++++++++++---------------------------
 1 file changed, 173 insertions(+), 142 deletions(-)
bisect found first bad commit

$ git bisect log
# bad: [1b31f328fa6d957b4c8946e09dbc09622da160dc] Lab 06 Task 2.6: Rename pct assessment variable
# good: [bbef50b5c75c3e56a412e99312340f9f99e59f7d] initial
git bisect start '1b31f32' 'bbef50b'
# bad: [178b73e00f78a07baab1b2f190050436383d1fae] Task 1: Add pytest.ini with pythonpath and testpaths
git bisect bad 178b73e00f78a07baab1b2f190050436383d1fae
# good: [8252afb78e601dac94faddd8d9e37784e4de1508] final v2
git bisect good 8252afb78e601dac94faddd8d9e37784e4de1508
# good: [d9784b72aca33f3737f2cd7cf49573c8c56f701c] Task 4: Add Student, Assessment, and Mark frozen dataclasses with validation
git bisect good d9784b72aca33f3737f2cd7cf49573c8c56f701c
# bad: [3aca196788f312d551430c3447986fe16f6008c3] Task 8: Add unit tests for models and parsers
git bisect bad 3aca196788f312d551430c3447986fe16f6008c3
# bad: [c32641005457a190cde75e531c2b0116cec2db1a] Task 6 & 7: Add error boundary, logging, fail fast port check and type hints
git bisect bad c32641005457a190cde75e531c2b0116cec2db1a
# good: [b685097d836979c32177270bdac6931b30c7efaa] Task 5: Add parse functions to models.py
git bisect good b685097d836979c32177270bdac6931b30c7efaa
# first bad commit: [c32641005457a190cde75e531c2b0116cec2db1a] Task 6 & 7: Add error boundary, logging, fail fast port check and type hints

$ git bisect reset
Previous HEAD position was b685097 Task 5: Add parse functions to models.py
HEAD is now at bbef50b initial

```

### Lab 06 Task 6 Final verification

- Deleted bad.bin and moved the helper to tools/check_trailing_slash.py; helper returned HTTP 200, exit 0.
- pytest: 52 passed.
- ruff check .: All checks passed!
- mypy gradebook.py: Success, no issues found.
- Lab reports and screenshots remain local and are not included in the lab commits.


## Lab 07 Code Smells and Refactoring

### Task 2 Code smell analysis

| Smell | Where | Refactoring |
| --- | --- | --- |
| Unclear names | build_report uses r, t, g, m, sum_all, avg, ag and text, whose roles require reading surrounding code. | Rename to student, score, grade, mark, total_score, average, average_grade and report. |
| Long function | build_report calculates weighted scores, assigns grades, formats student lines and computes the class average. | Extract weighted_score(marks) and letter_grade(score), leaving build_report to compose the report. |
| Duplicate code | The student score and class average use identical if/elif chains to select A, B, C or F. | Extract letter_grade(score) and call it in both places. |
| Magic numbers | Both grading chains contain the unexplained thresholds 85, 70 and 50. | Introduce GRADE_A = 85, GRADE_B = 70 and GRADE_C = 50 and use them in letter_grade. |

These are readability and maintenance issues, not changes to the report requirements. Preserve all current output and leave tests/test_report.py unchanged during refactoring.

## Lab 08 Legacy Code Characterisation and Seams

### Task 2 Observed HTTP contract

The GET /report characterisation test uses students inserted as S2/Bilal then S1/Ayesha, A1 with weight 10 and total 20, and an S2 mark of 15. Status is 200 and insertion order is preserved.

Actual response in this project:

```json
[{"student": {"id": "S2", "name": "Bilal"}, "percentage": 7.5}, {"student": {"id": "S1", "name": "Ayesha"}, "percentage": 0.0}]
```

Manual adaptation: the manual describes flat rows with string percentages "7.5" and "0". This implementation already returns nested student objects with numeric percentages. The test captures the actual existing contract rather than changing production code to match a different baseline. gradebook.py was not changed. Any public response format change must be considered separately from removing the global pct dependency.

Verification: the new characterisation test passed; the complete suite passed with 57 tests.

### Task 3 Dependency analysis

Command: `rg -n "pct\(" gradebook.py tests`

Observed callers before the signature change:

- tests/test_pct.py:24: test_pct_weighted_percentage calls gradebook.pct("S1"). The loaded fixture patches gradebook.STATE.
- tests/test_pct.py:30: test_mark_for_unknown_assessment_is_ignored calls gradebook.pct("S1"). The loaded fixture patches gradebook.STATE.
- tests/test_properties.py:27: test_student_pct_never_exceeds_assessment_weight calls gradebook.pct("S1") within patch.object(gradebook, "STATE", state).
- gradebook.py:48 is the function definition, not a caller.

| Caller | Hidden dependency | Change needed |
| --- | --- | --- |
| test_pct_weighted_percentage | pct reads gradebook.STATE; loaded fixture patches that global | Use plain state fixture and pct(state, "S1"); retain expected values |
| test_mark_for_unknown_assessment_is_ignored | pct reads patched global state | Use plain state fixture and pct(state, "S1") |
| test_student_pct_never_exceeds_assessment_weight | patch.object replaces module STATE for pct | Pass the test's local state directly and remove the patch |
| handle_get student detail route | Reads STATE directly; unlike the manual, does not call pct or include a percentage field | Preserve the current response; do not add a new field just to introduce a pct caller |
| handle_get /report route | Reads STATE and independently calculates numeric percentages; does not call pct | Preserve existing nested numeric response and two-decimal rounding; do not substitute the one-decimal string-valued pct result |

Repository difference: neither service route calls pct in this implementation. The route rows describe dependencies that actually exist, rather than inventing call sites. The standalone report.py module from Lab 07 is outside Lab 08 and will remain unchanged. The dependency seam to change is pct's marks and assessments input, supplied as an explicit state parameter.

### Task 4 Explicit percentage state

Added test_pct_accepts_explicit_state before changing pct. It failed with TypeError: pct() takes 1 positional argument but 2 were given. Updated the signature to pct(state: dict[str, Any], sid: str) and read marks and assessments from the supplied dictionary. Existing percentage tests now use the plain state fixture, with all expected values preserved. The property test passes local state directly; patch.object was removed. Neither service route called pct in this baseline, so their existing HTTP behavior was retained. report.py was unchanged. Full suite after the change: 58 passed.

### Task 5 Isolation and final verification

The isolation test creates two deep-copied states with the same student S1 and A1 assessment but different marks (15 versus 4). Repeated interleaved calls return "7.5" for the first and "2.0" for the second. Both state dictionaries remain identical to their snapshots after calculation.

Final checks: pytest -q: 59 passed; ruff check .: All checks passed; mypy gradebook.py: Success. The HTTP characterisation test continues to pass with the original nested student records, numeric percentages and insertion order. All actual pct callers now pass their local state explicitly; the property test no longer uses patch.object. The two production routes never called pct in this implementation and retain their existing calculations and response. report.py is unchanged from Lab 07.

Behaviour to consider separately: pct rounds to one decimal and returns strings, while GET /report rounds to two decimals and returns numeric values. Unifying this policy would be a separate behavior/API change and was deliberately excluded from the dependency refactor.


## Lab 09 SOLID Principles in Python

### Task 2 Responsibilities

export_report has four jobs: (1) select and validate the requested format, (2) build CSV text, (3) build JSON text, and (4) write the text to a file. CSV and JSON rendering are extracted first; format selection and file writing are separated in later tasks.

### Task 4 Test first

test_text_export failed with ValueError: unknown format: text before implementation. The formatter and dictionary entry were then added using insertions only.

### Task 6 Principles and stopping point

- Task 2: Single Responsibility separates CSV and JSON rendering from orchestration.
- Task 3: Open/Closed uses a dictionary of formatter functions instead of editing a conditional chain.
- Task 4: Open/Closed extends behavior by adding to_text and one registry entry. git diff --numstat export.py showed zero deletions before the commit.
- Task 5: Dependency Inversion accepts a writer parameter. A fake writer records calls without touching files, while write_file remains the default for existing callers.

An abstract Formatter class and one subclass per format would add ceremony without shared state or a real inheritance requirement. Every formatter already has the same callable shape; a dictionary of functions is sufficient. Liskov Substitution means replacement formatters/writers must keep their promised contracts; Interface Segregation means accepting the small callable needed instead of a larger interface.

The three supplied tests were preserved exactly after initial transcription, and only new tests were appended. The output contract remains unchanged; CSV quoting improvements and unrequested formats are outside this lab.

### Task 6 Final verification

- Full suite: 65 tests passed after Task 5; the supplied export tests still pass alongside text-format and fake-writer tests.
- ruff check .: All checks passed.
- mypy export.py tests: Success, no issues found in 13 source files.
- No report documents or screenshots are included in these commits.


# Lab 10 notes

## Task 4: Bisect result

- First bad commit: `2daf85551f186729196f95393c1ca78741451c03` (`Tidy can_sit_exam`)
- Cause: Changed `percent >= MINIMUM` to `percent > MINIMUM`, so `can_sit_exam(75)` returned `False`.

## Task 6: Reflections

### (a) How is merge different from rebase?

A merge combines two branches by keeping both lines of history and adding a merge commit where they join. A rebase replays your branch's commits on top of the latest `main`, creating a straight linear history with new commit hashes.

### (b) Why must you not rebase pushed commits?

Rebasing rewrites history and creates brand-new commit hashes. If other people already pulled the old commits, rebasing those shared commits causes their history to diverge from yours, leading to confusing duplicate commits and merge problems.

### (c) Why did the given test of `ranking.py` pass although the code had problems?

The starter test only checked one normal case (`{"Ayesha": 84.0, "Bilal": 40.0}` and a single call to `honour_list("Ayesha")`). It never tested a `0.0` top mark, an empty dictionary, or a second call to `honour_list`, so all three defects stayed hidden until code review and edge-case tests exposed them.


# Lab 11 notes

## Task 1: Baseline environment
- Python version: `Python 3.12.10`
- pytest version: `9.1.1`
- Why a classmate installing `pytest` next month could get a different version: Because `pip install pytest` without a pin always installs the newest compatible release available on PyPI at that time, so newer versions (with changed behavior, warnings, or sub-dependencies) can be installed on another machine.

## Task 3: Locked dependencies
- Four packages requested in `[project.optional-dependencies] dev`: `pytest`, `ruff`, `mypy`, `build`.
- Two transitive packages in `requirements.txt` that were not requested directly: `pluggy==1.6.0` and `iniconfig==2.3.0` (installed automatically as dependencies of `pytest`).

## Task 4: Drift test
After running `pip install pytest==8.0.0` and `python lock.py`, `git diff requirements.txt` showed:
```diff
-pytest==9.1.1
+pytest==8.0.0
```
Restored with `git checkout requirements.txt`, `pip install -r requirements.txt`, and `python lock.py`; `git diff requirements.txt` printed nothing again.

## Task 5: Wheel packaging
- Built `dist\gradebook_service-0.1.0-py3-none-any.whl` and `dist\gradebook_service-0.1.0.tar.gz`.
- Files **inside** the wheel: `attendance.py`, `errors.py`, `export.py`, `gradebook.py`, `models.py`, `ranking.py`, `report.py`, `result.py`, `rules.py`, plus `gradebook_service-0.1.0.dist-info/` (`METADATA`, `WHEEL`, `top_level.txt`, `RECORD`).
- Project files **not** inside the wheel: `tests/`, `lock.py`, `requirements.txt`, `README.md`, `NOTES.md`, `REVIEW.md`, `AI-USAGE.md`, `pytest.ini`, and local reports/screenshots.
- Installed the wheel in a clean `..\wheel-test` virtual environment; running `import result; print(result.letter(70))` printed `B`.

## Task 6: Reflections

### (a) Range or pin — when do you use each?
Use a **version range** (like `pytest>=8`) in `pyproject.toml` to declare what compatible versions your project accepts. Use an **exact pin** (like `pytest==9.1.1`) in `requirements.txt` to lock the exact versions of every package (including transitive dependencies) so everyone gets the same environment.

### (b) Why is `requirements.txt` committed but `.venv` is not?
`requirements.txt` is a tiny text file that lets anyone rebuild the exact environment on any OS, and changes show clearly in `git diff`. `.venv` is a large, machine-specific folder of binaries and installed packages that can always be recreated from `requirements.txt`.

### (c) Why test the setup steps on a fresh copy?
Your existing machine already has cached packages, old files, or global tools that can hide missing steps. Testing on a fresh clone proves a new teammate or server can actually follow `README.md` from scratch and pass `pytest`.


# Lab 12 notes

## Task 1: First CI workflow
- Workflow file: `.github/workflows/ci.yml` (runs on `push` and `pull_request` on `ubuntu-latest` with Python `3.12`).
- Run name: `CI` (pushed on branch `ci`, commit `a0e4c33`).

## Task 3: Red build on `bad`
- Failed step: `ruff check .`
- Error line: `F401 [*] os imported but unused --> result.py:1:8`
- Earlier steps that passed: `actions/checkout@v4`, `actions/setup-python@v5`, `pip install -r requirements.txt`, `pip install -e . --no-deps`, and `python -m pytest`.
- Why the job is red anyway: Because `ruff check .` is a quality gate; any step returning a non-zero exit code stops the job and marks the whole run failed.
- Fixed in commit `2ff18b7` by removing the unused `import os` from `result.py`.

## Task 6: Reflections

### (a) What is a quality gate?
A quality gate is an automated check (such as `pytest`, `ruff check .`, or `mypy`) that must pass before code can be merged. If any gate fails (turns red), the workflow stops and signals "do not merge."

### (b) What can a matrix find that one Python version cannot?
A matrix runs the same tests and checks across multiple Python versions (`3.11`, `3.12`, `3.13`). It catches syntax differences, deprecated or removed standard-library features, and package compatibility issues that only fail on one specific Python version.

### (c) Why protect `main`?
Branch protection prevents direct pushes and blocks merging a pull request while checks are red. It ensures `main` stays green and verified even if someone forgets to run tests locally.
