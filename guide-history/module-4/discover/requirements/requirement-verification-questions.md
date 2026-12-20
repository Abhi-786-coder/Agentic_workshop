# Requirements Verification Questions

## Question 1: Date comparison boundary
When checking if an expense is within 30 days, should the comparison treat "today" as day 0 or day 1?

**Options:**
- A. If today is Dec 9 and max_age_days is 30, then Nov 9 (exactly 30 days ago) passes, Nov 8 (31 days) fails. ✓ **Recommended**
- B. If today is Dec 9 and max_age_days is 30, then Nov 10 passes, Nov 9 fails.
- C. Other (please describe)

**Why A:** The docstring says "30 days passes, 31 fails" and the test confirms Nov 9 passes when today is Dec 9, which is exactly 30 days.

[Answer]: A — Nov 9 exactly 30 days ago passes; Nov 8 fails.

---

## Question 2: Order of rule checking
If multiple rules fail, which rule's ID should appear in `decided_by`?

**Options:**
- A. The first rule that fails in this order: FIN-008 (duplicate), then FIN-003 (deadline), then FIN-001 (limit). ✓ **Recommended**
- B. The most severe failure (duplicates trump deadlines trump limits).
- C. All failing rule IDs, comma-separated.
- D. Other (please describe)

**Why A:** The docstring says "refused with decided_by FIN-008 if a duplicate, else FIN-003 if past the deadline", and the test "a duplicate wins over the deadline" confirms FIN-008 takes precedence.

[Answer]: A — Check in this order: FIN-008, then FIN-003, then FIN-001.

---

## Question 3: Vendor normalization for duplicate detection
When normalizing vendor names, should we handle punctuation?

**Options:**
- A. Only normalize spaces and case: "Cafe  Aroma" becomes "CAFE AROMA". Punctuation stays. ✓ **Recommended**
- B. Also remove punctuation: "Café-Aroma" becomes "CAFE AROMA".
- C. Keep original punctuation but normalize spaces and case.
- D. Other (please describe)

**Why A:** The docstring says "ignoring capitals and extra spaces" with no mention of punctuation, and the test example shows space normalization only.

[Answer]: A — Normalize spaces and case only.

---

## Question 4: Empty or missing grade handling
When an employee's grade is empty or not in the meal_limit dictionary, what should happen?

**Options:**
- A. Send to manager_review with decided_by "". ✓ **Recommended**
- B. Send to manager_review with decided_by "FIN-001".
- C. Refuse the claim.
- D. Other (please describe)

**Why A:** The docstring says "anything not clearly fine goes to manager_review" with decided_by "", and the test "no known limit for the grade goes to the manager" confirms this with an empty grade.

[Answer]: A — Set status to manager_review and decided_by to "".

---

## Question 5: Check structure details
Each check dictionary should contain what fields?

**Options:**
- A. rule_id, name, checked (a string describing what was compared), passed (boolean). ✓ **Recommended**
- B. Same as A, plus a "reason" field for failures.
- C. Same as A, plus "expected" and "actual" fields.
- D. Other (please describe)

**Why A:** The docstring specifies these exact four fields, and the test verifies that "checked" is a non-empty string and "passed" is a boolean.

[Answer]: A — Each check contains rule_id, name, checked, and passed.

---

## Assumptions

1. **Date strings are well-formed:** The expense_date strings in both claim and earlier_claims are always valid YYYY-MM-DD format that can be parsed with `date.fromisoformat()`.

2. **Amount is numeric:** The amount field in the claim is always a number (int or float) that can be compared directly to the limits.

3. **Rules dictionary structure:** The rules dict always has the structure shown in the docstring: `{"meal_limit": {grade: amount}, "max_age_days": int}`.

4. **Earlier claims always have vendor and expense_date:** Every dict in earlier_claims contains both "vendor" and "expense_date" keys.

5. **All three checks always appear:** The checks list in the result always contains exactly three entries, one for each rule, in the order FIN-001, FIN-003, FIN-008, even if an earlier rule fails.
