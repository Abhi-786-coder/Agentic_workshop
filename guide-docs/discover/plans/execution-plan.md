# Execution Plan - Module 1: The Gemini Call

## Overview

Implement the `call_gemini()` function body in `gemini_client.py` to call Google's Gemini API with retry logic and return the response with accurate token counts.

## Files to Modify

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function (currently raises NotImplementedError).

**Why:** This is the only piece missing. Everything else (imports, decorators, error class, handler integration) is already in place.

**What stays the same:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature and docstring

## Work Units

### Unit 1: Implement `call_gemini()` Function Body

**Steps:**
1. Add the `@retry` decorator from tenacity above the internal API call logic
2. Create a timer at the start to track total duration
3. Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
4. Call `client.models.generate_content()` with the required parameters
5. Extract the reply text from `response.text` (use empty string if None)
6. Read token counts from `response.usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)
7. Calculate duration from start time
8. Return the dict with reply, usage_metadata, and duration
9. If all retry attempts fail, raise `GeminiAPIError` with a short message

**Approach for retry logic:** Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` on a helper function that makes the actual API call, so retries happen automatically.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - All tests should pass (live test will be skipped unless RUN_LIVE=1)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - Should print JSON response with reply and usage
3. **Full check:** `uv run check.py` - All checks should pass

## What We Will NOT Do

- Not modifying any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/`)
- Not adding logging of the API key
- Not estimating or inventing token counts
- Not changing the `@traceable` decorator
- Not changing library versions in `pyproject.toml`
- Not adding new dependencies
- Not creating additional helper functions beyond what's needed for the retry pattern
