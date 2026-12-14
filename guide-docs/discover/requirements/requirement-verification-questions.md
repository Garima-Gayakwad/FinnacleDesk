# Requirement verification questions for Module 5

Before writing the requirements, I need to clarify a few edge cases and design decisions. Please fill in [Answer]: under each question.

---

## Question 1: Token validation - claim ID format
When validating a token in `check_token()`, should the function enforce that the claim_id part looks like "EXP-" followed by digits (the pattern used in the codebase), or should it accept any non-empty string as a claim_id?

A. Only accept "EXP-" followed by digits (strict validation)  
B. Accept any claim_id that doesn't contain a dot (permissive)  
C. Accept any non-empty string as claim_id  
D. Other (please describe)

**Recommended:** A - The test file and docstring mention "claim IDs look like EXP-0035", suggesting strict validation.

[Answer]: A. Only accept "EXP-" followed by digits (strict validation) 

---

## Question 2: Token validation - expiry timestamp bounds
When checking if the expiry is "digits", what range should be accepted?

A. Any positive integer (1 to unlimited digits)  
B. 1 to 12 digits (matches realistic Unix timestamps: year 1970 to ~year 5138)  
C. Exactly 10 digits (matches current-era Unix timestamps)  
D. Other (please describe)

**Recommended:** B - The token pattern in approvals.py shows `\d{1,12}`, and test uses 1_800_000_000 (10 digits).

[Answer]: B. 1 to 12 digits (matches realistic Unix timestamps: year 1970 to ~year 5138) 

---

## Question 3: Expired link boundary condition
The docstring says "now is at or after the expiry" means expired. This means a link expires exactly at its expiry timestamp, not one second after. Should I confirm this interpretation?

A. Yes, `now >= expires_at` means expired (expires at the exact second)  
B. No, `now > expires_at` means expired (expires one second after)  
C. Other (please describe)

**Recommended:** A - The test `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"` confirms that now == expiry is expired.

[Answer]: A. Yes, `now >= expires_at` means expired (expires at the exact second)

---

## Question 4: Token validation order
When checking a token, what order should the checks be done in?

A. Form first (parse and validate structure), then signature, then expiry  
B. Signature first (cheapest to fail fast on garbage), then form, then expiry  
C. Expiry first (time-based rejection), then form, then signature  
D. Other (please describe)

**Recommended:** A - Parse the form first so we can extract the parts needed for signature checking, verify the signature matches, then check expiry. This gives clear error categories.

[Answer]: A. Form first (parse and validate structure), then signature, then expiry

---

## Question 5: record_decision behavior on non-existent claim
If `record_decision()` is called with a claim_id that doesn't exist in the database, should it:

A. Return False (same as "already decided")  
B. Raise an exception  
C. Return False and let the caller handle it (the UPDATE affects 0 rows)  
D. Other (please describe)

**Recommended:** C - The WHERE clause won't match, rowcount will be 0, return False. The function's contract is "return True if first", so False for any non-match is correct.

[Answer]: C. Return False and let the caller handle it (the UPDATE affects 0 rows)

---

## Question 6: Assumptions about the given code
I'm assuming:
- `approvals.py` correctly generates and stores the expiry timestamps
- The secret key is never empty (approvals._load_key() creates a 32-byte key)
- The database connection passed to `record_decision()` is open and has foreign keys enabled
- The claims table structure matches what Module 4 built

Should I proceed with these assumptions?

A. Yes, proceed with these assumptions  
B. No, please describe what needs verification  

**Recommended:** A

[Answer]: A. Yes, proceed with these assumptions 

---

**Assumptions I'm making:**
1. The token format is strictly `claim_id.decision.expiry.signature` (four parts separated by three dots)
2. The decision must be exactly "approve" or "reject" (lowercase)
3. The signature is always lowercase hexadecimal
4. `hmac.compare_digest()` safely handles string comparison for hex signatures
5. Empty or whitespace-only tokens should return ("invalid", "", "")
6. The function signatures and return types in links.py are final and correct
