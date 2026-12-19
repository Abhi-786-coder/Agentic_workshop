# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (ADD)
Add the `get_my_expense_claims` tool to the MCP server. This is the only application file that changes.

**What gets added:**
- An empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- A helper function `_load_expense_claims()` that reads and parses `data/expense_claims.csv` using Python's `csv.DictReader`
- The `@mcp.tool()` decorated function `get_my_expense_claims()` with:
  - A `ctx: Context` parameter to access the request metadata
  - Logic to read `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Validation that raises `ValueError` if `asker_id` is `None`
  - Filtering to keep only claims where `employee_id` matches the asker
  - Sorting by `expense_date` in descending order (newest first)
  - Return as JSON string with all CSV fields preserved

**Why here:** This is where the existing `search_handbook` tool lives. The pattern is established, and the module says this is the only file that should change.

## Tests to Write

No new test files needed. The module provides `tests/test_module3a.py` as a locked file with seven tests:
1. Tool exists in the server
2. Employee sees only their own claims
3. Claims come newest first
4. Each claim has the required fields
5. Tool takes no inputs
6. Call without asker is refused
7. Unknown employee gets no claims

These tests are comprehensive and cannot be changed per the module rules.

## Order of Work

1. **Read the CSV structure** - Verify the exact column names and data types in `data/expense_claims.csv`
2. **Write the input model** - Create `GetMyExpenseClaimsInput` with no fields
3. **Write the CSV loader** - Implement `_load_expense_claims()` to read and parse the file
4. **Write the tool function** - Implement `get_my_expense_claims()` with:
   - Asker ID extraction and validation
   - Claims filtering by employee_id
   - Sorting by expense_date (newest first)
   - JSON serialization
5. **Run the tests** - Execute all success criteria checks

## What We Will Not Do

- Change any other files (`mcp_runtime.py`, `handler.py`, `test_module3a.py`, CSV files)
- Add pagination or additional filtering options
- Add a separate configuration file for the CSV path
- Create database connections (CSV file is the data source)
- Add authentication logic (the desk handles that before calling the tool)
- Format or validate the data beyond what's needed to filter and sort it
- Add caching (each call reads fresh from the CSV)

## Success Criteria

The execution is complete when:
1. `uv run pytest tests/test_module3a.py` - all 7 tests pass
2. `uv run tools_check.py --as E017` - shows EXP-0033 only
3. `uv run tools_check.py --as E012` - shows EXP-0031 and EXP-0027 only  
4. `uv run check.py` - all checks pass
