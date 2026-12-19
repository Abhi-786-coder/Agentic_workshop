# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` with `re.IGNORECASE` flag
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Normalize both found IDs and asker_id to uppercase for comparison
- [x] Check if any found ID differs from the asker's ID
- [x] If yes, return `{"title": "Privacy restriction", "reason": "I can only answer questions about your own expense data."}`
- [x] If no other IDs found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import the helper functions from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `time` for timing tool calls

## Step 3: Define the state TypedDict in agent.py
- [x] Create `AgentState` class inheriting from `TypedDict`
- [x] Add field `conversation: list[types.Content]` for the Gemini conversation history
- [x] Add field `tools: list[dict]` for the available MCP tools
- [x] Add field `steps: list[dict]` for the "What I did" trace
- [x] Add field `ai_calls: int` to track how many times we've called the model
- [x] Add field `input_tokens: int`, `output_tokens: int` for token tracking
- [x] Add field `tool_results: list[dict]` for the data tools returned
- [x] Add field `reply: str` for the final answer text
- [x] Add field `asker_id: str` to pass through to tool calls

## Step 4: Implement model_step() in agent.py
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append the model's `content` to `state["conversation"]`
- [x] Add `state["input_tokens"]` += result's input_tokens
- [x] Add `state["output_tokens"]` += result's output_tokens
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If the model returned text (not just tool calls), set `state["reply"]` to that text
- [x] Return the updated state

## Step 5: Implement tool_step() in agent.py
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Get the last message from conversation (the model's tool requests)
- [x] Extract `tool_calls` from that message's parts
- [x] For each tool call:
  - [x] Record start time with `time.time()`
  - [x] Try to call `await call_tool(session, call.name, call.args, state["asker_id"])`
  - [x] Catch any exception as the result
  - [x] Record elapsed time
  - [x] Append `tool_step(call.name, result, elapsed)` to `state["steps"]`
  - [x] If result is not an exception, append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Collect `(call, result)` tuple for tool_reply
- [x] Call `tool_reply(calls_and_results)` to format the tool results message
- [x] Append that message to `state["conversation"]`
- [x] Return the updated state

**Note:** `tool_step` needs access to the MCP session. We'll need to store it in state or pass it differently. Looking at the signature `async def answer(session, ...)`, the session is available in the outer function scope, so the inner step functions can reference it as a closure.

## Step 6: Implement should_continue() routing function in agent.py
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] Get the last message from `state["conversation"]`
- [x] Check if it has any `function_call` parts (tool requests)
- [x] If no tool calls, return `END`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Otherwise return `"tools"`

## Step 7: Build and run the StateGraph in agent.answer()
- [x] Call `tools = await list_tools(session)` to get available tools
- [x] Create initial state dict with:
  - [x] `conversation`: list with one user message containing the text
  - [x] `tools`: the tools list
  - [x] `steps`: empty list
  - [x] `ai_calls`: 0
  - [x] `input_tokens`, `output_tokens`: 0
  - [x] `tool_results`: empty list
  - [x] `reply`: empty string
  - [x] `asker_id`: the asker_id parameter
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edges from model: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` from final_state

## Step 8: Handle session scope for tool_step
- [x] Review: `tool_step` needs the MCP session, but LangGraph nodes take only state
- [x] Solution: Define `model_step` and `tool_step` as inner functions inside `answer()`, so they can access `session` from the closure
- [x] This is a standard pattern in async Python where inner functions capture outer scope variables

## Step 9: Format return value from agent.answer()
- [x] Extract fields from final_state
- [x] Calculate `total_tokens = input_tokens + output_tokens`
- [x] Return dict matching the expected structure for handler.py

## Verification After Implementation
- [x] Run `uv run pytest tests/test_module3b.py` and check all tests pass
- [x] Fix any failures related to state updates, step ordering, or token counting
