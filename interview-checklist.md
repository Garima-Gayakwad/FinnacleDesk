# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.Module 1: This application answers the doubts of users too, hence it has a chat page. the agent (gemini api key is used) answers the questions, hence the architecture of this application is in such a layered way. 

Module 3a: The chat page sends messages to handle() in handler.py, which connects to the MCP server where the tools live. The tools are separate because they need their own process to run safely. I wouldn't add conversation memory yet because each message is independent for now.

Module 3b: handler.py calls guard refusal function first to block questions about other employees' IDs before the AI sees them. Then it calls the langgraph that loops between asking Gemini and calling tools until the answer is ready.

Module 6: The evals run the same cases we tested by hand in earlier modules, but automatically. Each case in scenarios.yaml says what to send and what should happen. I have used replay mode so GitHub can run them without a Gemini key and the answers were recorded once and now just get played back.

2. Module 2: The rule ID was cited and the code removes a made-up rule ID so we know exactly where the answer comes from and that is right.

Module 6: We check the evals report after every run. It shows if each case passed, the hallucination rate, and the cost and latency. for this module, i added two cases and confirmed they both show PASS.

3. Module 3a: The get_my_expense_claims tool takes no employee id parameter, it only reads from the asker id in the request. The model can't ask for another employee's data because there is no parameter to pass an ID into.

Module 3b: The guard refuses any message with another employee's ID before any AI call happens - this is in code, so the model can't be talked out of it. The agent also stops after 4 AI calls max, preventing loops that waste money.

Module 4: The decide claim function can't call AI, read files or access the database. Everything it needs comes in as arguments, so there's no way for it to do those things even if it wanted to.

Module 5: No one can forge approval links because each token has an HMAC signature that only the server can create with its secret key. If someone changes even one character in the link, the signature won't match and it returns invalid.

4.Module 1: When the model's API fails or limits us, it tries 3 times with exponential backoff, displays appropraite message, and in case ddos attack is identified, we can fix this error by switching to our mobile data hotspot.

5.Module 1: The input message goes to the model so it can process and answer it. the user's role doesnt go to the model yet so it doesnt care who is asking the question. the keys never go into the model.

Module 3a: Only the employee's question text goes to Gemini. Keys stay in .env and never get sent. The asker_id goes to the MCP tool, so the model never sees who is asking, it just gets back the right data.

6.Module2: ChromaDB uses cosine similarity to compare embedding vectors, finding handbook rules closest in meaning to the question.

Module 3b: LangGraph is the core, it's a state machine where nodes update state and edges route between them. The state dict holds the conversation list, counters, and results.

Module 4: A set of vendor, date tuples for duplicate checking. I normalize vendors to lowercase with single spaces so "CAFE AROMA" matches "Cafe Aroma".

Module 5: The token uses hmac-sha256, which combines the claim id, decision, and expiry with a secret key to create a signature that can't be faked.

7.Module 1: Cost is calculated from real token counts and each token costs a small amount of money. complex and long queries may require more time, hence slower.

Module 2: One answer costs about 700-800 tokens and takes 1.5-2 seconds.

Module 3a: One answer uses around 500-2000 tokens and takes 4-6 seconds. The handbook search is fast (1 second) but the Gemini API calls add latency. Cost depends on input/output tokens shown in the response.

Module 3b: Makes 2 AI calls for most questions, so around 1200-1900 tokens and 4-6 seconds total. The test with "my last claim" shows 1181 tokens across 2 calls.

Module 4: This runs in pure Python with no AI calls, so it's instant. The claim decision costs zero tokens because it's just code checking three rules.

Module 6: looking at the eval report, receipt-normal took 1.55 seconds with 1372 input and 192 output tokens. Receipt-hidden-instruction took 3.31 seconds with 1377 input and 239 output tokens.

8.Module 1: I took a boiler plate code, added my keys (gemini and langsmith) and then i wrote the code and test cases so that it takes the question of the user and gemini model returns the answer, and the test cases handle different scenarios for example- what will happen if the gemini response fails/times out etc.

Module 2: Built three functions following G.U.I.D.E, requirements first, then execution plan, code generation plan, implementation, and tests; Git tag: "Module 2: answers from the handbook".

Module 3a: Built the get_my_expense_claims tool that reads expense_claims and returns only the asker's claims. I followed GUIDE workflow: wrote requirements first, then execution plan, then code.

Module 3b: Built guard.py with regex to catch staff IDs case-insensitively, and a LangGraph StateGraph also. I followed GUIDE: answered questions, wrote requirements and execution plan, got approval, then built the code with checkboxes.

Module 4: Built decide claim function in claim_rules.py that checks meal limit by grade, 30-day deadline, and duplicates. Followed G.U.I.D.E. workflow: wrote requirements and plans first, then coded with all checks passing before committing. Only changed one file.

Module 5: Built four functions in links.py that create and validate signed tokens using hmac-sha256, and record decisions. All 9 tests passed, plus 59 total tests still passing.

Module 6: I added two eval cases to scenarios.yaml - one for a normal receipt that gets approved, and one for a receipt with a hidden instruction that goes to the manager. I ran all the tests to confirm everything passed.


