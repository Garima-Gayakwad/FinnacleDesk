# Module 5 Code Generation Plan

## Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for token format validation

## Step 2: Implement sign() function
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return hexdigest as lowercase string (`.hexdigest()` returns lowercase by default)
- [x] Verify it produces 64 hex characters

## Step 3: Implement make_token() function
- [x] Assemble the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`
- [x] Verify the token format has exactly three dots

## Step 4: Implement check_token() function - form validation
- [x] Handle empty or whitespace tokens: return `("invalid", "", "")`
- [x] Split token by dots: `parts = token.split(".")`
- [x] Check exactly 4 parts exist
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry is 1-12 digits using regex `^\d{1,12}$`
- [x] Validate signature is exactly 64 hex characters using regex `^[0-9a-f]{64}$`
- [x] If any validation fails, return `("invalid", "", "")`

## Step 5: Implement check_token() function - signature validation
- [x] Extract claim_id, decision, expiry, provided_signature from parts
- [x] Reconstruct payload: `f"{claim_id}.{decision}.{expiry}"`
- [x] Calculate expected signature: `expected = sign(payload, key)`
- [x] Compare using `hmac.compare_digest(provided_signature, expected)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 6: Implement check_token() function - expiry check
- [x] Convert expiry string to int: `expires_at = int(expiry)`
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If valid and not expired, return `("ok", claim_id, decision)`

## Step 7: Implement record_decision() function
- [x] Execute UPDATE with guarded WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, claim_id)`
- [x] Get the cursor result to check row count
- [x] Return `True` if `cursor.rowcount == 1` (first click)
- [x] Return `False` if `cursor.rowcount == 0` (already decided or doesn't exist)
- [x] Do NOT call `conn.commit()`

## Step 8: Run module 5 tests
- [x] Execute `uv run pytest tests/test_module5.py -v`
- [x] Verify all tests pass
- [x] Fix any failures

## Step 9: Run all tests
- [x] Execute `uv run pytest -v`
- [x] Verify all earlier module tests still pass
- [x] Fix any regressions

## Step 10: Run integration tests
- [x] Execute `uv run approvals.py list` to see waiting claims with links
- [x] Execute `uv run approvals.py decide "<approve_link>"` to record a decision
- [x] Execute the same command again to verify it prints "Decision already recorded"

## Step 11: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Fix any style or quality issues
- [x] Re-run until all checks pass
