# Requirement verification questions — Module 4

Please answer each question by marking your choice (A, B, C, D, or Other) on the `[Answer]:` line.

---

## Q1: Duplicate detection scope
When checking for duplicates (FIN-008), should we compare the vendor and date against:

A. Only the employee's approved claims  
B. Only the employee's claims with status "approved" or "manager_review"  
C. All of the employee's claims regardless of status (approved, refused, manager_review)  
D. All claims in the system from any employee  

**Recommended:** C — the test shows `earlier_claims` contains all the employee's claims, and the docstring says "this employee's claims already on file" without filtering by status. A refused duplicate is still a duplicate.

[Answer]: C. All of the employee's claims regardless of status (approved, refused, manager_review)  

---

## Q2: Date comparison for the deadline
The 30-day deadline (FIN-003) says "30 days passes, 31 fails". If today is 2026-12-09 and the expense is 2026-11-09, that's exactly 30 days. Should we:

A. Use `(today - expense_date).days <= 30`  
B. Use `(today - expense_date).days < 31`  
C. Either A or B (they're the same)  
D. Use calendar month logic instead of counting days  

**Recommended:** C — both are the same and match the test (`test_thirty_days_old_passes` has expense 2026-11-09 with today 2026-12-09, which is 30 days).

[Answer]: C. Either A or B (they're the same) 

---

## Q3: Vendor normalization for duplicates
The docstring says vendors match "ignoring capitals and extra spaces" and gives the example "Cafe  Aroma" matching "CAFE AROMA". Should normalization:

A. Convert to lowercase and collapse multiple spaces to one, keeping leading/trailing spaces  
B. Convert to lowercase, strip leading/trailing spaces, and collapse internal runs of spaces to one  
C. Use the `normalise_vendor()` function already in `claims_store.py`  
D. Only lowercase, don't touch spaces  

**Recommended:** B — the test shows `claim(vendor="Cafe  Aroma ")` (with trailing space and double space) matching `"CAFE AROMA"`, so we need to strip and collapse. We can't call `claims_store.normalise_vendor()` because `decide_claim()` must stay pure (no imports from the database layer).

[Answer]: B. Convert to lowercase, strip leading/trailing spaces, and collapse internal runs of spaces to one  

---

## Q4: What to include in the "checked" field
Each check must record `"checked": "<what was compared>"`. For the meal limit check, should this be:

A. Just the amount: "₹1,200"  
B. The amount and limit: "₹1,200 against limit ₹2,500 for grade 3"  
C. The amount, limit, and whether it passed: "₹1,200 <= ₹2,500"  
D. Any clear description of what was compared  

**Recommended:** D — the test `test_each_check_says_what_was_compared` only checks that `check["checked"]` is truthy (not empty) and that `check["passed"]` is a boolean. The existing code in `claim_decision.py` shows examples like "₹1,200 against the limit of ₹2,000", so a clear comparison is enough.

[Answer]: D. Any clear description of what was compared  

---

## Q5: Order of refusal
If a claim is both a duplicate (FIN-008) and past the deadline (FIN-003), which decided_by should we return?

A. FIN-008 (duplicate wins)  
B. FIN-003 (deadline wins)  
C. Either, as long as decision is "refused"  
D. Both, returned as a list  

**Recommended:** A — the test `test_a_duplicate_wins_over_the_deadline` explicitly checks that `decided_by == "FIN-008"` when both rules fail. The docstring also says the three rules run "in this order" and to refuse with "FIN-008 if a duplicate, else FIN-003 if past the deadline", meaning the first refusal wins.

[Answer]: A. FIN-008 (duplicate wins)  

---

## Q6: Handling edge cases in the checks list
Should all three checks (FIN-001, FIN-003, FIN-008) always appear in the result, even when a claim is refused early?

A. Yes, run all three checks and report all results  
B. No, stop at the first refusal and only return checks up to that point  
C. Run all three but mark later checks as "not evaluated" if already refused  
D. Only return the checks that passed  

**Recommended:** A — the test `test_a_claim_that_passes_all_three_rules_is_approved` checks that `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, expecting exactly three checks. The docstring structure also expects all three checks in the result regardless of the decision.

[Answer]: B. No, stop at the first refusal and only return checks up to that point 

---

## Assumptions I am making

1. **Date strings are well-formed:** The `expense_date` field in the claim and in `earlier_claims` is always a valid ISO date string "YYYY-MM-DD" that can be parsed with `date.fromisoformat()`.

2. **Amount is numeric:** The `amount` field in the claim is always a number (int or float), not a string.

3. **Grade is a string:** The `grade` field is a string like "1", "2", "3", or "" (empty string for unknown), matching the keys in `rules["meal_limit"]`.

4. **Empty grade means no known limit:** When `grade` is an empty string or not in the meal_limit dict, we don't have a limit for that grade, so the claim goes to manager_review (can't approve without a known limit).

5. **Exactly three checks in order:** The result always contains exactly three checks in the order FIN-001, FIN-003, FIN-008, with each check having keys `rule_id`, `name`, `checked`, and `passed`.

Please review these questions and assumptions, then provide your answers.
