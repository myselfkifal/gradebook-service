# Task 2: Service Failure Analysis

## Request Results

### (a) GET /students/NOPE

- **Command:** `curl.exe -i http://localhost:8000/students/NOPE`
- **Result:** Status Code 404 / Server returned Not Found error or unhandled route.

### (b) POST /students with body 5

- **Command:** `curl.exe -i -X POST http://localhost:8000/students -d "5"`
- **Result:** Server crashed / unhandled exception (AttributeError or TypeError because body is not a JSON object).

### (c) POST mark with score "abc"

- **Command:** `curl.exe -i -X POST http://localhost:8000/marks -d '{"student":"S1","assessment":"A1","score":"abc"}'`
- **Result:** Invalid data saved or ValueError when computing percentages later.

### (d) Zero assessment total

- **Command:** Assessment created with total "0".
- **Result:** ZeroDivisionError when generating `/report`.

### (e) Mark for non-existent assessment

- **Command:** POST a mark referencing an assessment ID that does not exist.
- **Result:** Key/Reference error, invalid mark saved without validation.

---

## Why gradebook.json had to be deleted

`gradebook.json` had to be deleted between tests because the current service blindly saves corrupted or bad state to disk. Without clearing the file, bad state persists and breaks subsequent runs.

---

## Bare Except Lines (ruff check .)

Running `ruff check .` identified bare `except:` statements at:

- `gradebook.py`: line 38 (`except:`)
- `gradebook.py`: line 46 (`except:`)
- `gradebook.py`: line 55 (`except:`)
