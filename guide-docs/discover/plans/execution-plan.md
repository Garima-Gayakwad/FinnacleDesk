# Module 5 Execution Plan

## Files to change

### `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()` - HMAC-SHA256 signature generation
- `make_token()` - Token assembly
- `check_token()` - Token validation (form, signature, expiry)
- `record_decision()` - Atomic first-click database update

**Order:** Implement in dependency order: `sign()` first (used by `make_token()`), then `make_token()` (used by tests), then `check_token()` (validates tokens), finally `record_decision()` (database operation).

## Tests to run

1. `uv run pytest tests/test_module5.py -v` - Run the locked module 5 tests
2. `uv run pytest -v` - Verify all earlier module tests still pass
3. `uv run approvals.py list` - Integration test: view waiting claims with links
4. `uv run approvals.py decide "<link>"` - Integration test: record a decision
5. `uv run check.py` - Code quality and style checks

## What will NOT be done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given and locked)
- No changes to the database schema or claims table structure
- No changes to the token format (it's specified in the docstrings)
- No new web pages or API endpoints (Module 5 scope is the four functions only)
- No logging or printing of the secret key
- No additional test files (the locked tests are sufficient; extra tests could be added if needed but aren't planned)
