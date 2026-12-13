# Code Generation Plan - Module 3a

## File: `finnacle_mcp_server/server.py`

Add the `get_my_expense_claims` tool after the `search_handbook` tool.

### Step 1: Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` class that extends `BaseModel` with no fields
- [x] This enforces that the tool accepts zero parameters

### Step 2: Create the tool function skeleton
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] Write the docstring describing what the tool returns, field formats (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input

### Step 3: Read and validate the asker
- [x] Read `asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Log to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] If `asker_id` is `None`, raise `ValueError("No asker_id in request metadata")`

### Step 4: Read the CSV file
- [x] Import `csv` and `Path` at the top of the file
- [x] Open `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Use `csv.DictReader` to read all rows into a list

### Step 5: Filter claims by employee
- [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`
- [x] This ensures an employee only sees their own claims

### Step 6: Sort by expense_date, newest first
- [x] Sort the filtered list by `expense_date` in descending order
- [x] Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

### Step 7: Convert amounts to numbers
- [x] For each claim, convert the `amount` field from string to int: `claim["amount"] = int(claim["amount"])`
- [x] This makes the JSON response have numeric amounts, not strings

### Step 8: Return as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to return the list
- [x] If the list is empty (no claims), this returns `"[]"` which is correct

### Step 9: Verify no print statements
- [x] Confirm all logging uses `logger.info()` or `logger.error()`, never `print()`
- [x] The MCP server uses stdout for protocol messages, so print would break the connection
