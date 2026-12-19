# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Import `date` from `datetime` at the top of `claim_rules.py` (already present, verify it's there)

- [x] **Step 2:** Parse the claim's expense_date string to a date object using `date.fromisoformat(claim["expense_date"])`

- [x] **Step 3:** Build a set of (normalized_vendor, date) tuples from earlier_claims for duplicate detection. Normalize each vendor by: stripping whitespace, converting to uppercase, and collapsing multiple spaces to one using `" ".join(vendor.split())`. Store as a set for O(1) lookup.

- [x] **Step 4:** Normalize the current claim's vendor the same way for comparison

- [x] **Step 5:** Check FIN-001 (meal limit): Look up the grade in `rules["meal_limit"]`. If found, compare `claim["amount"]` to the limit. Record the check with rule_id "FIN-001", name "Meal limit for grade {grade}", checked string showing the amount vs limit, and passed boolean.

- [x] **Step 6:** Check FIN-003 (deadline): Calculate the age in days as `(today - expense_date).days`. Compare to `rules["max_age_days"]`. Record the check with rule_id "FIN-003", name "Expense within 30-day deadline", checked string showing the age vs limit, and passed boolean.

- [x] **Step 7:** Check FIN-008 (duplicate): Test if `(normalized_vendor, expense_date)` is in the earlier claims set. Record the check with rule_id "FIN-008", name "No duplicate claim", checked string describing the vendor and date, and passed boolean.

- [x] **Step 8:** Determine the decision and decided_by based on the check results:
  - If FIN-008 failed (duplicate): decision "refused", decided_by "FIN-008"
  - Else if FIN-003 failed (deadline): decision "refused", decided_by "FIN-003"
  - Else if FIN-001 failed or grade not found: decision "manager_review", decided_by ""
  - Else (all passed): decision "approved", decided_by "AUTO-001"

- [x] **Step 9:** Return the result dictionary with keys: decision, decided_by, checks (the list of three check dictionaries in order FIN-001, FIN-003, FIN-008)

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] **Step 11:** Run `uv run pytest` and verify all tests pass (including earlier modules)

- [x] **Step 12:** Run `uv run check.py` and verify all checks pass

- [x] **Step 13:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify it shows "Approved automatically (AUTO-001)"
