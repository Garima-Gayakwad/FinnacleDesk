"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    session: ClientSession
    asker_id: str
    tools: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list[dict]
    tool_results: list[dict]


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model and update state with the response."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's response to the conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add usage metadata to token counters
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Add AI step to steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Execute the tools the model requested and update state with results."""
    # Get the last message (the model's response with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            # Call the tool
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            elapsed = time.time() - start
            
            # Add successful tool step
            state["steps"].append(make_tool_step(call.name, result, elapsed))
            
            # Record the tool result
            state["tool_results"].append({"name": call.name, "data": result})
            
            calls_and_results.append((call, result))
        except Exception as error:
            elapsed = time.time() - start
            
            # Add failed tool step
            state["steps"].append(make_tool_step(call.name, error, elapsed))
            
            # Pass the error back to the model
            calls_and_results.append((call, error))
    
    # Create the tool reply message for the model
    tool_reply_message = tool_reply(calls_and_results)
    state["conversation"].append(tool_reply_message)
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after a model step: to tools, or end."""
    # Stop if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Get the last message (the model's latest response)
    last_message = state["conversation"][-1]
    
    # Extract text and tool calls
    text_parts = [part.text for part in last_message.parts if part.text and not part.thought]
    has_text = bool("".join(text_parts).strip())
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    has_tool_calls = bool(tool_calls)
    
    # Empty response (no text, no tool calls) - stop
    if not has_text and not has_tool_calls:
        return END
    
    # Has tool calls - go to tool step
    if has_tool_calls:
        return "tools"
    
    # Has text but no tool calls - done
    return END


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
    # Build the state graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model, ["tools", END])
    graph.add_edge("tools", "model")
    
    # Compile the graph
    compiled = graph.compile()
    
    # Get the available tools
    tools = await list_tools(session)
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
    # Extract reply from the final conversation
    reply = ""
    for message in reversed(final_state["conversation"]):
        if message.role == "model":
            text_parts = [part.text for part in message.parts if part.text and not part.thought]
            reply = "".join(text_parts).strip()
            if reply:
                break
    
    # Return the result
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
