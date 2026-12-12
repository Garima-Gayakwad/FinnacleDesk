# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to reliably call Google's Gemini API and return the response with accurate token usage data for cost tracking.

## Functional Requirements

### FR1: Call Gemini API
The function must call Gemini using the google-genai SDK:
- Create a client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the constant already defined as "gemini-3.5-flash-lite")
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are passed.

### FR2: Return response with real token counts
The function must return a dictionary with three keys:
- `reply`: The text from `response.text`, or an empty string `""` if no text is present
- `usage_metadata`: A dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: Time in seconds (float) that the entire call took, including any retries

**Test:** `test_it_returns_the_answer` checks the reply field. `test_it_returns_the_real_token_counts` verifies token counts match what Gemini returns. `test_it_reports_how_long_the_call_took` checks the duration field exists and is non-negative.

### FR3: Retry on failure
If the API call fails for any reason (network error, 503 server overload, rate limit, etc.), retry with exponential backoff:
- Maximum 3 attempts total (not 3 retries - the first call plus 2 retries)
- Wait time grows exponentially: 1 second, 2 seconds, 4 seconds (using tenacity's `wait_exponential(multiplier=1, min=1, max=4)`)
- Apply retry logic using tenacity's `@retry` decorator with `stop_after_attempt(3)`
- After all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API failed after 3 attempts"

**Test:** `test_a_failure_is_retried` verifies a single failure triggers a retry that succeeds. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising GeminiAPIError.

## Guardrails

### G1: Never expose the API key
The API key must only be read from the environment variable `GEMINI_API_KEY` via `os.getenv()`. It must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Returned in the function's output

**Enforcement:** Code uses only `os.getenv("GEMINI_API_KEY")` to read the key. No print/log statements reference the key variable.

**Test:** Manual verification at Finish stage using `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to ensure no keys are staged for commit.

### G2: Preserve LangSmith integration
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. This decorator sends call metadata to LangSmith for cost tracking and observability.

**Enforcement:** Do not modify or remove the `@traceable` line. The decorator reads token counts from the `usage_metadata` dict we return.

**Test:** Visual inspection of `gemini_client.py` confirms the `@traceable` line is unchanged.

### G3: Never invent token counts
Token counts must come directly from Gemini's `usage_metadata` in the response object. Never estimate, calculate, or hardcode token values.

**Enforcement:** Code reads from `response.usage_metadata.prompt_token_count`, `candidates_token_count`, and `total_token_count` only.

**Test:** `test_it_returns_the_real_token_counts` verifies the counts match the fake response (12 input, 5 output, 17 total), confirming we read them rather than inventing them.

## Out of Scope
- Conversation history (Module 3 will add this)
- Image input support (Module 2 will add this)
- Streaming responses
- Custom retry strategies beyond the specified exponential backoff
- Validation of API key format or existence (the environment setup handles this)

## Success Criteria
The implementation is complete when:
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes all 7 checks
