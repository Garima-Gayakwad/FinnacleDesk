# Execution plan — Module 4

## What will change

**File to modify:**
- `claim_rules.py` — replace the `raise NotImplementedError` in `decide_claim()` with the implementation

**Files that stay as-is:**
- `tests/test_module4.py` — locked test file, do not modify
- `claim_decision.py` — given file that calls our function
- `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py` — given files
- All other existing project files

**Optional (if we want extra tests):**
- Could create `tests/test_module4_extra.py` for additional edge-case tests, but not required for this module

## Implementation order

### Step 1: Implement vendor normalization helper
Create a small helper function inside `claim_rules.py` to normalize vendor names: lowercase, strip leading/trailing spaces, collapse internal space runs to one space. This keeps the main logic clean and makes the duplicate-checking code easier to read.

### Step 2: Implement the three checks
Write the logic for each of the three rules:

1. **FIN-001 meal limit check:** Get the limit from `rules["meal_limit"].get(claim["grade"])`. If the grade has no limit, mark as failed. Otherwise compare `claim["amount"] <= limit`.

2. **FIN-003 deadline check:** Parse `claim["expense_date"]` as a date, compute `(today - expense_date).days`, check if ≤ 30.

3. **FIN-008 duplicate check:** Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims`, then check if the new claim's (normalized_vendor, expense_date) is in that set.

Each check creates a dict with `rule_id`, `name`, `checked`, and `passed`.

### Step 3: Determine the decision and decided_by
Based on which checks passed:
- If FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
- Else if FIN-003 failed (deadline): decision = "refused", decided_by = "FIN-003"
- Else if all three passed: decision = "approved", decided_by = "AUTO-001"
- Else (FIN-001 failed or no known limit): decision = "manager_review", decided_by = ""

Return the dict with decision, decided_by, and the three checks.

## Tests we will run

1. **Unit tests:** `uv run pytest tests/test_module4.py` — all 11 tests in the locked test file
2. **Full test suite:** `uv run pytest` — ensure we didn't break earlier modules
3. **End-to-end:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — should show "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` — linting, type checking, security checks

## What we will NOT do

- Not changing the locked test file `tests/test_module4.py`
- Not adding AI calls, file reads, database access, or system clock calls to `decide_claim()`
- Not modifying the given files (`claim_decision.py`, `claims_store.py`, etc.)
- Not adding extra features like claim history reporting, rule explanation text, or claim ID generation (those happen elsewhere in the system)
- Not creating configuration files for the rules (they come from the existing `data/rule_card.csv`)
- Not building a web UI or API endpoints (the existing handler already does that)

This is a focused implementation: one pure function with three checks and clear decision logic.
