# Code generation plan — Module 4

This plan implements `decide_claim()` in `claim_rules.py` with checkboxes for each step.

## Step 1: Create vendor normalization helper function
- [x] Add `_normalize_vendor(vendor: str) -> str` function at the top of `claim_rules.py` (before `decide_claim`)
- [x] Implementation: `vendor.strip().lower()` then use regex `re.sub(r'\s+', ' ', ...)` to collapse space runs to single space
- [x] Add `import re` at the top of the file for the regex operation

**Why:** Separating normalization into a helper keeps the main logic readable. The underscore prefix signals it's internal. We need regex to handle multiple consecutive spaces.

## Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set called `earlier_vendor_dates`
- [x] Loop through `earlier_claims` and add `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` tuples to the set
- [x] Store the normalized vendor and expense_date of the new claim for the duplicate check

**Why:** Building the set once at the start makes each duplicate check O(1). We normalize all vendors the same way so "Cafe Aroma", "CAFE AROMA", and "Cafe  Aroma " all become "cafe aroma" and match.

## Step 3: Implement FIN-001 meal limit check
- [x] Get the meal limit: `limit = rules["meal_limit"].get(claim["grade"])`
- [x] Determine if check passes: `passed = (limit is not None) and (claim["amount"] <= limit)`
- [x] Build the "checked" description showing amount, limit, and grade
- [x] Create check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "...", "passed": passed}`
- [x] Add to checks list

**Why:** Using `.get()` returns `None` for missing grades instead of raising KeyError. The check fails if either we don't know the limit OR the amount exceeds it. This conservative approach means unknown grades go to manager review.

## Step 4: Implement FIN-003 deadline check
- [x] Parse the expense date: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Check if within limit: `passed = age_days <= rules["max_age_days"]`
- [x] Build the "checked" description showing the age and the limit
- [x] Create check dict: `{"rule_id": "FIN-003", "name": "Within 30-day deadline", "checked": "...", "passed": passed}`
- [x] Add to checks list

**Why:** Converting to `date` objects lets us do real date arithmetic. The `.days` attribute of a `timedelta` gives us whole days. 30 days passes, 31 fails per the requirement.

## Step 5: Implement FIN-008 duplicate check
- [x] Check if `(normalized_vendor, expense_date)` is in the `earlier_vendor_dates` set
- [x] Set `passed = False` if found (is a duplicate), `True` if not found
- [x] Build the "checked" description mentioning the vendor and date
- [x] Create check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "...", "passed": passed}`
- [x] Add to checks list

**Why:** Set lookup is O(1) no matter how many earlier claims exist. We use the already-normalized vendor from step 2.

## Step 6: Determine decision and decided_by based on check results
- [x] Get the pass/fail status of each check from the checks list
- [x] If FIN-008 failed (duplicate): set `decision = "refused"`, `decided_by = "FIN-008"`
- [x] Else if FIN-003 failed (deadline): set `decision = "refused"`, `decided_by = "FIN-003"`
- [x] Else if all three checks passed: set `decision = "approved"`, `decided_by = "AUTO-001"`
- [x] Else (FIN-001 failed): set `decision = "manager_review"`, `decided_by = ""`

**Why:** The first refusal wins (duplicate before deadline). Only approve if all three pass. Anything else (over limit, no known limit) goes to a human. This matches the conservative guardrail.

## Step 7: Return the result dict
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`
- [x] Remove the `raise NotImplementedError` line

**Why:** This structure matches what the tests and `claim_decision.py` expect.

## Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and check all tests pass
- [x] If any test fails, read the failure message and fix the logic
- [x] Run `uv run pytest` to ensure earlier module tests still pass
- [x] Run `uv run check.py` to verify code quality

**Why:** Tests tell us if the implementation matches the requirements. Running the full suite ensures we didn't break anything. The check script catches style issues, type errors, and potential security problems.
