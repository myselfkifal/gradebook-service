# Code Review: ranking.py

1. **Rule 1 (`top_student` with 0% mark)**: `top_student` starts with `highest = 0.0` and checks `percentage > highest`, so if the highest (or only) student has `0.0`, it never updates `best` and returns `""` instead of the student's name. Raise `ValueError` for an empty dict and use `max(marks, key=marks.__getitem__)` (or initialize from the first item).
2. **Rule 2 (empty class in `top_student` and `class_average`)**: An empty `marks` dict causes `top_student` to return `""` instead of raising `ValueError`, and causes `class_average` to raise `ZeroDivisionError` instead of `ValueError`. Check `if not marks: raise ValueError("marks cannot be empty")` at the start of both functions.
3. **Rule 3 (`honour_list` mutable default)**: `names: list[str] = []` creates one shared list at definition time. A second call without passing `names` keeps earlier names instead of starting a new list. Default to `names: list[str] | None = None` and create a fresh list inside the function when `names is None`.

## Ruff check result

Running `ruff check .` reported:
- `B006 Do not use mutable data structures for argument defaults` at `ranking.py:20:47` (found problem #3).
- It did **not** find the logic defects in `top_student` (Rule 1 & Rule 2) or `class_average` (Rule 2), which shows why human code review and edge-case tests are still needed.
