# Requirements - Module 5: Signed Links and First Click Wins

## Goal
Implement four functions in `links.py` that enable secure, single-use manager approval links using HMAC-SHA256 signatures and atomic database updates.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign(payload, key)` function must create an HMAC-SHA256 hash of a UTF-8 encoded payload using the given key, returning exactly 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the output is 64 hex chars and matches the expected hash for known inputs. Different payloads and keys produce different signatures.

### FR2: Token Creation
The `make_token(claim_id, decision, expires_at, key)` function must build a token in the exact format: `claim_id.decision.expires_at.signature`, where the signature is computed over the first three parts concatenated with dots.

**Test:** `test_a_good_link_works()` checks the token has the right structure (3 dots, starts with claim_id.decision) and passes validation.

### FR3: Token Validation - Structure and Signature
The `check_token(token, key, now)` function must validate that:
- The token has exactly four dot-separated parts
- Claim ID matches pattern `EXP-\d+`
- Decision is exactly "approve" or "reject"  
- Expiry is 1-12 digits
- Signature is exactly 64 hex characters
- The signature matches the HMAC of the first three parts

Invalid tokens return `("invalid", "", "")`. Signature comparison must use `hmac.compare_digest()` to prevent timing attacks.

**Tests:** 
- `test_a_changed_letter_is_refused()` verifies any character change invalidates the token
- `test_a_link_signed_with_another_key_is_refused()` checks key validation
- `test_a_badly_formed_token_is_refused()` tests structural validation

### FR4: Token Validation - Expiry
When `now >= expires_at`, the token is expired. Return `("expired", claim_id, decision)` for expired tokens.

**Test:** `test_an_expired_link_is_refused()` confirms tokens at or past expiry are marked expired.

### FR5: Atomic Decision Recording
The `record_decision(conn, claim_id, new_status)` function must record a manager's decision using one SQL UPDATE with a guarded WHERE clause: `status = 'manager_review'`. It returns `True` if a row was updated (first click), `False` if not (already decided). It must NOT commit; the caller manages transactions.

**Tests:**
- `test_the_first_click_records_the_decision()` verifies the first click updates status to the new value and sets decided_by to 'manager'
- `test_a_second_click_changes_nothing()` confirms a second click returns False and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed()` checks claims not in 'manager_review' status are untouched

## Guardrails

### G1: Timing Attack Prevention
Signature comparisons use `hmac.compare_digest()`, never `==`. This ensures comparison time is constant regardless of how many characters match, preventing attackers from learning the signature byte-by-byte through timing measurements.

**Enforcement:** Code review and test execution confirm the use of `compare_digest`.

### G2: Race Condition Prevention
The "first click wins" logic uses a single guarded UPDATE statement whose WHERE clause includes `status = 'manager_review'`. Two simultaneous clicks cannot both succeed because the database's isolation level (BEGIN IMMEDIATE in approvals.py) ensures only one transaction can modify the row. No read-then-write pattern is used.

**Enforcement:** The SQL statement structure ensures atomicity. The function returns the row count from `cursor.rowcount`, which is 1 for the first click and 0 for all subsequent clicks.

### G3: Secret Key Protection  
The secret key never appears in logs, print statements, or commits. It stays in `data/approval.key`, which is already in `.gitignore`.

**Enforcement:** Code review confirms no logging or printing of the key. The finish checklist includes a grep check on staged files.

### G4: Transaction Boundaries
`record_decision()` performs no commit. Transaction management is the caller's responsibility (approvals.py owns it).

**Enforcement:** Code inspection confirms no `conn.commit()` call in `record_decision()`.

## Success Verification

1. **Unit tests pass**: `uv run pytest tests/test_module5.py` shows all 10 tests passing
2. **Integration tests pass**: `uv run pytest` shows all earlier modules' tests still pass
3. **Manual link test**: `uv run approvals.py list` displays a waiting claim with Approve/Reject links
4. **Decision recording**: `uv run approvals.py decide "<link>"` prints "Decision recorded: approved" on first use, "Decision already recorded" on second
5. **Code quality**: `uv run check.py` passes every line
6. **No leaked secrets**: Key grep check on staged files finds nothing
