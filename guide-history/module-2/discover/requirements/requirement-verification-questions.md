# Requirement Verification Questions - Module 2

## Assumptions
1. The handbook format is fixed: each rule starts with `### **RULE-ID Title**` as shown in the saved handbook.
2. Chroma returns cosine distances in the range [0, 2], where 0 means identical vectors.
3. The existing `handler.py` already calls the three functions correctly and handles the response structure.
4. Rule IDs follow the pattern: capital letters, hyphen, three digits (e.g., FIN-001, AUTO-001).

## Questions

### Q1: How should `split_into_rules()` handle the handbook text?
**Context:** The handbook has sections with rule headings. We need to extract each rule's ID, title, and text.

A. Use RULE_ID_PATTERN to find headings, extract ID and title from groups 1 and 2, and take text from after the heading to the next heading (or end of file) *(Recommended)*

B. Split by all headings (###) regardless of pattern, and try to extract IDs from each

C. Use a fixed list of expected rule IDs and search for them in the text

D. Other (please describe)

**Reason:** Option A follows the given RULE_ID_PATTERN and matches the test expectations. The pattern already captures the rule ID and title as groups, making extraction clean.

[Answer]: A. Use RULE_ID_PATTERN to find headings, extract ID and title from groups 1 and 2, and take text from after the heading to the next heading (or end of file)

---

### Q2: What should the `score` in search results represent?
**Context:** Chroma returns cosine distance, but the tests expect a score where higher is better, in the range 0 to 1.

A. `score = 1 - distance`, clamped to [0, 1] range *(Recommended)*

B. `score = distance` as returned by Chroma

C. `score = 1 / (1 + distance)` to normalize differently

D. Other (please describe)

**Reason:** Option A follows the task rules: "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." Tests expect scores near 1.0 for close matches.

[Answer]: A. `score = 1 - distance`, clamped to [0, 1] range

---

### Q3: How should `search()` query Chroma?
**Context:** We need to find the TOP_K closest passages. Chroma's query() method can return distances.

A. Call `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=['metadatas', 'distances'])` and build passages from the results *(Recommended)*

B. Call `collection.query()` with just the embedding and default parameters

C. Use `collection.get()` to fetch all documents and manually calculate distances

D. Other (please describe)

**Reason:** Option A gets exactly TOP_K results with their distances and metadata. The include parameter ensures we get distances for scoring and metadata for rule details.

[Answer]: A. Call `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=['metadatas', 'distances'])` and build passages from the results

---

### Q4: How should `found_rule_ids()` filter the reply's mentioned rule IDs?
**Context:** Gemini might mention real rules (like FIN-001) or made-up ones (like FIN-099). We only want to show rules that the search actually found.

A. Use RULE_ID regex to find all IDs in the reply, keep only those in passages, preserve first-mention order from reply *(Recommended)*

B. Return all rule IDs from passages, regardless of what the reply mentions

C. Return only rule IDs that appear in both the reply and passages, sorted alphabetically

D. Other (please describe)

**Reason:** Option A matches the task: "the rule IDs the reply names that the search found, in the order the reply first names them." This prevents showing made-up IDs like FIN-099.

[Answer]: A. Use RULE_ID regex to find all IDs in the reply, keep only those in passages, preserve first-mention order from reply

---

### Q5: Should we validate that exactly 12 rules are found in the handbook?
**Context:** The tests and success criteria expect 12 rules from the handbook.

A. No validation needed - if `split_into_rules()` is correct, it will naturally find 12 rules *(Recommended)*

B. Add an assertion in `split_into_rules()` that exactly 12 rules exist

C. Log a warning if the count is not 12 but continue anyway

D. Other (please describe)

**Reason:** Option A is simpler. The existing `build_index.py` already checks if rules is empty and exits. If we implement the regex correctly, we'll get 12 rules automatically.

[Answer]: A. No validation needed - if `split_into_rules()` is correct, it will naturally find 12 rules

---

### Q6: How should empty or whitespace-only text be handled?
**Context:** A rule's text might be empty if it's the last heading with no content, or if two headings are adjacent.

A. Keep the text as-is after trimming (could be empty string), since the handbook is well-formed *(Recommended)*

B. Skip rules with empty text completely

C. Raise an error if any rule has empty text

D. Other (please describe)

**Reason:** Option A is safest. The handbook format is controlled, and the tests use the saved handbook which is well-formed. No test expects empty rules to be filtered out.

[Answer]: A. Keep the text as-is after trimming (could be empty string), since the handbook is well-formed
