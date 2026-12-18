# Requirements Verification Questions - Module 1

## Question 1: Response Text Handling
When Gemini returns a response, how should we handle cases where the response has no text (empty or None)?

**Options:**
- A. Return an empty string "" (recommended)
- B. Return a default message like "No response"
- C. Raise an error
- D. Other (please describe)

**Recommendation:** A
**Why:** The handler already checks for empty replies and handles them appropriately. An empty string is cleaner than inventing a message.

[Answer]: A

---

## Question 2: Retry Logic Scope
Which errors should trigger a retry?

**Options:**
- A. All exceptions from the Gemini API call (recommended)
- B. Only specific HTTP errors (503, 429, 500)
- C. Only errors with "overloaded" in the message
- D. Other (please describe)

**Recommendation:** A
**Why:** The tests show RuntimeError examples. Catching all exceptions is simpler and more robust since we can't predict every error type Gemini might throw.

[Answer]: A

---

## Question 3: Duration Measurement
What should the duration field include?

**Options:**
- A. Only the final successful call's time
- B. The total time including all retries and waits (recommended)
- C. The sum of all attempt times excluding waits
- D. Other (please describe)

**Recommendation:** B
**Why:** From the user's perspective, they care about total wall-clock time. If retries take 5 seconds, that's 5 seconds they waited.

[Answer]: B

---

## Question 4: GeminiAPIError Message
What should the error message say after 3 failed attempts?

**Options:**
- A. "Gemini API unavailable after 3 attempts" (recommended)
- B. Include the last error's details
- C. Just "API Error"
- D. Other (please describe)

**Recommendation:** A
**Why:** Short and clear. The handler already turns this into a friendly message for users, so technical details aren't needed here.

[Answer]: A

---

## Question 5: Token Count Missing
What if the response's usage_metadata is missing or incomplete?

**Options:**
- A. Set missing counts to 0 (recommended)
- B. Raise an error
- C. Estimate based on text length
- D. Other (please describe)

**Recommendation:** A
**Why:** The requirement says "never estimate," so option C is out. Setting to 0 is safer than crashing, and signals something went wrong without hiding it.

[Answer]: D - Read token counts directly from response.usage_metadata. Don't estimate or substitute zeros; let missing metadata fail explicitly.

---

## Assumptions

1. **API Key Validity:** We assume the GEMINI_API_KEY in .env is valid. If it's invalid, the call will fail and retry logic will handle it.

2. **Tenacity Configuration:** The `@retry` decorator from tenacity will wrap the actual API call logic inside `call_gemini()`.

3. **Response Structure:** We assume Gemini's response object has a `.text` attribute for the reply and `.usage_metadata` with the token counts as documented in the docstring.

4. **LangSmith Integration:** The `@traceable` decorator is already configured and will automatically pick up the `usage_metadata` key from our returned dict for cost tracking.

5. **Thread Safety:** We assume `call_gemini()` is called sequentially (one message at a time) since Module 1 doesn't mention concurrent requests.

