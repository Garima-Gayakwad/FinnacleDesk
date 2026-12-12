# Code Generation Plan - Module 2

## Implementation Steps

### File 1: `build_index.py` - `split_into_rules(text)`

- [x] **Step 1:** Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get match objects with positions and groups

- [x] **Step 2:** For each match, extract `rule_id` from group 1 and `title` from group 2

- [x] **Step 3:** Calculate text boundaries - start position is after the heading line (match.end()), end position is the start of the next heading (or end of text if this is the last rule)

- [x] **Step 4:** Extract the rule's text using slice `text[start:end]` and trim whitespace with `.strip()`

- [x] **Step 5:** Build `full_content` as `f"{rule_id} {title}\n\n{text}"` (the format that will be embedded)

- [x] **Step 6:** Append dict with all four fields to results list

- [x] **Step 7:** Return the complete list of rules

---

### File 2: `handbook_search.py` - `search(question)`

- [x] **Step 8:** Call `embed_question(question)` to get the question vector

- [x] **Step 9:** Call `open_collection()` to get the ChromaDB collection

- [x] **Step 10:** Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=['metadatas', 'distances'])`

- [x] **Step 11:** Extract results - Chroma returns lists of lists, so access first element: `ids[0]`, `distances[0]`, `metadatas[0]`

- [x] **Step 12:** Build passages list by iterating over zipped results, creating a dict for each with metadata fields plus calculated score

- [x] **Step 13:** Calculate score as `max(0.0, min(1.0, 1 - distance))` to clamp to [0, 1] range

- [x] **Step 14:** Return passages list (already sorted best-first by Chroma)

---

### File 3: `handbook_search.py` - `found_rule_ids(reply, passages)`

- [x] **Step 15:** Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply text

- [x] **Step 16:** Create a set of rule IDs from passages: `{p["rule_id"] for p in passages}`

- [x] **Step 17:** Filter reply IDs to keep only those in the passages set, preserving order (use a seen set to track first occurrence)

- [x] **Step 18:** Return the filtered list

---

## Testing sequence

After completing all steps above:

- [x] **Step 19:** Run `uv run pytest tests/test_module2.py -v` and verify all tests pass

- [x] **Step 20:** Run `uv run build_index.py` and verify output ends with "Rules indexed: 12"

- [x] **Step 21:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 appears in citations

- [x] **Step 22:** Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify FIN-099 does NOT appear in citations

- [x] **Step 23:** Run `uv run check.py` and verify all 8 checks pass
