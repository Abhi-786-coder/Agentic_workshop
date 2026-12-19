# Execution Plan: Module 3b

## Files to Change

### 1. guard.py
**What:** Implement `refusal_for(text, asker_id)`

**Why:** This is the privacy guardrail that stops questions about other employees before any AI call.

**How:** 
- Use a regex pattern to find all staff IDs in the text: `r'\bE\d{3}\b'` (case-insensitive)
- If any found ID differs from `asker_id` (case-insensitive comparison), return `{"title": "Privacy restriction", "reason": "I can only answer questions about your own expense data."}`
- Otherwise return `None`

**Dependencies:** None. This is a pure function with no external calls.

### 2. agent.py
**What:** Implement `answer(session, text, asker_id)`

**Why:** This is the agentic loop that lets the AI model pick tools and loop until it has an answer, with a 4-call safety limit.

**How:**
- Define a `TypedDict` for the graph state with fields: `conversation`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `tool_results`, `reply`
- Build a LangGraph `StateGraph` with:
  - `model_step`: async function that calls `model_tools.call_model()`, appends the result to conversation, updates counters and steps, extracts reply text
  - `tool_step`: async function that calls `model_tools.call_tool()` for each requested tool, appends `model_tools.tool_reply()` to conversation, updates steps and tool_results
  - `should_continue`: conditional edge function that returns "tools" if the model requested tools and `ai_calls < MAX_AI_CALLS`, otherwise returns END
- Set `model_step` as the entry point
- Add conditional edge from `model_step` using `should_continue`
- Add edge from `tool_step` back to `model_step`
- Compile and invoke the graph with initial state
- Return the final state as a dict with the required fields

**Dependencies:** Requires `model_tools.py` helpers (already provided). Uses LangGraph 1.2.16.

## Tests to Write

No new test files. The module provides `tests/test_module3b.py` which is locked. All verification happens through:
1. The locked unit tests
2. Manual runs via `ask.py` with real MCP server
3. `check.py` for linting

## What We Will Not Do

As stated in the module prompt:
- **No conversation memory** across messages (each message is independent)
- **No questions back to the user** (no clarifying questions)
- **No YAML allow-list** for permitted queries (the full build has this)
- **No changes to given files** (mcp_runtime.py, model_tools.py, handler.py, tests)
- **No new test files** unless we want to add extra tests (not required)

## Work Order

1. Implement `guard.refusal_for()` in guard.py
2. Implement `agent.answer()` in agent.py
3. Run `uv run pytest tests/test_module3b.py` and fix any failures
4. Run the three `ask.py` examples from success criteria
5. Run `uv run check.py` and fix any linting issues
6. Test through the chat route (POST /api/chat) as the last integration check
