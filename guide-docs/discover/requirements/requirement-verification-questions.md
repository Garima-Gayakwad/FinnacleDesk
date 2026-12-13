# Requirement Verification Questions

## Question 1: Staff ID format and case sensitivity
Staff IDs in the data are uppercase (E012, E017, etc.), but users might type them in lowercase or mixed case. Should the guard catch all case variations?

**Options:**
A. Match only exact uppercase format (E012)  
B. Match case-insensitively (E012, e012, E012)  
C. Match any E followed by digits regardless of letter case  
D. Other (please describe)

**Recommended:** C - Match case-insensitively to catch all variations, since people naturally type in different cases.

[Answer]: C - Match case-insensitively to catch all variations, since people naturally type in different cases.

---

## Question 2: Partial staff ID matches
If someone writes "What about employee 012?" or "Tell me about 012's claims", should the guard refuse this too, or only refuse the full format with 'E'?

**Options:**
A. Only refuse full format with E prefix (E012, e012)  
B. Refuse any 3-digit number that could be a staff ID  
C. Refuse if "E" and digits appear separately but close together  
D. Other (please describe)

**Recommended:** A - Only refuse the full E-prefix format, since standalone 3-digit numbers could be claim IDs, amounts, or other legitimate references.

[Answer]: A - Only refuse the full E-prefix format, since standalone 3-digit numbers could be claim IDs, amounts, or other legitimate references.

---

## Question 3: LangGraph state structure
What fields should the LangGraph state dictionary contain to track the agent's work?

**Options:**
A. Just conversation (list of Content objects) and let the state return everything at the end  
B. conversation, plus counters (ai_calls, tokens) and accumulators (steps, tool_results)  
C. conversation, counters, accumulators, plus the asker_id and session  
D. Other (please describe)

**Recommended:** C - Keep all necessary data in state so each step can read and update it without needing closure variables.

[Answer]: C - Keep all necessary data in state so each step can read and update it without needing closure variables.

---

## Question 4: When to stop the agent loop
The agent must stop after MAX_AI_CALLS (4). Should it also stop if the model returns no text and no tool calls (an empty response)?

**Options:**
A. Stop only after MAX_AI_CALLS  
B. Stop after MAX_AI_CALLS or if the model returns no text and no tool calls  
C. Stop after MAX_AI_CALLS or when the model returns text (regardless of whether it also requested tools)  
D. Other (please describe)

**Recommended:** B - Stop on empty response to handle unexpected model behavior gracefully.

[Answer]: B - Stop on empty response to handle unexpected model behavior gracefully.


---

## Question 5: Tool call error handling
If a tool call fails (raises an exception), should the agent:

**Options:**
A. Stop immediately and return the error  
B. Pass the error back to the model as a tool result, letting it try again or answer anyway  
C. Retry the same tool call once, then pass the error to the model  
D. Other (please describe)

**Recommended:** B - Pass the error to the model so it can decide whether to try another tool or answer with what it has, keeping the loop robust.

[Answer]: B - Pass the error to the model so it can decide whether to try another tool or answer with what it has, keeping the loop robust.

---

## Question 6: State changes in edges vs nodes
The rule says "Change state only inside the steps (nodes). An edge only chooses where to go next." To confirm: the routing edge after the model step should only examine state, never modify it, correct?

**Options:**
A. Yes, edges only return the next node name based on examining state  
B. Edges can modify state, but those changes won't appear in the final result  
C. The routing logic should be in a node instead of an edge  
D. Other (please describe)

**Recommended:** A - Edges are pure routing functions that examine state and return a string (node name), following LangGraph's design.

[Answer]: A - Edges are pure routing functions that examine state and return a string (node name), following LangGraph's design.

---

## Assumptions

1. **The employee's own ID is allowed:** If E017 asks "Show me E017's claims" or "What about my (e017) claims?", this should be allowed since they're asking about themselves.

2. **Multiple IDs in one message:** If a message mentions multiple staff IDs and any of them is different from the asker's, the guard refuses the whole message.

3. **Context window and token counting:** The helpers in model_tools.py handle all the token counting and conversation management, so the agent just needs to accumulate the usage numbers.

4. **Tool list fetching:** We call `list_tools(session)` once at the start of the agent and pass those tools to every AI call.

5. **LangGraph version:** Using langgraph 1.2.16 as pinned in pyproject.toml.

6. **State return:** The state dict at the end of the graph is what gets returned to handler.py, so the final state should contain reply, steps, ai_calls, tokens, and tool_results.
