# Requirements - Module 3a: Employee Expense Claims Tool

## Goal

Add a tool that lets employees see their own expense claims through the AI desk. The tool reads from CSV data and enforces that an employee can only see their own claims, never someone else's.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns a JSON list of expense claims where `employee_id` matches the asker. If the employee has no claims, return an empty list `[]`.

**Test:** Call the tool as E017; it returns only EXP-0033 (E017's one claim).

### FR2: Sort by expense date, newest first
Claims are ordered by `expense_date` descending, so the most recent expense appears first in the list.

**Test:** Call the tool as E012; it returns EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### FR3: Return all claim fields
Each claim in the JSON list includes these fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**Test:** Check that E017's claim has all eight fields with correct values (for example, `expense_date` is `"2026-12-07"` and `amount` is `4200`).

### FR4: Accept no input parameters
The tool has zero input parameters. A Pydantic model with no fields enforces this, so the AI model has no way to specify which employee's data to retrieve.

**Test:** Inspect the tool's `inputSchema` through MCP; it has no properties.

### FR5: Read asker from request metadata
The tool reads `asker_id` from `ctx.request_context.meta.asker_id`. This value comes from the desk's runtime (set in `mcp_runtime.py`), never from the AI model.

**Test:** Call the tool with no `asker_id` in the metadata; it raises an error mentioning "asker".

### FR6: Handle unknown employees gracefully
If the asker_id doesn't exist in `employees.csv` or has no claims, return an empty list `[]`.

**Test:** Call the tool as E999 (not in the employee file); it returns `[]`.

## Guardrails (what must never happen)

### GR1: Never expose another employee's claims
The tool must never return a claim where `employee_id` differs from the `asker_id` in the request metadata. This is enforced by filtering the CSV rows before returning them.

**How code enforces it:** The tool reads `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` and only returns rows where `row["employee_id"] == asker_id`.

**Test:** Call the tool as E017; confirm the result contains no claim with `employee_id` other than E017.

### GR2: Never let the model choose the employee
The tool's input schema must have no parameters. This prevents the AI model from requesting another employee's data, even if the user asks for it in natural language.

**How code enforces it:** A Pydantic model with no fields validates the input. FastMCP generates the JSON schema from this model.

**Test:** Inspect the tool's schema; `properties` is empty or absent.

### GR3: Never proceed without an asker
If `asker_id` is missing from the request metadata, the tool must raise an error immediately. This catches configuration bugs where the runtime fails to pass who is asking.

**How code enforces it:** After reading `asker_id` with `getattr()`, check if it's `None` and raise `ValueError("No asker_id in request metadata")`.

**Test:** Call the tool with empty metadata; it raises an error with "asker" in the message.

## How Requirements Will Be Tested

1. **Unit tests** in `tests/test_module3a.py` (locked, already written) cover all functional requirements and guardrails.

2. **Manual tool checks** with `uv run tools_check.py --as <employee_id>` verify that:
   - E017 sees only EXP-0033
   - E012 sees only their two claims (EXP-0031, EXP-0027) in correct order
   - E999 (unknown) gets an empty list

3. **System check** `uv run check.py` confirms the whole desk still works (the tool doesn't break existing features).
