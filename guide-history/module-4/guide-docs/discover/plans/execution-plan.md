# Execution Plan - Module 5

## Overview
Implement four functions in `links.py` to enable secure manager approval links with HMAC-SHA256 signatures and atomic "first click wins" decision recording.

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:
- `sign()`: Generate HMAC-SHA256 signature as 64 lowercase hex characters
- `make_token()`: Assemble token in format claim_id.decision.expires_at.signature
- `check_token()`: Validate token structure, signature (using timing-safe comparison), and expiry
- `record_decision()`: Execute atomic UPDATE with guarded WHERE clause

**Lines affected:** Approximately 4 function bodies (currently raise NotImplementedError)

## Tests to Write

No new test files needed. The module uses the locked test file `tests/test_module5.py` which has 10 tests covering:
- Signature generation and verification
- Token creation and parsing
- Structure validation (claim ID pattern, decision values, expiry format, signature length)
- Signature tampering detection (changed characters, wrong key)
- Expiry checking (at and after expiry time)
- Atomic decision recording (first click succeeds, second click fails, non-waiting claims unchanged)

## Implementation Order

1. **`sign(payload, key)`** - Foundation for all token operations
   - Import `hmac` and `hashlib`
   - Encode payload as UTF-8
   - Compute HMAC-SHA256
   - Return hex digest (lowercase)

2. **`make_token(claim_id, decision, expires_at, key)`** - Builds on sign()
   - Concatenate first three parts with dots
   - Call sign() on the payload
   - Return complete token

3. **`check_token(token, key, now)`** - Most complex function
   - Parse token into four parts
   - Validate each part's format (regex for claim ID, whitelist for decision, digits for expiry, hex for signature)
   - Compute expected signature using sign()
   - Compare with hmac.compare_digest() (timing-safe)
   - Check expiry against now
   - Return appropriate tuple

4. **`record_decision(conn, claim_id, new_status)`** - Database operation
   - Execute UPDATE with WHERE claim_id=? AND status='manager_review'
   - Set status=new_status and decided_by='manager'
   - Return True if rowcount==1, False otherwise
   - No commit

## What Will Not Be Done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- No new web routes or UI changes
- No modification to transaction management (approvals.py owns this)
- No logging or error messages (functions return outcomes, callers handle display)
- No additional test files (locked tests are sufficient)

## Validation Strategy

After implementation:
1. Run `uv run pytest tests/test_module5.py` to verify all 10 unit tests pass
2. Run `uv run pytest` to ensure earlier modules still work
3. Run `uv run approvals.py list` to see waiting claims with links
4. Run `uv run approvals.py decide "<link>"` twice to verify first/second click behavior
5. Run `uv run check.py` for code quality verification
