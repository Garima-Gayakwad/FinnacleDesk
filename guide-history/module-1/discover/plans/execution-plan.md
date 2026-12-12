# Execution Plan - Module 1

## Files to modify

### 1. `gemini_client.py`
**Change:** Fill in the body of `call_gemini()` function (currently raises `NotImplementedError`)

**What will be added:**
- Timing logic to measure total duration
- Inner helper function decorated with `@retry` for the API call with retry logic
- Gemini API client initialization
- Call to `generate_content()` with correct parameters
- Token count extraction from response
- Error handling to raise `GeminiAPIError` after retry exhaustion
- Return dictionary with `reply`, `usage_metadata`, and `duration`

**Why this file:** This is the only file specified in the task. The function signature, imports, constants, and `@traceable` decorator are already in place.

## Files that will NOT change

The following files are locked per the module requirements:
- `handler.py` - message handling logic (already complete)
- `main.py` - FastAPI server (already complete)
- `ask.py` - CLI tool (already complete)
- `check.py` - validation script (already complete)
- `ui/` - frontend files (already complete)
- `tests/test_module1.py` - locked test file (do not modify)
- `pyproject.toml` - dependencies are already correct

## Tests to run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module1.py`

**What it tests:**
- Returns the answer text
- Returns real token counts (not invented)
- Sends correct parameters to Gemini
- Measures call duration
- Retries on failure
- Gives up after 3 attempts

**Expected:** All tests pass except the `@pytest.mark.live` test (which is skipped without `RUN_LIVE=1`)

### 2. CLI integration test
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**What it tests:**
- End-to-end flow through handler to Gemini and back
- Real API call with actual key
- Token counts appear in usage output

**Expected:** JSON output with `reply` text and `usage` showing `input_tokens`, `output_tokens`, `total_tokens` all > 0

### 3. Full system check
**Command:** `uv run check.py`

**What it tests:**
- Environment settings loaded
- Chat page serves
- Employees endpoint works
- Chat endpoint returns reply, steps, usage
- Gemini API responds
- LangSmith tracing configured
- Handler function returns reply

**Expected:** All 7 checks pass

## Work breakdown

This is a single unit of work:
1. Implement `call_gemini()` function body in `gemini_client.py`
2. Run all three test commands
3. Fix any issues revealed by tests

## What we will NOT do

- Modify the `@traceable` decorator or its parameters
- Change library versions in `pyproject.toml`
- Add conversation history handling (Module 3)
- Add image support (Module 2)
- Create custom logging beyond what exists
- Modify any of the given files listed above
- Add additional test files (tests are sufficient)
