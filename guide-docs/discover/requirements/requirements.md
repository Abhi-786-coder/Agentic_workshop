# Requirements: Module 4 - Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to enforce three finance rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates) in plain Python. This function makes decisions that an AI model cannot be trusted to make, because code deciding on facts cannot be fooled by text on a receipt.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively. If the grade is empty or not in the rules dictionary, the claim goes to manager review (not approved). Exactly at the limit passes; one rupee over fails.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check 30-day deadline (FIN-003)
The function checks if the expense date is within `max_age_days` (30 days) of today. The comparison uses `datetime.date` objects, never text. An expense exactly 30 days old passes; 31 days old is refused.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Detect duplicates (FIN-008)
The function checks if the employee has an earlier claim with the same vendor and expense date. Vendor names are normalized: uppercase, with extra spaces collapsed to one. For example, "Cafe  Aroma" and "CAFE AROMA" match. The function builds a set of (normalized_vendor, date) tuples once from `earlier_claims`, so each duplicate check is a single O(1) lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return decision and checks
The function returns a dictionary with three keys: `decision` (approved, refused, or manager_review), `decided_by` (the rule ID or ""), and `checks` (a list of three check dictionaries). Each check has `rule_id`, `name`, `checked` (a string describing what was compared), and `passed` (boolean). The checks appear in order: FIN-001, FIN-003, FIN-008.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`

### FR5: Decision priority
If multiple rules fail, the function checks them in this order: FIN-008 (duplicate) first, then FIN-003 (deadline), then FIN-001 (limit). The first failure's rule ID becomes `decided_by`. A duplicate that is also past the deadline is refused with `decided_by` "FIN-008".

If all three rules pass, the claim is approved with `decided_by` "AUTO-001". Anything not clearly fine (over limit, unknown grade) goes to manager_review with `decided_by` "", never to approval.

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

## Guardrails

**G1: Pure function - no side effects**
The function has no AI call, no file read, no database query, no system clock access. Everything it needs arrives as arguments. This makes it impossible for a model to influence the decision and makes testing straightforward.

**How enforced:** Code review and the function signature. The function takes only `claim`, `rules`, `earlier_claims`, and `today` as parameters.

**G2: Conservative decision-making**
Anything not clearly approved goes to manager_review, never to automatic approval. Unknown grades, over-limit claims, and any ambiguous case require a human.

**How enforced:** Explicit checks in code. If the grade is not in the meal_limit dictionary, decision is manager_review. If amount exceeds limit, decision is manager_review.

**G3: Duplicate detection cannot miss claims**
The duplicate check builds a normalized set once and uses O(1) lookups, so performance does not degrade with many earlier claims. Vendor normalization (uppercase, collapsed spaces) catches variations that should match.

**How enforced:** Use a Python set built with a set comprehension or `frozenset` from `earlier_claims`. Each check is `in` the set.

## How Requirements Will Be Tested

1. **Unit tests:** Run `uv run pytest tests/test_module4.py` - all 11 tests must pass, covering each rule, edge cases (at limit, past deadline by one day), duplicate detection, and check structure.

2. **Integration test:** Run `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - the claim is approved automatically (AUTO-001), proving the function integrates correctly with the rest of the desk.

3. **Regression tests:** Run `uv run pytest` - all tests from earlier modules still pass, ensuring no breaking changes.

4. **Code quality:** Run `uv run check.py` - all checks pass (formatting, linting, type hints).
