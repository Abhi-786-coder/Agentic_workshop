# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py` (MODIFY)
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of three rules: FIN-001 (meal limit), FIN-003 (deadline), and FIN-008 (duplicates). The function will:
- Parse the expense_date string to a date object and compare it to today
- Build a set of (normalized_vendor, date) tuples from earlier_claims for O(1) duplicate lookup
- Check each rule in order and record the results in check dictionaries
- Determine the final decision based on which rules passed/failed

## Tests to Write

No new test files. The locked test file `tests/test_module4.py` already contains 11 tests covering all requirements. I will verify the implementation by running:
- `uv run pytest tests/test_module4.py` (module-specific tests)
- `uv run pytest` (all tests including earlier modules)

## Tests to Run

1. **Module 4 unit tests:** `uv run pytest tests/test_module4.py` - confirms the three rules work correctly
2. **Full test suite:** `uv run pytest` - ensures no regression in earlier modules
3. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - end-to-end test through the chat API
4. **Code quality:** `uv run check.py` - linting, formatting, type hints

## What Will NOT Be Done

- No changes to `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or any other given files
- No changes to `tests/test_module4.py` (locked test file)
- No new test files (the existing tests are sufficient)
- No changes to data files (`rule_card.csv`, `employees.csv`)
- No database schema changes
- No API endpoint changes

## Work Breakdown

This is one unit of work:
1. Implement the three-rule logic in `decide_claim()`
2. Run all four test commands and verify they pass
