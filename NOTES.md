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
| A: Student URL with trailing slash | Pending | Pending | Pending |
| B: Failed assessment save leaves a trace | Pending | Pending | Pending |
| C: Invalid UTF-8 request returns 500 | Pending | Pending | Pending |
