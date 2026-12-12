# Code Generation Plan - Module 1

This plan breaks down the implementation of `call_gemini()` into checkboxed steps. Each checkbox will be ticked as the step is completed.

## Step 1: Set up timing measurement
- [x] Add `start_time = time.time()` at the beginning of the function to record when the call starts
- [x] This will be used at the end to calculate total duration including retries

**Why:** The function must return `duration` in seconds. We capture the start time first so we measure everything including retry waits.

## Step 2: Create the retry-decorated helper function
- [x] Define an inner function `_call_with_retry()` inside `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This helper will contain just the API call logic that can fail and needs retrying

**Why:** Separating the retryable API call into a helper keeps the retry logic clean. The decorator handles the 3 attempts and exponential backoff (1s, 2s, 4s waits) automatically.

## Step 3: Initialize Gemini client and make API call
- [x] Inside `_call_with_retry()`, create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object from the helper function

**Why:** This is the actual Gemini API call following the required pattern. The `GenerateContentConfig` passes the system instruction correctly, and we use the existing `MODEL_NAME` constant.

## Step 4: Call the helper with error handling
- [x] Wrap the call to `_call_with_retry()` in a try-except block
- [x] In the except clause, catch any exception and raise `GeminiAPIError("Gemini API failed after 3 attempts")`
- [x] Store the successful response in a variable for further processing

**Why:** After tenacity exhausts all 3 retry attempts, it re-raises the last exception. We catch this and convert it to our custom `GeminiAPIError` that the handler expects.

## Step 5: Extract token counts from response
- [x] Read `response.usage_metadata.prompt_token_count` and store as `input_tokens`
- [x] Read `response.usage_metadata.candidates_token_count` and store as `output_tokens`
- [x] Read `response.usage_metadata.total_token_count` and store as `total_tokens`
- [x] Create the usage dict: `{"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

**Why:** These are the real token counts from Gemini that LangSmith needs for cost tracking. We must read them from the response, never estimate them.

## Step 6: Extract reply text
- [x] Get the reply text with `reply = response.text if hasattr(response, 'text') else ""`
- [x] Or use `reply = getattr(response, 'text', "")` for safety

**Why:** Normally Gemini includes `.text`, but we handle the edge case where it might be missing by defaulting to an empty string as specified in the requirements.

## Step 7: Calculate duration and return result
- [x] Calculate elapsed time: `duration = time.time() - start_time`
- [x] Build and return the result dict: `{"reply": reply, "usage_metadata": usage_dict, "duration": duration}`

**Why:** Duration includes all retries and waits, giving the caller accurate timing. The dict structure matches what the handler and tests expect.

## Step 8: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")` since we've implemented the function

**Why:** This placeholder was there to signal the function wasn't complete. Now it is.

---

**Total steps:** 8  
**Estimated complexity:** Low - straightforward API integration with retry decorator  
**Key libraries used:** `time` (timing), `tenacity` (retry), `genai` (Gemini client), `types` (config)
