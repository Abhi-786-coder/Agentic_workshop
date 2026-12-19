# Requirements: Module 3a - Employee Expense Claims Tool

## Goal
Add a new MCP tool `get_my_expense_claims` to the FinnacleDesk server that returns an employee's own expense claims as JSON, sorted newest first. This is the first tool that accesses private employee data, so the security requirement is critical: an employee must never see another employee's claims, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool returns only the asking employee's claims
The tool reads `data/expense_claims.csv` and returns only those claims where `employee_id` matches the asker's ID. The asker's ID comes from `ctx.request_context.meta.asker_id` (set by `mcp_runtime.py`), never from the tool's arguments.

**Test:** Call the tool as E017; it returns only EXP-0033. Call as E012; it returns EXP-0027 and EXP-0031.

### FR2: Claims are sorted newest first
Claims are sorted by `expense_date` in descending order (most recent expense first).

**Test:** E012's claims come back as [EXP-0031, EXP-0027] because EXP-0031 has expense_date 2026-12-02, which is later than EXP-0027's 2026-11-20.

### FR3: Tool has zero inputs
The tool accepts no parameters. This is enforced by a Pydantic model with no fields. The AI model cannot pass an employee ID or any other filter.

**Test:** The MCP tool's input schema has no properties. `test_the_tool_takes_no_inputs()` verifies this.

### FR4: JSON output includes all CSV fields
Each claim in the JSON output has these fields with exact CSV column names: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Empty fields (like `decided_by` for pending claims) are returned as empty strings, not omitted.

**Test:** `test_each_claim_has_the_described_fields()` checks all fields are present and dates are in YYYY-MM-DD format.

### FR5: Unknown employee gets empty list
If the asker's employee ID is not found in the CSV, the tool returns an empty JSON array, not an error.

**Test:** Call the tool as E999; it returns `[]`.

## Guardrails

### G1: Asker ID must come from the system (SECURITY-CRITICAL)
The tool reads the asker's ID with `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is `None` (meaning the desk didn't set it), the tool raises an error immediately. This prevents any call that bypasses the desk's security layer.

**How enforced:** Check `asker_id` at the start of the tool. If it's `None`, raise `ValueError("No asker ID in request")` before reading any data.

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without setting meta and verifies it returns `isError=True` with a message mentioning "asker".

### G2: AI model has no input to specify an employee (SECURITY-CRITICAL)
The tool's Pydantic input model is an empty class (no fields). The model literally cannot write arguments that name an employee, ask for a date range, or filter by status. The only data it can access is what the system provides: the authenticated employee's own claims.

**How enforced:** Define `class GetMyExpenseClaimsInput(BaseModel): pass` and use it to validate the (empty) input.

**Test:** `test_the_tool_takes_no_inputs()` verifies the input schema has no properties.

### G3: No logging to stdout
The MCP server communicates with the desk over stdout using the JSON-RPC protocol. Any print() or log to stdout breaks the connection. All logging goes to stderr via Python's `logging` module.

**How enforced:** Use `logger.info()` for any debug messages, not `print()`.

**Test:** Manual verification - the tool works through `tools_check.py`, which would fail if stdout were corrupted.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` - seven tests covering tool existence, correct filtering, sorting, field presence, zero inputs, error on missing asker, and empty result for unknown employee.

2. **Manual verification:** `uv run tools_check.py --as E017` and `--as E012` - confirms the tool returns the right claims through the full MCP stack.

3. **Integration check:** `uv run check.py` - ensures the existing desk functionality still works after adding the new tool.

## Out of Scope
- Filtering claims by date, status, or amount (would require inputs, which breaks the security model)
- Pagination (the sample data is small; each employee has 1-2 claims)
- Aggregation or summary statistics (this tool returns raw claims only)
- Writing or updating claims (read-only tool)
