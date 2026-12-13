# Execution Plan: Module 3b - Guard and Agent

## Files to Change (in order)

### 1. `guard.py`
**What:** Implement `refusal_for(text, asker_id)` to detect and refuse messages naming other employees' staff IDs.

**How:** Use a regular expression to find all staff IDs in the text (pattern `E\d{3}`, case-insensitive). Check if any found ID differs from `asker_id` (case-insensitive comparison). If yes, return `{"title": "...", "reason": "..."}` explaining the refusal. If no IDs found, or only the asker's own ID, return `None`.

**Why this order:** The guard runs before the agent in `handler.py`, and it's simpler (one function with no dependencies), so we implement it first.

### 2. `agent.py`
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph that orchestrates AI calls and tool calls.

**How:** 
- Define a state TypedDict with: `conversation` (list of Content), `session`, `asker_id`, `tools` (from `list_tools()`), `ai_calls` (int counter), `input_tokens`, `output_tokens`, `total_tokens`, `steps` (list), and `tool_results` (list).
- Create three graph components:
  - **model_step**: Call `call_model()` with the conversation and tools, append the result to conversation, increment counters, add an ai_step to steps, and return updated state.
  - **tool_step**: For each tool call in the last message, call `call_tool()`, handle errors, add tool_step to steps, collect results, append `tool_reply()` to conversation, and return updated state.
  - **route_after_model**: An edge function that checks if `ai_calls >= MAX_AI_CALLS`, or if the last model response has no text and no tool calls (empty), or if it has text but no tool calls (done). Return END to finish, or "tools" to call the tool step.
- Build the StateGraph: START → "model" → (route) → "tools" → "model" or END.
- Invoke the graph and extract the final state to return reply, steps, ai_calls, tokens, and tool_results.

**Why this order:** The agent depends on understanding the full flow, and it's more complex than the guard. We build it after the guard is done.

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` already covers all the requirements. We'll run it to verify our implementation works.

## What We Will Not Do

Following the module's rules, we will **not** build:

1. **Conversation memory across messages:** Each message starts a fresh conversation. The full build adds memory; this module doesn't.

2. **Questions back to the user:** If the agent needs more information, it answers with what it has or says it can't help. No back-and-forth within one message.

3. **A YAML allow-list for authorized queries:** The guard only checks for other employees' IDs. A more sophisticated access control system is in the full build.

4. **Custom test files:** The locked tests are sufficient. We won't add extra tests unless we find a gap during development.

5. **Changes to given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` stay exactly as they are.

## Summary

**Two files change:** `guard.py` and `agent.py`. The guard is a straightforward regex check. The agent is a LangGraph StateGraph with two nodes (model_step, tool_step) and one conditional edge (route_after_model) that enforces the 4-call limit and handles completion. The existing test file validates everything.
