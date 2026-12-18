# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up the retry decorator and helper function
- [x] Define an internal helper function `_make_api_call()` that will contain the actual Gemini API call logic
- [x] Add the `@retry` decorator from tenacity with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` above this helper function
- [x] This helper will accept the client, message_text, and system_instruction as parameters

**Why a helper function:** The `@retry` decorator needs to wrap the actual API call, but we need to measure total duration (including retries) outside of it. The helper isolates the retryable API call.

### Step 2: Implement the main function body structure
- [x] Remove the `raise NotImplementedError()` line
- [x] Record the start time using `time.time()` to measure total duration
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Add a try-except block to catch all exceptions after retries are exhausted

### Step 3: Implement the helper function that calls Gemini
- [x] Inside `_make_api_call()`, call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object from this helper

### Step 4: Extract and process the response
- [x] Call the helper function: `response = _make_api_call(client, message_text, system_instruction)`
- [x] Extract reply text: `reply = response.text if response.text else ""`
- [x] Read token counts from `response.usage_metadata`:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`

### Step 5: Calculate duration and return result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Build and return the dict with keys: `reply`, `usage_metadata` (with the three token counts), and `duration`

### Step 6: Handle retry exhaustion
- [x] Import `RetryError` from tenacity at the top of the file (if not already imported)
- [x] In the except block, catch only `RetryError` (the exception tenacity raises when all retries are exhausted)
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] Let other exceptions (like AttributeError from missing usage_metadata) propagate naturally with their original error messages

**Exception handling strategy:** The `@retry` decorator on the helper will automatically retry on any exception. If all 3 attempts fail, tenacity raises `RetryError`. We catch only that specific exception to convert it to `GeminiAPIError`. Other errors (such as missing token counts in response.usage_metadata) are real bugs that should fail explicitly with their original error message, not be mislabeled as "API unavailable".

## Code Structure Overview

```python
@traceable(...)  # Already exists - DO NOT MODIFY
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # Docstring already exists - DO NOT MODIFY
    
    # Step 1: Helper function with retry decorator
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _make_api_call(client, message_text, system_instruction):
        # Step 3: Actual API call
        response = client.models.generate_content(...)
        return response
    
    # Step 2: Start timer and create client
    start_time = time.time()
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    try:
        # Step 3 & 4: Call API and extract data
        response = _make_api_call(client, message_text, system_instruction)
        reply = response.text if response.text else ""
        usage = {
            "input_tokens": response.usage_metadata.prompt_token_count,
            "output_tokens": response.usage_metadata.candidates_token_count,
            "total_tokens": response.usage_metadata.total_token_count
        }
        
        # Step 5: Calculate duration and return
        duration = time.time() - start_time
        return {"reply": reply, "usage_metadata": usage, "duration": duration}
        
    except RetryError:
        # Step 6: Convert retry exhaustion to GeminiAPIError
        # Other exceptions (missing usage_metadata, etc.) propagate with original message
        raise GeminiAPIError("Gemini API unavailable after 3 attempts")
```

## Verification After Implementation

1. Run unit tests: `uv run pytest tests/test_module1.py`
2. Run CLI test: `uv run ask.py "What is FinnacleDesk?" --as E012`
3. Run full checks: `uv run check.py`
4. Visually verify the `@traceable` decorator line remains unchanged
