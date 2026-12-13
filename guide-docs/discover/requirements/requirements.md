# Requirements — Module 4: Claim decision in code

**Goal:** Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or flag for manager review based on three finance rules applied to a confirmed expense claim. The function must be pure Python (no AI, no files, no database, no clock) so its decisions cannot be manipulated by prompt injection or external influence.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. The limits are in the `rules` dict: grade "1" allows ₹1,500, grade "2" allows ₹2,000, grade "3" allows ₹2,500. A claim at exactly the limit passes. A claim one rupee over goes to manager review. If the grade is empty or not in the rules dict, there's no known limit, so the claim goes to manager review (can't approve without a limit).

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Passes if amount ≤ limit and grade has a known limit.

### FR2: Check the 30-day deadline (FIN-003)
The expense must be at most 30 days old. An expense exactly 30 days ago passes; 31 days or older is refused. Calculate age by subtracting the expense date from today and checking the number of days.

**Test:** Parse `claim["expense_date"]` as a date, compute `(today - expense_date).days`, and check that it's ≤ 30.

### FR3: Check for duplicates (FIN-008)
Refuse if the employee has already filed a claim with the same vendor and expense date. Vendor matching ignores case and extra spaces: "Cafe  Aroma " (with trailing space and double internal space) matches "CAFE AROMA". Build a set of normalized (vendor, date) pairs once from `earlier_claims`, so each duplicate check is a single set lookup regardless of how many earlier claims exist.

**Test:** Normalize both the new claim's vendor and all earlier vendors by converting to lowercase, stripping leading/trailing spaces, and collapsing runs of internal spaces to single spaces. Check if `(normalized_vendor, expense_date)` is in the set of earlier (vendor, date) pairs.

### FR4: Return decision and audit trail
Return a dict with:
- `"decision"`: `"approved"`, `"refused"`, or `"manager_review"`
- `"decided_by"`: `"AUTO-001"` if approved, `"FIN-003"` if refused for deadline, `"FIN-008"` if refused for duplicate, or `""` if sent to manager review
- `"checks"`: a list of exactly three check dicts, one per rule, in order FIN-001, FIN-003, FIN-008

Each check dict has:
- `"rule_id"`: the rule identifier
- `"name"`: a short human-readable name for the check
- `"checked"`: a clear description of what was compared (e.g., "₹1,200 against limit ₹2,500 for grade 3")
- `"passed"`: `True` or `False`

All three checks run and appear in the result even if the claim is refused.

### FR5: Decision logic
Apply the three rules in order:
1. If FIN-008 fails (duplicate), refuse with `decided_by="FIN-008"`
2. Else if FIN-003 fails (past deadline), refuse with `decided_by="FIN-003"`
3. Else if all three checks pass, approve with `decided_by="AUTO-001"`
4. Else (FIN-001 failed or unknown grade), send to manager review with `decided_by=""`

The first refusal wins: a claim that is both a duplicate and past the deadline is refused with `decided_by="FIN-008"`.

## Guardrails

**G1: Pure function, no external dependencies**  
`decide_claim()` must not call an AI model, read files, access a database, or check the system clock. All inputs arrive as arguments. This makes the function impossible to manipulate via prompt injection, file tampering, or database changes during execution.  
**How enforced:** The function signature takes all needed data as arguments. No imports of database or AI libraries. Tests run with mock data, no real database connection.

**G2: Conservative on approval**  
Anything not clearly fine goes to manager review, never to automatic approval. Unknown grade, amount over limit, or any ambiguity means a person reviews it.  
**How enforced:** Approval (`decided_by="AUTO-001"`) requires all three checks to pass. Any failure of FIN-001 (including unknown grade) goes to manager review. Only FIN-003 and FIN-008 can refuse outright because those are clear violations (too old, duplicate).

**G3: Duplicate detection robust to whitespace and case**  
Vendors like "CAFE AROMA", "Cafe Aroma", "cafe  aroma", and "Cafe  Aroma " all match, so an employee can't bypass duplicate detection by adding spaces or changing capitalization.  
**How enforced:** Normalize vendors to lowercase, strip leading/trailing spaces, collapse internal space runs to one space before comparison. Use a set of (normalized_vendor, date) pairs for O(1) lookup.

**G4: Dates compared as dates, not strings**  
Comparing date strings like "2026-11-08" and "2026-12-09" as text would give wrong results. Must parse to `datetime.date` and do arithmetic.  
**How enforced:** Parse `expense_date` with `date.fromisoformat()`, compute `today - expense_date` to get a `timedelta`, and check `.days`.

## How requirements are tested

| Requirement | Test method |
|-------------|-------------|
| FR1: Meal limit | `test_exactly_at_the_meal_limit_passes` (at limit → approved), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (over → manager), `test_the_limit_depends_on_the_grade` (different grades), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade → manager) |
| FR2: Deadline | `test_thirty_days_old_passes` (exactly 30 → approved), `test_thirty_one_days_old_is_refused_by_fin_003` (31 → refused FIN-003) |
| FR3: Duplicates | `test_a_duplicate_is_refused_by_fin_008` (same vendor + date → refused FIN-008), `test_same_vendor_on_another_day_is_not_a_duplicate` (different date → approved) |
| FR4: Audit trail | `test_each_check_says_what_was_compared` (each check has non-empty "checked" and boolean "passed"), `test_a_claim_that_passes_all_three_rules_is_approved` (checks list has exactly three items with rule_ids FIN-001, FIN-003, FIN-008) |
| FR5: Decision logic | `test_a_claim_that_passes_all_three_rules_is_approved` (all pass → approved AUTO-001), `test_a_duplicate_wins_over_the_deadline` (both fail → refused FIN-008, first wins) |
| G1: Pure function | All tests pass with no database, no files, no AI key |
| G2: Conservative | `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_no_known_limit_for_the_grade_goes_to_the_manager` |
| G3: Robust duplicate | `test_a_duplicate_is_refused_by_fin_008` with vendor "Cafe  Aroma " (trailing space, double space) matching earlier "CAFE AROMA" |
| G4: Date arithmetic | `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003` with real date objects |

Additionally, the end-to-end test (`uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`) confirms the function integrates correctly with the rest of the system and returns "Approved automatically (AUTO-001)" for a valid receipt.
