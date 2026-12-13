# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**What the tool does:**
1. Reads who is asking from `ctx.request_context.meta.asker_id`
2. Raises an error if no asker is found
3. Opens and reads `data/expense_claims.csv`
4. Filters rows where `employee_id` matches the asker
5. Sorts by `expense_date` descending (newest first)
6. Returns the claims as JSON

**New code needed:**
- An empty Pydantic input model (like `class GetMyExpenseClaimsInput(BaseModel)` with no fields)
- The `@mcp.tool()` decorated function
- CSV reading logic using Python's `csv.DictReader`
- Date-based sorting
- Logging to stderr for debugging

**Lines of code estimate:** About 30 lines

## Tests to Run

### 1. Locked unit tests
`uv run pytest tests/test_module3a.py` - These tests are already written and check:
- The tool exists
- An employee sees only their own claims
- Claims are sorted newest first
- Each claim has the right fields
- The tool accepts no inputs
- Calls without an asker fail
- Unknown employees get an empty list

### 2. Manual tool checks
- `uv run tools_check.py --as E017` - Should list only EXP-0033
- `uv run tools_check.py --as E012` - Should list EXP-0031 and EXP-0027 in that order
- `uv run tools_check.py --as E999` - Should return empty list

### 3. System health check
`uv run check.py` - Confirms the whole desk still works

## What I Will Not Do

1. **Not changing the chat page or handler** - Module 3b adds the agent that decides when to call this tool. Right now the chat page can't use it.

2. **Not adding validation** - The tool returns CSV data as-is. It doesn't check if dates are valid, amounts are positive, or status values are correct.

3. **Not changing employees.csv or expense_claims.csv** - These are given data files for testing.

4. **Not changing the locked test file** - `tests/test_module3a.py` is locked; any extra tests go in a new file.

5. **Not changing mcp_runtime.py** - It already correctly passes `asker_id` in the metadata.

6. **Not touching .env** - No new API keys or settings needed for this CSV-based tool.

## Summary

This is one unit of work: add one tool function to `server.py`. The tool reads a CSV file, filters by employee ID, sorts by date, and returns JSON. The critical security rule is that `asker_id` comes from the system (the metadata), never from the model's arguments.
