# Requirements: Module 3b - Guard and Agent

## Goal
Add an agentic loop to FinnacleDesk where the AI model decides which tools to call, the desk executes them, and the model answers based on the results. Add a guard that refuses questions about other employees' data before they reach the AI.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The `guard.refusal_for(text, asker_id)` function must detect when a message names a staff ID different from the asker's own ID. Staff IDs follow the pattern E followed by digits (E012, E017, etc.). The guard matches case-insensitively: E012, e012, and E012 are all recognized. If another employee's ID appears, the function returns a dict with "title" and "reason" explaining the refusal in plain words. If the message contains no staff ID, or only the asker's own ID, the function returns None and the message continues to the agent.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal with no AI call and no tool call in its steps.

### FR2: Guard allows the asker's own ID
When an employee mentions their own staff ID (for example E017 asking "Show me E017's claims"), the guard does not refuse it. This allows employees to refer to themselves explicitly.

**Test:** `guard.refusal_for("Show me E017's claims", "E017")` returns None; the test suite verifies this passes through.

### FR3: Agent orchestrates AI and tool calls
The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph with three parts: a model step that calls the AI, a tool step that executes any tools the AI requested, and a routing edge that decides whether to loop back for another AI call or finish. The state tracks the conversation (a list of Gemini Content objects), counters for AI calls and tokens, and accumulators for steps and tool results.

**Test:** `uv run pytest tests/test_module3b.py` passes, showing the agent calls the model, then the tool, then the model again.

### FR4: Agent stops after 4 AI calls
The agent counts each call to the AI model. After the 4th call (defined by MAX_AI_CALLS), the routing edge directs to the finish, even if the model asked for more tools. This prevents a confused or looping model from spending money.

**Test:** The test suite creates a fake model that asks for tools 100 times; the agent stops after exactly 4 AI calls.

### FR5: Agent stops on empty model response
If the model returns no text and no tool calls (an empty response), the routing edge ends the loop early. This handles unexpected model behavior gracefully.

**Test:** Covered by the routing logic in the agent; the test suite verifies normal operation.

### FR6: Steps are returned in order
The agent returns a "steps" list showing what happened in the order it happened: "Asked Gemini (AI call 1)", "Called get_my_expense_claims", "Asked Gemini (AI call 2)". Each step includes the kind (ai, tool, search), a title, and timing information.

**Test:** The test suite checks that `[s["kind"] for s in result["steps"]]` equals `["ai", "tool", "ai"]` for a one-tool interaction.

### FR7: Tool errors are passed back to the model
If a tool call fails (raises an exception), the agent catches it, records a failed tool step, and passes the error message back to the model as a tool result. The model can then decide whether to try another tool or answer with what it has. The loop continues unless the AI call limit is reached.

**Test:** Implicitly tested by robust operation; the agent doesn't crash on tool errors.

## Guardrails

**G1: No other-employee data reaches the AI.** The guard runs in `handler.py` before `agent.answer()` is called. If the guard returns a refusal, the handler creates a response with one "refusal" step and never calls the agent. This guarantees that a message asking about another employee's data is refused in code, before any AI call or tool call. A prompt cannot talk the system out of this rule because the rule is enforced in Python before the model sees the message.

**Test:** The test suite verifies that a fake model's call count stays at 0 when a message is refused.

**G2: The agent stops after 4 AI calls.** The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and returns END if true. This check runs after every model step, before deciding whether to call more tools. Even if the model keeps asking for tools, the 4-call limit is enforced in code.

**Test:** The test suite uses a never-satisfied fake model (100 tool turns) and verifies the agent stops at 4 calls.

## How Requirements Will Be Tested

1. **Unit tests for the guard:** `test_the_guard_refuses_another_employees_id` checks E012, e012, and E013 in messages from E017; `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own.

2. **Integration test for refusal enforcement:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends a refused message through the full handler and verifies the model's call count is 0.

3. **Agent orchestration tests:** `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for one tool, then answers, and checks the reply, AI call count, and tool results. `test_the_steps_are_in_the_order_they_happened` checks the step kinds match the expected sequence.

4. **Token counting test:** `test_the_tokens_are_added_up` verifies that input, output, and total tokens are summed across multiple AI calls.

5. **4-call limit test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that never stops asking for tools and verifies the agent stops at MAX_AI_CALLS.

6. **End-to-end route test:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages via the FastAPI route, ensuring fresh MCP connections work for repeated use.

7. **Manual ask.py tests:** Three scenarios verify the system works with the real MCP server: citing a handbook rule (FIN-001), retrieving a claim (EXP-0033), and refusing another employee's ID with no AI call.

8. **Code quality:** `uv run check.py` runs linting and style checks on all code.
