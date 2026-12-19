# Requirements Verification Questions - Module 3a

## Q1: CSV file reading approach
When reading `data/expense_claims.csv`, which approach should the tool use?

**A.** Use Python's built-in `csv` module with DictReader (recommended)
**B.** Use pandas library to read the CSV
**C.** Read the file as plain text and parse manually
**D.** Other (please describe)

**Recommended:** A
**Reason:** The `csv` module is part of the standard library, lightweight, and perfect for reading small CSV files like this. No need to add pandas as a dependency.

[Answer]:

---

## Q2: Error handling for missing CSV file
If `data/expense_claims.csv` is missing or cannot be read, what should happen?

**A.** Raise an error that stops the tool call
**B.** Return an empty list of claims
**C.** Log a warning and return empty list
**D.** Other (please describe)

**Recommended:** A
**Reason:** A missing data file is a system error, not a valid "no claims found" case. It should fail loudly so the problem is noticed and fixed.

[Answer]:

---

## Q3: Date sorting for "newest first"
The CSV has two date columns: `expense_date` (when the expense happened) and `submitted_on` (when the claim was filed). Which date should determine "newest first"?

**A.** `expense_date` - when the expense happened (recommended)
**B.** `submitted_on` - when the claim was filed
**C.** Both - use submitted_on first, then expense_date
**D.** Other (please describe)

**Recommended:** A
**Reason:** "My expense claims" typically means expenses by when they occurred. This is what employees think of as the date of a claim. The test file also suggests this ordering.

[Answer]:

---

## Q4: Field names in JSON output
Should the JSON use the exact CSV column names, or rename them for clarity?

**A.** Use exact CSV column names (claim_id, employee_id, expense_date, etc.) (recommended)
**B.** Convert to camelCase (claimId, employeeId, expenseDate, etc.)
**C.** Rename for clarity (e.g., date instead of expense_date)
**D.** Other (please describe)

**Recommended:** A
**Reason:** The test file `test_module3a.py` explicitly checks for field names like `claim_id`, `employee_id`, `expense_date`, etc., so we must use the exact CSV column names.

[Answer]:

---

## Q5: Return type for amounts
The CSV has `amount` as a number (like 650). Should the JSON return it as:

**A.** A number (650) (recommended)
**B.** A string with currency ("650" or "Rs 650")
**C.** A float always (650.0)
**D.** Other (please describe)

**Recommended:** A
**Reason:** Keep it simple - return the numeric value as-is. The tool's description will state it's in rupees. The model or UI can format it with currency symbols if needed.

[Answer]:

---

## Q6: Handling of empty or null fields
The CSV has `decided_by` which is empty for pending claims. How should empty fields appear in JSON?

**A.** As empty string ("") (recommended)
**B.** As null
**C.** Omit the field entirely from the JSON
**D.** Other (please describe)

**Recommended:** A
**Reason:** Keep the structure consistent - every claim has the same fields. Empty string is what CSV readers return for empty cells, and it's clear that the field exists but has no value.

[Answer]:

---

## Assumptions

1. **The CSV structure is fixed**: I assume the CSV will always have the columns shown in the sample: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

2. **Employee IDs are case-sensitive**: I assume E017 and e017 are different employees (though unlikely in practice).

3. **All dates in the CSV are valid**: I assume the CSV won't have malformed dates. If it does, the tool will raise an error rather than trying to fix them.

4. **The CSV uses UTF-8 encoding**: I assume standard UTF-8 encoding for reading the file.

5. **The tool runs synchronously**: Following the pattern in `search_handbook`, the tool function itself is not async, though it's called through the async MCP infrastructure.

6. **No pagination needed**: The data sample is small (6 claims total). I assume an employee won't have thousands of claims, so returning all of them in one response is acceptable.
