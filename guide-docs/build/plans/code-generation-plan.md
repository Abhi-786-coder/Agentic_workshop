# Code Generation Plan - Module 5

## File: links.py

### Step 1: Add imports
- [x] Import `hmac` module for HMAC-SHA256 computation
- [x] Import `hashlib` module for SHA256 algorithm
- [x] Import `re` module for regex pattern matching (claim ID validation)

### Step 2: Implement `sign(payload: str, key: bytes) -> str`
- [x] Encode the payload string to UTF-8 bytes using `.encode('utf-8')`
- [x] Create HMAC object using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the hexadecimal digest using `.hexdigest()` (automatically lowercase)
- [x] Return the 64-character hex string

### Step 3: Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
- [x] Build the payload by joining claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

### Step 4: Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
- [x] Split the token by dots into parts using `.split('.')`
- [x] Check if exactly 4 parts exist; if not, return `("invalid", "", "")`
- [x] Unpack the four parts: `claim_id, decision, expiry_str, signature`
- [x] Validate claim_id matches pattern `EXP-\d+` using regex; if not, return `("invalid", "", "")`
- [x] Validate decision is exactly "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Validate expiry_str is 1-12 digits using regex `^\d{1,12}$`; if not, return `("invalid", "", "")`
- [x] Validate signature is exactly 64 hexadecimal characters using regex `^[0-9a-f]{64}$`; if not, return `("invalid", "", "")`
- [x] Convert expiry_str to integer: `expires_at = int(expiry_str)`
- [x] Compute the expected signature by calling `sign(f"{claim_id}.{decision}.{expires_at}", key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected_signature)`; if False, return `("invalid", "", "")`
- [x] Check if expired: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`

### Step 5: Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, 'manager', claim_id, 'manager_review')`
- [x] Get the cursor from execute: `cursor = conn.execute(...)`
- [x] Check the row count: `cursor.rowcount`
- [x] Return `True` if `rowcount == 1` (first click), `False` otherwise
- [x] Do NOT call `conn.commit()`

### Step 6: Verify implementation
- [x] Check that `hmac.compare_digest()` is used for signature comparison (not `==`)
- [x] Check that `record_decision()` has no `commit()` call
- [x] Check that the UPDATE statement includes `AND status = 'manager_review'` in WHERE clause
- [x] Verify all regex patterns and string literals match the requirements exactly
