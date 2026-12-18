# Requirements - Module 1: The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini AI, return the answer with accurate token counts, and retry automatically when the API is busy.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY")).models.generate_content()` with:
- `model=MODEL_NAME` (already defined as "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** Unit test verifies the function sends the correct model, message text, and system instruction to Gemini.

### FR2: Return Response with Real Token Counts
Return a dictionary with three keys:
- `reply`: the answer text from `response.text`, or empty string `""` if the response has no text or is None
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens` read directly from `response.usage_metadata.prompt_token_count`, `.candidates_token_count`, `.total_token_count`
- `duration`: the total seconds the call took (float), measured from start to finish including all retries and waits

Token counts must come from Gemini's response metadata. Never estimate, calculate, or substitute zero values.

**Test:** Unit test checks that returned token counts match the response's usage_metadata exactly. Live test verifies real Gemini returns token counts above zero.

### FR3: Retry on Failure
If the Gemini call raises any exception, retry using tenacity with:
- `stop_after_attempt(3)`: maximum 3 attempts total (1 original + 2 retries)
- `wait_exponential(multiplier=1, min=1, max=4)`: wait 1 second after first failure, 2 seconds after second failure

After 3 failed attempts, raise `GeminiAPIError` with a short message like "Gemini API unavailable after 3 attempts".

**Test:** Unit test verifies that one failure triggers a retry and succeeds on second attempt. Another test verifies that 3 consecutive failures raise GeminiAPIError and stop (no 4th attempt).

### FR4: Measure Total Duration
Start a timer before the first API attempt. The `duration` field in the return dict includes the time for all attempts plus all retry waits.

**Test:** Unit test verifies duration is returned as a number >= 0.

## Guardrails

### G1: Never Expose the API Key
The API key is read from the environment variable `GEMINI_API_KEY` (loaded from `.env`). The key must never be:
- Printed to stdout or stderr
- Written to any file
- Included in log messages
- Included in error messages

**How enforced:** 
- Code reads the key only via `os.getenv("GEMINI_API_KEY")` passed directly to `genai.Client()`
- No logging or printing of the key variable
- Error messages say "API unavailable" without details
- Final check: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing in staged files

**Test:** Manual inspection of code and git staged files before commit.

### G2: Preserve LangSmith Tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. LangSmith reads the `usage_metadata` dict from our return value to track AI costs.

**How enforced:** 
- Do not modify or remove the `@traceable` line
- Return dict includes `usage_metadata` key with the exact structure LangSmith expects

**Test:** `check.py` verifies LangSmith tracing is configured. Visual inspection confirms `@traceable` decorator is unchanged.

### G3: Don't Change Given Files
Only `gemini_client.py` changes (specifically, only the body of `call_gemini()`). The locked test file `tests/test_module1.py` and all other given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `pyproject.toml`) remain unchanged.

**How enforced:** Code review during execution plan stage identifies exactly which file changes.

**Test:** Execution plan checklist confirms only `gemini_client.py` is modified.

## Success Criteria

The module is complete when these three outputs are verified:

1. **Unit tests pass:** `uv run pytest tests/test_module1.py` shows all tests passed (live test skipped)
2. **CLI works with real API:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and usage showing real token counts > 0
3. **All checks pass:** `uv run check.py` prints PASS for every check including the Gemini API test
