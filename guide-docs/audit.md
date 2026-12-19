# Audit Trail: Module 3b

## Start, 2026-12-19T12:22:17Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code (mcp_runtime.py, model_tools.py, handler.py, guard.py, agent.py, test file, checklist) and workflow guidance.
**Decision:** Starting Requirements stage. Will write questions next.

## Requirements (Discover), 2026-12-19T12:39:55Z
**Student said:** "Q1: A — Match only E followed by exactly three digits, case-insensitive. Q2: B — Do not match partial or extra-digit forms such as E12 or E0012. Q3: A — Refuse if any staff ID other than the asker appears. Q4: A — Return reply: "" when the 4-call limit is reached without a final answer. Q5: A — State should include: conversation, steps, ai_calls, tokens, tool_results, and reply. Assumptions accepted."
**Done:** Received answers to all 5 questions.
**Decision:** All answers match recommendations. Writing requirements.md next.

## Requirements (Discover), 2026-12-19T12:42:51Z
**Student said:** "Approve and Continue"
**Done:** Requirements approved. Writing execution plan next.
**Decision:** Proceeding to execution plan stage.

## Execution Plan (Discover), 2026-12-19T12:44:12Z
**Student said:** "Approve and Continue"
**Done:** Execution plan approved. Writing code generation plan next.
**Decision:** Proceeding to code generation plan stage.

## Code Generation Plan (Build), 2026-12-19T12:48:37Z
**Student said:** "Approve and Continue"
**Done:** Code generation plan approved. Starting code implementation.
**Decision:** Proceeding to write code.

## Code and Test Run (Build), 2026-12-19T12:56:11Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3b: the guard and the agent\"."
**Done:** Implemented guard.py and agent.py. All tests pass: pytest (12 passed in 22.20s), ask.py examples cite FIN-001 and EXP-0033 correctly, guard refuses other employee IDs, check.py shows 8/8 passed.
**Decision:** Updating guide-state.md and audit.md, then staging files and committing.

## Finish (Deploy), 2026-12-19T12:56:33Z
**Module 3b completed successfully.**

**What was built:**
- `guard.py`: `refusal_for()` function that uses regex to detect staff IDs (E### pattern) and refuses messages mentioning other employees' IDs before any AI call
- `agent.py`: `answer()` function implementing a LangGraph StateGraph with model step, tool step, and conditional routing that stops after 4 AI calls

**Test results:**
- pytest: 12 passed in 22.20s
- Handbook search cites FIN-001 ✓
- Claims tool returns EXP-0033 ✓
- Guard refuses with no AI/tool steps ✓
- check.py: 8/8 checks passed ✓

**Guardrails enforced in code:**
- Privacy: handler.py calls guard first; refused messages never reach the AI model
- Cost control: routing edge checks ai_calls counter and returns END at 4

**Files changed:**
- guard.py (22 lines)
- agent.py (170 lines)

**Ready to commit.**
