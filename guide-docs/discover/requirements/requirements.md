# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions by retrieving relevant rules from the company handbook instead of relying on Gemini's general knowledge. This is called Retrieval-Augmented Generation (RAG): the system searches for the best handbook passages, gives them to Gemini as context, and shows only rules that were actually found as sources.

## Functional Requirements

### FR1: Parse the handbook into searchable rules
**What:** `split_into_rules(text)` in `build_index.py` extracts individual rules from the handbook text.

**How:** Use the given `RULE_ID_PATTERN` regex to find each rule heading (format: `### **FIN-001 Meals**`). Extract the rule ID from group 1 (e.g., "FIN-001") and title from group 2 (e.g., "Meals"). A rule's text runs from the end of its heading line to the start of the next heading (or end of file), with leading and trailing whitespace trimmed. Return a list of dicts, each with `rule_id`, `title`, `text`, and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"` for embedding).

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` passes, finding exactly 12 rules. `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` confirms FIN-001 has title "Meals", contains "2,500", and doesn't include FIN-003's text.

---

### FR2: Find the closest handbook passages to a question
**What:** `search(question)` in `handbook_search.py` returns the TOP_K (5) most relevant handbook passages for the question.

**How:** Call the given `embed_question(question)` to turn the question into a vector. Call the given `open_collection()` to get the Chroma index. Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=['metadatas', 'distances'])`. For each result, build a dict with `rule_id`, `title`, `text`, `source` (from metadata) and `score` (calculated as `1 - distance`, clamped to [0, 1]). Return the passages sorted best-first (highest score first).

**Why the score calculation:** Chroma returns cosine distance where 0 means identical vectors. We convert this to a similarity score where 1 means perfect match, 0 means completely different. The clamp ensures the score stays in [0, 1] even if distance calculations have small floating-point errors.

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` checks that FIN-003 (the closest match) comes first with score > 0.99. `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` confirms passages are sorted by score (descending) and contain all required fields.

---

### FR3: Show only rule IDs that the search actually found
**What:** `found_rule_ids(reply, passages)` in `handbook_search.py` filters the rule IDs mentioned in Gemini's reply to include only those the search found.

**How:** Use the given `RULE_ID` regex pattern to find all rule IDs mentioned in the reply text. Create a set of rule IDs from the passages list (each passage has a `rule_id` field). Keep only reply IDs that appear in the passages set, preserving the order they first appear in the reply. Return the filtered list.

**Why this matters:** Gemini sometimes invents plausible-sounding rule IDs like FIN-099 that don't exist. The finance team needs to verify every answer against the actual handbook, so showing a made-up rule as a source would break trust.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` checks that FIN-099 (mentioned in reply) is filtered out, keeping only FIN-001 (which was in passages). `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` confirms the full handler flow shows only real rules as citations.

## Guardrails

### G1: Never lose a rule by parsing incorrectly
**Risk:** If `split_into_rules()` stops a rule's text too early or too late, one rule might swallow another's text, or rules might be incomplete.

**Enforcement:** A rule's text runs from the end of its heading to the start of the **next** heading (detected by `RULE_ID_PATTERN.search(text, pos)`), not to the end of the paragraph or section. This ensures clean boundaries. The test `test_each_rule_has_its_id_title_and_text` verifies FIN-001's text doesn't include FIN-003.

### G2: Never show a score outside [0, 1]
**Risk:** Floating-point errors in distance calculations could produce scores slightly below 0 or above 1, confusing the user and breaking the confidence logic in `handler.py`.

**Enforcement:** After calculating `score = 1 - distance`, use `max(0.0, min(1.0, score))` to clamp the value. The test `test_passages_are_best_first_with_all_their_fields` checks that all scores satisfy `0.0 <= s <= 1.0`.

### G3: Never show a made-up rule ID as a source
**Risk:** Gemini might hallucinate rule IDs (e.g., FIN-099). If these appear in the citations list, the finance team can't verify them, breaking the system's trustworthiness.

**Enforcement:** `found_rule_ids()` returns only IDs that appear in both the reply **and** the passages list. The passages come from the actual search, so they're guaranteed to be real. The test `test_a_made_up_rule_is_never_shown_as_a_source` specifically checks that FIN-099 (mentioned in reply but not in search results) doesn't appear in citations.

## Success Criteria

All five checks must pass with real output:

1. **Unit tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (the live test is skipped unless `RUN_LIVE=1`).

2. **Index builds with 12 rules:** `uv run build_index.py` ends with the line "Rules indexed: 12".

3. **Real question cites correct rule:** `uv run ask.py "What is my meal limit?" --as E012` shows FIN-001 in the reply, and the citations list includes FIN-001 (and possibly other rules the reply mentions, but only real ones).

4. **Made-up rule not cited:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 in the response (the reply might mention it, but it won't be in the citations list).

5. **All system checks pass:** `uv run check.py` shows PASS for every line, including the new "Handbook Index (Module 2)" check.
