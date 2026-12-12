# Requirement Verification Questions - Module 1

Before writing the full requirements, I need to clarify a few design choices. Please fill in `[Answer]:` for each question.

---

## Question 1: Empty reply handling
If Gemini returns a response but with empty text (no actual message), what should `call_gemini()` return in the "reply" field?

**Options:**
- A. Return an empty string `""` (recommended)
- B. Return a default message like "No response"
- C. Raise an error
- D. Other (please describe)

**Recommendation:** A - Return an empty string, because the docstring says `"" if there is none`, and the handler can decide what to show the user.

[Answer]: A - Return an empty string

---

## Question 2: Retry behavior scope
Should the retry logic (3 attempts with exponential backoff) wrap the entire function, or just the `generate_content()` call?

**Options:**
- A. Wrap only the `generate_content()` call, so duration includes all retries (recommended)
- B. Wrap the entire function body
- C. Create a separate inner function for the API call
- D. Other (please describe)

**Recommendation:** A - Wrap just the generate_content call. This keeps the duration measurement simple (one timer around everything) and the retry decorator handles only the network call that can fail.

[Answer]: A - Wrap just the generate_content call.

---

## Question 3: Error types to retry
Which errors should trigger a retry? Network errors (connection failed), server errors (503 overloaded), or both?

**Options:**
- A. Retry on any exception from `generate_content()` (recommended)
- B. Retry only on specific exception types like network/HTTP errors
- C. Retry only if the error message contains certain keywords like "503" or "overloaded"
- D. Other (please describe)

**Recommendation:** A - Retry on any exception. The tests use `RuntimeError` to simulate failures, and in production we want resilience against various transient issues (network glitches, rate limits, server overload). After 3 failures, we raise GeminiAPIError anyway.

[Answer]: A - Retry on any exception.

---

## Question 4: Duration measurement with retries
The function returns `duration` in seconds. Should this include the wait time between retry attempts?

**Options:**
- A. Yes, include all wait time - measure total time the caller waits (recommended)
- B. No, measure only the sum of actual API call times
- C. Return both total duration and pure call time
- D. Other (please describe)

**Recommendation:** A - Include all wait time. From the user's perspective (and LangSmith's), what matters is how long `call_gemini()` took from start to finish, including retries. This matches real-world observability needs.

[Answer]: A - Include all wait time.

---

## Question 5: GeminiAPIError message content
When all 3 retry attempts fail, what should the GeminiAPIError message say?

**Options:**
- A. "Gemini API failed after 3 attempts" (recommended)
- B. Include the last exception's message in the error
- C. Include a generic message like "Service unavailable"
- D. Other (please describe)

**Recommendation:** A - A simple, clear message. The handler catches this and shows the user a friendly message, so the error message is mainly for logging. Detailed error info can go to logs, not the exception message.

[Answer]: A - A simple, clear message.

---

## Assumptions

Based on the task description and code review, I'm assuming:

1. **The API key is already in `.env`** and valid - we won't validate it in the code
2. **The tenacity library is already installed** - it's listed in pyproject.toml dependencies
3. **Response structure is reliable** - when Gemini succeeds, `response.text` and `response.usage_metadata` are always present (the tests confirm this)
4. **The @traceable decorator stays** - it's marked as "given" and handles LangSmith integration
5. **System instruction format** - passing it via `GenerateContentConfig(system_instruction=...)` is the correct SDK pattern

---

Please answer the questions above and confirm the assumptions are correct. Once I have your answers, I'll write the full requirements document.
