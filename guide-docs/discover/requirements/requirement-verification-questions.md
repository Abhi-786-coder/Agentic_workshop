# Requirements Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs to refuse, should the guard match only the exact pattern (letter E followed by 3 digits, like E012 or e012), or should it also catch other staff ID patterns if they exist?

A. Only E followed by 3 digits (E012, e012), case-insensitive  
B. Any letter followed by 3 digits (E012, D005, etc.)  
C. Check the employees.csv file for all possible patterns first  
D. Other (please describe)

**Recommended:** A — The module prompt gives E012 and e012 as examples, suggesting the E prefix with 3 digits is the standard pattern.

[Answer]: A

---

## Question 2: Partial ID matching
If someone types "E12" (missing a leading zero) or "E0012" (extra digit), should these be caught too?

A. Yes, refuse anything that looks like it might be a staff ID  
B. No, only refuse the exact pattern (E followed by exactly 3 digits)  
C. Only catch common typos (E12 missing the zero)  
D. Other (please describe)

**Recommended:** B — Exact pattern matching is simpler, more predictable, and matches the test cases which use exact IDs.

[Answer]: B

---

## Question 3: Multiple IDs in one message
If a message mentions multiple staff IDs, some of which are the asker's own (e.g., "Compare E017's claims with E012's"), should it be refused?

A. Refuse if ANY staff ID other than the asker's appears  
B. Only refuse if ALL staff IDs are different from the asker's  
C. Count how many are different and refuse above a threshold  
D. Other (please describe)

**Recommended:** A — Privacy requires refusing any mention of another employee's ID, regardless of whether the asker's own ID is also mentioned.

[Answer]: A

---

## Question 4: Agent loop termination
When the agent reaches 4 AI calls, should it return an empty reply, the last partial response, or a specific message?

A. Return empty string "" as the reply  
B. Return whatever text the model gave in its last response before stopping  
C. Return a specific message like "Query limit reached"  
D. Other (please describe)

**Recommended:** A — The test expects `result["reply"]` to be an empty string when the limit is hit without a final answer, and the handler converts empty replies to FINANCE_TEAM_REPLY.

[Answer]: A

---

## Question 5: LangGraph state structure
What fields should the agent's state TypedDict contain?

A. conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list), reply (str)  
B. Only what LangGraph requires: messages and next_action  
C. Minimal: just conversation and counters  
D. Other (please describe)

**Recommended:** A — The agent needs to track all these to return the complete result dict expected by handler.py.

[Answer]: A

---

## Assumptions

1. **Staff ID format:** Staff IDs follow the pattern E### (letter E followed by exactly 3 digits), case-insensitive.

2. **Refusal is absolute:** Any mention of another employee's ID triggers refusal, even if mentioned alongside the asker's own ID.

3. **LangGraph version:** Using LangGraph 1.2.16 as pinned in pyproject.toml. The StateGraph API in this version uses `add_node()`, `add_edge()`, and `add_conditional_edges()`.

4. **Model conversation format:** Gemini's conversation is a list of `types.Content` objects, as shown in the given files.

5. **Tool calling flow:** After the model requests tools, we call each one, then use `tool_reply()` to format all results as one message back to the model.

6. **Step ordering:** Steps are appended in real-time order: AI call, then each tool call, then next AI call, etc.
