# Requirement Verification Questions - Module 5

## Questions

### Q1: Token validation strictness
When validating a token's form, should we accept claim IDs with any pattern (like EXP-\d+), or should we be more permissive to allow for future changes?

**Options:**
- A. Strictly enforce the pattern `EXP-\d+` (one or more digits after EXP-)
- B. Accept any alphanumeric claim ID format for flexibility
- C. Use a more permissive pattern like `[A-Z]+-\d+` to allow other prefixes
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring explicitly states "claim IDs look like EXP-0035", and the tests use this format. Being strict prevents accepting malformed tokens.

[Answer]:

---

### Q2: Expiry timestamp boundary
When a token's expiry equals the current time (now == expiry), should this be treated as expired or still valid?

**Options:**
- A. Expired (now >= expiry means expired)
- B. Still valid (only now > expiry means expired)
- C. Configuration-based decision
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring says "now is at or after the expiry" means expired. The test `test_an_expired_link_is_refused` confirms this by checking that a token with expiry = NOW is marked as "expired".

[Answer]:

---

### Q3: Database transaction isolation
The `record_decision()` function doesn't commit, but should we set any specific isolation level or rely on the caller's transaction?

**Options:**
- A. Rely entirely on the caller's transaction (approvals.py manages it)
- B. Set SERIALIZABLE isolation inside record_decision for safety
- C. Use a savepoint within the function
- D. Other (please describe)

**Recommended:** A
**Reason:** The rules state "record_decision() doesn't commit; approvals.py runs it inside its own transaction." Looking at approvals.py, it already sets isolation_level = None and uses BEGIN IMMEDIATE, so it has full control.

[Answer]:

---

### Q4: Signature encoding
When creating the HMAC signature, should the payload string be encoded with UTF-8 specifically, or is the default encoding acceptable?

**Options:**
- A. Use UTF-8 explicitly as the docstring specifies
- B. Use the system default encoding
- C. Use ASCII (since tokens contain only ASCII characters)
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring for `sign()` explicitly states "(as UTF-8)" for the payload encoding. This ensures consistency across different systems.

[Answer]:

---

### Q5: Error handling for malformed tokens
When a token has an invalid structure (wrong number of parts, non-hex signature, etc.), should we raise an exception or return ("invalid", "", "")?

**Options:**
- A. Return ("invalid", "", "") for all invalid cases
- B. Raise ValueError for programming errors but return invalid for signature mismatches
- C. Raise different exceptions for different error types
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring and tests consistently show that check_token returns a tuple with "invalid" as the outcome. No exceptions are expected by the caller.

[Answer]:

---

### Q6: Race condition handling assumption
The "first click wins" approach assumes that the database connection in approvals.py uses BEGIN IMMEDIATE. Should we verify this or trust the given code?

**Options:**
- A. Trust the given code (approvals.py already uses BEGIN IMMEDIATE)
- B. Add defensive checks in record_decision()
- C. Document the assumption but don't add code
- D. Other (please describe)

**Recommended:** A
**Reason:** The workflow rules say "These files are given and already work. Read them before you plan, and use them as they are." I verified that approvals.py line 243 sets `conn.isolation_level = None` and uses `BEGIN IMMEDIATE`, which prevents race conditions.

[Answer]:

---

## Assumptions

1. **Given files are correct**: `approvals.py`, `approval_pages.py`, and `tests/test_module5.py` work correctly and don't need changes.

2. **Database schema exists**: The claims table already has `claim_id`, `status`, and `decided_by` columns (created in earlier modules).

3. **UTF-8 environment**: The system uses UTF-8 for string encoding, as is standard in modern Python 3.

4. **Secret key security**: The secret key in `data/approval.key` is 32 bytes (as shown in approvals.py line 118: `secrets.token_bytes(32)`), and it's already protected by file permissions and .gitignore.

5. **Token part validation order**: We validate the token's structure before computing the signature, to avoid unnecessary computation on obviously malformed tokens.

6. **Hexadecimal lowercase**: The signature must be lowercase hex (as the docstring states and the test confirms with `all(c in "0123456789abcdef" for c in sign("a", KEY))`).
