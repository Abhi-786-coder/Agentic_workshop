# Requirements: Module 3b — Guard and Agent

## Goal
Add two guardrails to FinnacleDesk: a privacy guard that refuses questions about other employees' data before any AI call, and an agent loop that lets the AI model choose tools but stops after 4 calls to prevent runaway costs.

## Functional Requirements

### FR1: Privacy guard (guard.py)
The function `guard.refusal_for(text, asker_id)` examines the message text and refuses it if it names another employee's staff ID.

- **Staff ID pattern:** Match the letter E followed by exactly 3 digits (E012, e012), case-insensitive.
- **Refusal condition:** If any staff ID other than the asker's own ID appears in the text, return `{"title": "...", "reason": "..."}` with a clear privacy message.
- **Allow through:** If the text contains no staff IDs, or only the asker's own ID, return `None`.
- **Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal. `guard.refusal_for("What is my meal limit?", "E017")` returns `None`.

### FR2: Agentic loop (agent.py)
The function `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph that orchestrates a conversation between the AI model and MCP tools.

- **Loop structure:** Model step (calls Gemini) → routing edge → tool step (calls MCP tools) → edge back to model, until the model gives a final answer or 4 AI calls are reached.
- **Model step:** Call `model_tools.call_model()` with the conversation and available tools; append the model's response to the conversation; track the step, tokens, and AI call count.
- **Tool step:** For each tool the model requested, call `model_tools.call_tool()`; append results using `model_tools.tool_reply()`; track each tool call as a step.
- **Routing logic:** After the model, if it requested tools and fewer than 4 AI calls have been made, go to the tool step. Otherwise, end. After the tool step, always go back to the model.
- **Return value:** A dict with `reply` (the model's final text, or "" if stopped at the limit), `steps` (in order), `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`.
- **Test:** A message that needs one tool call completes in 2 AI calls (ask, answer). A model that never stops asking for tools is cut off at 4 AI calls.

## Guardrails (Enforced in Code)

### G1: No data leakage to the model
A message naming another employee's ID is refused in `guard.refusal_for()` before `agent.answer()` is called, so the question never reaches the AI model and no tool is called with it.

**How enforced:** `handler.py` calls the guard first; if it returns a refusal, the handler returns immediately with a refusal response and never calls the agent. The guard uses a regex pattern to detect staff IDs.

**Test:** A refused message shows `"refusal"` in its steps, with no `"ai"` or `"tool"` steps.

### G2: Maximum 4 AI calls per message
The agent stops after 4 calls to the AI model, even if the model continues requesting tools.

**How enforced:** The agent's state tracks `ai_calls`. The routing edge checks this counter and ends the graph if it reaches 4, bypassing further tool calls.

**Test:** An agent with a fake model that requests tools 100 times stops after exactly 4 AI calls and returns a reply of "".

## How Each Requirement Will Be Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: Guard refuses another's ID | Unit test with `guard.refusal_for("Show me E012's claims", "E017")` returns a dict |
| FR1: Guard allows own ID | Unit test with `guard.refusal_for("Show me E017's claims", "E017")` returns None |
| FR1: Guard allows no ID | Unit test with `guard.refusal_for("What is my meal limit?", "E017")` returns None |
| FR2: Agent completes a tool loop | Unit test with fake model; verify 2 AI calls, tool called, reply present |
| FR2: Steps in order | Unit test verifies steps list is ["ai", "tool", "ai"] |
| FR2: Token summing | Unit test verifies total tokens = sum of AI calls' tokens |
| G1: Refused message never calls AI | Integration test via handler; verify no ai/tool steps, model.calls == 0 |
| G2: Agent stops at 4 calls | Unit test with fake model requesting 100 tools; verify ai_calls <= 4 |
| Integration: Two messages via chat route | Test client posts twice; each gets its own MCP session and succeeds |
| Integration: Real tool calls | `ask.py` with real MCP server; verify handbook search cites FIN-001, claims tool returns EXP-0033 |
| Code quality | `uv run check.py` passes all linting and format checks |

## Success Criteria

1. All tests in `tests/test_module3b.py` pass.
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 from the handbook.
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions only EXP-0033.
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool steps.
5. `uv run check.py` passes every line.
