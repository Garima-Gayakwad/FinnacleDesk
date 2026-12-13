"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: lowercase, strip, collapse multiple spaces to one."""
    return re.sub(r'\s+', ' ', vendor.strip().lower())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Build the duplicate detection set
    earlier_vendor_dates = set()
    for earlier in earlier_claims:
        normalized = _normalize_vendor(earlier["vendor"])
        earlier_vendor_dates.add((normalized, earlier["expense_date"]))
    
    # Normalize the new claim's vendor for duplicate checking
    new_normalized_vendor = _normalize_vendor(claim["vendor"])
    new_expense_date = claim["expense_date"]
    
    checks = []
    
    # Step 3: FIN-001 meal limit check
    limit = rules["meal_limit"].get(claim["grade"])
    fin001_passed = (limit is not None) and (claim["amount"] <= limit)
    if limit is not None:
        checked_001 = f"₹{claim['amount']:,.2f} against limit ₹{limit:,.2f} for grade {claim['grade']}"
    else:
        checked_001 = f"grade {claim['grade'] or '(unknown)'}: no limit on record"
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_001,
        "passed": fin001_passed
    })
    
    # Step 4: FIN-003 deadline check
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    checked_003 = f"{age_days} days old (limit: {max_age} days)"
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within 30-day deadline",
        "checked": checked_003,
        "passed": fin003_passed
    })
    
    # Step 5: FIN-008 duplicate check
    is_duplicate = (new_normalized_vendor, new_expense_date) in earlier_vendor_dates
    fin008_passed = not is_duplicate
    checked_008 = f"{claim['vendor']} on {claim['expense_date']}"
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": checked_008,
        "passed": fin008_passed
    })
    
    # Step 6: Determine decision and decided_by
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed (over limit or no known limit)
        decision = "manager_review"
        decided_by = ""
    
    # Step 7: Return the result dict
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
