# Module 2 Execution Plan

## Files to change

### 1. `build_index.py`
**Change:** Fill in the body of `split_into_rules(text)` function (currently raises `NotImplementedError`)

**What it does:** Parse the cleaned handbook text and extract each rule as a separate passage. Use the given `RULE_ID_PATTERN` to find headings like `### **FIN-001 Meals**`, extract the rule ID and title from the regex groups, and capture the text from after the heading to the next heading (or end of file).

**Return:** List of dicts with keys: `rule_id`, `title`, `text`, `full_content`

---

### 2. `handbook_search.py`
**Change:** Fill in the bodies of two functions (both currently raise `NotImplementedError`)

#### a) `search(question)` 
**What it does:** Take a question string, convert it to a vector using the given `embed_question()`, query the Chroma collection from `open_collection()`, and return the TOP_K (5) closest passages.

**Return:** List of dicts with keys: `rule_id`, `title`, `text`, `source`, `score` (sorted best-first by score)

#### b) `found_rule_ids(reply, passages)`
**What it does:** Extract all rule IDs mentioned in the reply text using the given `RULE_ID` regex, filter them to keep only IDs that appear in the passages list, and preserve the order they first appear in the reply.

**Return:** List of rule ID strings (e.g., `["FIN-001", "FIN-003"]`)

---

## Files that will NOT change

The following are given and already work:
- `build_index.py`: everything except the body of `split_into_rules()` - the download, cleaning, embedding (`embed_passages`), and ChromaDB storage (`build_index`) all stay as-is
- `handbook_search.py`: the helpers `open_collection()` and `embed_question()`, the constants `TOP_K` and `RULE_ID` regex pattern
- `handler.py`: the message handler that orchestrates the search and builds the response
- `main.py`: the FastAPI server
- `ask.py`: the CLI tool
- `check.py`: the validation script
- `gemini_client.py`: the Gemini API call from Module 1
- `ui/`: the chat page HTML and JavaScript
- `tests/test_module2.py`: the locked test file (we can add new tests in a separate file if needed)
- `handbook/finance-policy.md`: the saved handbook
- `pyproject.toml`: dependencies stay pinned, especially `chromadb==1.5.9`

---

## Tests to run

After implementation, run these commands in order:

1. **`uv run pytest tests/test_module2.py`** - All unit tests must pass (the live test is skipped)
   - Verifies splitting produces 12 rules with correct structure
   - Verifies search returns passages sorted by score with all fields
   - Verifies filtering removes made-up rule IDs

2. **`uv run build_index.py`** - Must end with "Rules indexed: 12"
   - Downloads handbook (or uses saved copy)
   - Cleans and splits into rules
   - Embeds each rule with Gemini
   - Stores in ChromaDB

3. **`uv run ask.py "What is my meal limit?" --as E012`** - Must cite FIN-001
   - Tests the full flow: search → Gemini → citations
   - Verify citations list shows only rules mentioned in the reply

4. **`uv run ask.py "What does rule FIN-099 say?" --as E012`** - Must NOT cite FIN-099
   - Tests that made-up rule IDs are filtered out
   - FIN-099 doesn't exist, so it shouldn't appear in citations

5. **`uv run check.py`** - All 8 checks must pass
   - Includes the new "Handbook Index (Module 2)" check

---

## What we will NOT do

- Change the embedding model or task types (staying with `gemini-embedding-2`, `RETRIEVAL_DOCUMENT` for passages, `RETRIEVAL_QUERY` for questions)
- Add caching for search results
- Change the TOP_K value or make it configurable
- Add any new files except possibly an optional test file
- Modify how `handler.py` builds the context or formats the prompt for Gemini
- Change the ChromaDB distance metric (staying with cosine)
- Add any new endpoints to the API
