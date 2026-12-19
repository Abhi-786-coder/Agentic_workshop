# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Add import for `csv` module and `Path` from `pathlib` at the top of `server.py`

- [x] **Step 2:** Create the empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields (following the pattern of `SearchHandbookInput`)

- [x] **Step 3:** Write helper function `_load_expense_claims()` that:
  - Takes no parameters
  - Constructs path to `data/expense_claims.csv` using `Path(__file__).parent / "data" / "expense_claims.csv"`
  - Opens the file with UTF-8 encoding
  - Uses `csv.DictReader` to read it
  - Returns list of claim dictionaries
  - Raises error if file doesn't exist or can't be read

- [x] **Step 4:** Write the tool function `get_my_expense_claims()` with:
  - `@mcp.tool()` decorator (no parameters in the function signature except `ctx: Context`)
  - Comprehensive docstring describing: what it returns, all 8 fields with formats (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input
  - Extract `asker_id` using `asker_id = asker_id_from(ctx)` (reusing the existing helper)
  - Validate `asker_id` is not None, raise `ValueError("No asker ID in request")` if it is
  - Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
  - Load all claims with `claims = _load_expense_claims()`
  - Filter claims: `my_claims = [c for c in claims if c["employee_id"] == asker_id]`
  - Sort by expense_date descending: `sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)`
  - Return as JSON string: `json.dumps(sorted_claims, ensure_ascii=False)`

- [x] **Step 5:** Verify the code follows all checklist rules:
  - Asker read with `getattr(ctx.request_context.meta, "asker_id", None)` (via `asker_id_from()`)
  - Pydantic model accepts no fields
  - Tool description documents all fields, formats, and no-input requirement
  - All logging uses `logger` (stderr), no print statements
  - mcp version stays at 1.30.0 (no changes to pyproject.toml)

- [x] **Step 6:** Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass

- [x] **Step 7:** Run `uv run tools_check.py --as E017` and verify it shows only EXP-0033

- [x] **Step 8:** Run `uv run tools_check.py --as E012` and verify it shows EXP-0031 and EXP-0027

- [x] **Step 9:** Run `uv run check.py` and verify all checks pass

- [x] **Step 10:** Write test report documenting the real output from steps 6-9
