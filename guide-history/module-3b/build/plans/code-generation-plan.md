# Code Generation Plan: Module 3b - Guard and Agent

# Code Generation Plan: Module 3b - Guard and Agent

## Step 1: Implement `guard.refusal_for()`
- [x] Import `re` module for regex matching
- [x] Define regex pattern `r'\bE\d{3}\b'` with `re.IGNORECASE` flag to match staff IDs like E012, e012, E012
- [x] Find all staff IDs in the text using `re.findall()`
- [x] Normalize both found IDs and asker_id to uppercase for comparison
- [x] Check if any found ID differs from the asker's ID
- [x] Return `{"title": "Access Denied", "reason": "You cannot access another employee's information."}` if another ID is found
- [x] Return `None` if no other IDs found (message is allowed)

## Step 2: Set up imports and state structure for `agent.answer()`
- [x] Import `TypedDict` from `typing` for state definition
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import types from `google.genai` (already in model_tools, may need for type hints)
- [x] Import helper functions: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step` from `model_tools`
- [x] Import `time` module for timing tool calls
- [x] Define `AgentState` TypedDict with fields: `conversation`, `session`, `asker_id`, `tools`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `steps`, `tool_results`

## Step 3: Implement the `model_step` node
- [x] Define async function `model_step(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Append the returned `content` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add usage metadata to token counters (input_tokens, output_tokens, total_tokens)
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Return updated state

## Step 4: Implement the `tool_step` node
- [x] Define async function `tool_step(state: AgentState) -> AgentState`
- [x] Get the last message from conversation (the model's response with tool calls)
- [x] Extract tool_calls from that message's parts
- [x] For each tool call, record start time and call `await call_tool()` in a try/except block
- [x] On success: collect the result, calculate elapsed time, append `tool_step(name, result, elapsed)` to steps, and add to tool_results
- [x] On exception: catch it, append `tool_step(name, exception, elapsed)` to steps, treat the exception as the result
- [x] Create tool reply message using `tool_reply(calls_and_results)` with list of (call, result_or_error) tuples
- [x] Append the tool reply to conversation
- [x] Return updated state

## Step 5: Implement the `route_after_model` edge function
- [x] Define function `route_after_model(state: AgentState) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return END
- [x] Get the last message from conversation (the model's latest response)
- [x] Extract text and tool_calls from the response
- [x] If no text and no tool_calls (empty response): return END
- [x] If tool_calls exist: return "tools"
- [x] Otherwise (has text, no tool calls): return END

## Step 6: Build and invoke the StateGraph
- [x] Create `StateGraph(AgentState)` instance
- [x] Add node: "model" → model_step
- [x] Add node: "tools" → tool_step
- [x] Add edge: START → "model"
- [x] Add conditional edge: "model" → route_after_model (routes to "tools" or END)
- [x] Add edge: "tools" → "model" (loop back after tool execution)
- [x] Compile the graph: `graph.compile()`
- [x] Initialize state with: conversation (user message), session, asker_id, tools (from `await list_tools(session)`), counters at 0, empty lists
- [x] Invoke the compiled graph with initial state: `result = await compiled.ainvoke(initial_state)`
- [x] Extract final state values: reply (text from last model response or ""), steps, ai_calls, tokens, tool_results
- [x] Return dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

## Step 7: Handle reply extraction from final conversation
- [x] After graph invocation, examine the final conversation list
- [x] Find the last message with role="model" that has text parts (not just function calls)
- [x] Extract and concatenate text parts (excluding thoughts) as the reply
- [x] If no reply text found, set reply to ""
- [x] Include this reply in the returned dict

## Step 8: Update `guide-state.md`
- [x] Update guide-state.md to reflect completion of Code Generation Plan stage
- [x] Mark stage as "Code and Test Run" (next stage)
