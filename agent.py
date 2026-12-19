"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agentic loop."""
    conversation: list[types.Content]
    tools: list[dict]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    tool_results: list[dict]
    reply: str
    asker_id: str


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Get available tools from the MCP server
    tools = await list_tools(session)
    
    # Define the model step (calls Gemini)
    async def model_step(state: AgentState) -> AgentState:
        """Call the AI model and update state with its response."""
        result = await call_model(state["conversation"], state["tools"])
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Append model's response to conversation
        state["conversation"].append(result["content"])
        
        # Track tokens
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        
        # Add step for tracing
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # If model gave us text (not just tool calls), save it as the reply
        if result["text"]:
            state["reply"] = result["text"]
        
        return state
    
    # Define the tool step (calls MCP tools)
    async def tool_step_node(state: AgentState) -> AgentState:
        """Call the requested tools and update state with results."""
        # Get the last message (model's tool requests)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, state["asker_id"])
                elapsed = time.time() - start
                
                # Track tool result
                state["tool_results"].append({"name": call.name, "data": result})
                calls_and_results.append((call, result))
            except Exception as e:
                elapsed = time.time() - start
                result = e
                calls_and_results.append((call, e))
            
            # Add step for tracing
            state["steps"].append(tool_step(call.name, result, elapsed))
        
        # Format tool results as a message back to the model
        tool_response = tool_reply(calls_and_results)
        state["conversation"].append(tool_response)
        
        return state
    
    # Define the routing function
    def should_continue(state: AgentState) -> str:
        """Decide whether to call tools or end."""
        # Check if we've hit the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the StateGraph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add conditional edges from model
    graph.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            END: END
        }
    )
    
    # Add edge from tools back to model
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "tool_results": [],
        "reply": "",
        "asker_id": asker_id,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the format handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["input_tokens"] + final_state["output_tokens"],
        "tool_results": final_state["tool_results"],
    }
