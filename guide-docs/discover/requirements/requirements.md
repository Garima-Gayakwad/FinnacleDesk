# Module 5 Requirements: Signed Approval Links

## Goal
Give the manager cryptographically secure Approve and Reject links that cannot be forged, and ensure only the first decision is recorded even if multiple clicks happen at the same moment.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` creates a signature for a payload string using HMAC-SHA256 with the given key. The signature is returned as 64 lowercase hexadecimal characters.

**Test:** Sign "EXP-0035.approve.1800172800" with a 32-byte key; verify the output is 64 hex characters and matches the expected hash.

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature` where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** Create a token for claim EXP-0035, decision "approve", expiry 1800172800; verify it starts with "EXP-0035.approve." and has exactly three dots.

### FR3: Token validation - form and signature
`check_token(token, key, now)` validates that a token has the correct structure and an authentic signature. A valid token has four parts separated by three dots: claim_id (EXP- followed by digits), decision ("approve" or "reject"), expiry (1-12 digits), and signature (64 hex characters). The signature must match the HMAC-SHA256 of the first three parts. Signatures are compared using `hmac.compare_digest()` to prevent timing attacks.

**Test:** A well-formed token with the right signature returns ("ok", claim_id, decision). Changing any character in the token, using a different key, or providing a malformed token returns ("invalid", "", "").

### FR4: Token validation - expiry
`check_token()` returns ("expired", claim_id, decision) when the current time (now) is at or after the token's expiry timestamp. An expired token reveals its claim_id and decision but is rejected for action.

**Test:** A token with expiry equal to now, or less than now, returns "expired". A token with expiry greater than now returns "ok" (if signature is valid).

### FR5: First-decision-wins recording
`record_decision(conn, claim_id, new_status)` records the manager's decision by updating the claim's status and decided_by fields, but only if the claim's current status is "manager_review". The function uses one UPDATE statement with a WHERE clause that includes both `claim_id = ?` and `status = 'manager_review'`. The UPDATE's row count determines the return value: 1 (True) means this was the first decision; 0 (False) means the claim was already decided or doesn't exist. The function does not commit.

**Test:** First call with status "manager_review" updates the row and returns True. Second call returns False and changes nothing. A claim not in "manager_review" status is never updated.

## Guardrails

### G1: Timing-safe signature comparison
Signatures are compared using `hmac.compare_digest()`, never with `==` or `!=`. This prevents timing attacks where an attacker measures how long comparison takes to guess the signature byte-by-byte.

**Enforcement:** Code uses `hmac.compare_digest()` in `check_token()` for all signature comparisons.

### G2: Atomic first-click protection
The database UPDATE in `record_decision()` includes the status check in its WHERE clause, ensuring that two simultaneous clicks cannot both pass. This is atomic: the database engine ensures only one UPDATE succeeds even under concurrent load.

**Enforcement:** One UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. No separate SELECT before the UPDATE.

### G3: Transaction boundary control
`record_decision()` does not commit the transaction. The caller (`approvals.py`) manages the transaction, allowing it to roll back if subsequent operations fail.

**Enforcement:** `record_decision()` contains no `conn.commit()` call.

### G4: Secret key confidentiality
The secret key in `data/approval.key` is never printed, logged, or committed to version control. Functions accept the key as a parameter and use it only for cryptographic operations.

**Enforcement:** No print or logging of the key; `data/approval.key` is in `.gitignore`; functions receive the key as bytes and pass it only to `hmac`.

## How requirements are tested

1. **Unit tests** (`tests/test_module5.py`): Each function is tested in isolation with known inputs and expected outputs.
2. **Integration test** (`uv run approvals.py`): Create a token, verify it, record a decision, and confirm the second attempt is refused.
3. **Linting** (`uv run check.py`): Code passes style and correctness checks.
4. **Key safety check**: Staged files are searched for key patterns; none should match.
