# Module 2 Test Report

**Date:** 2026-12-12T16:37:31Z

## Summary
All implementation complete and all tests passing. The three functions (`split_into_rules`, `search`, and `found_rule_ids`) correctly implement RAG over the handbook.

## Test Results

### 1. Unit Tests (Step 19)
**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ PASS

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Garima Gayakwad\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items
collected 7 items

tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.22s =========================
```

**Analysis:** All 6 unit tests pass. The 1 skipped test is the live test (requires RUN_LIVE=1).

---

### 2. Build Index (Step 20)
**Command:** `uv run build_index.py`

**Result:** ✅ PASS - Output ends with "Rules indexed: 12"

```
2026-12-12 16:33:12,861 - __main__ - INFO - ============================================================
2026-12-12 16:33:12,861 - __main__ - INFO - ✓ Index building complete!
2026-12-12 16:33:12,861 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 16:33:12,861 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 16:33:12,861 - __main__ - INFO -   - Rules indexed: 12
2026-12-12 16:33:12,861 - __main__ - INFO - ============================================================
```

**Analysis:** The handbook was successfully split into 12 rules, embedded with Gemini, and stored in ChromaDB.

---

### 3. Real Question - FIN-001 (Step 21)
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ PASS - FIN-001 cited correctly

**Reply excerpt:**
```
"reply": "Based on the FinWorks handbook, your meal limit depends on your grade, which is set out in HR-017 (FIN-001). The limits per meal (the whole bill) are:\n\n* **Grade 1:** ₹1,500 (FIN-001)\n* **Grade 2:** ₹2,000 (FIN-001)\n* **Grade 3:** ₹2,500 (FIN-001)"
```

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
]
```

**Confidence:**
```json
"confidence": {
  "level": "verified",
  "score": 0.71
}
```

**Analysis:** 
- ✅ FIN-001 appears in citations list
- ✅ Only rules mentioned in the reply are shown as citations
- ✅ Confidence level is "verified" (score >= 0.7)
- ✅ Handbook search completed in 1.02s

---

### 4. Made-up Rule - FIN-099 (Step 22)
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ PASS - FIN-099 NOT cited

**Reply:**
```
"reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team."
```

**Citations:** (None - key is absent from response)

**Confidence:**
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Analysis:**
- ✅ FIN-099 does NOT appear in citations (citations key is absent)
- ✅ Reply correctly states the rule is not covered
- ✅ Confidence level is "unsure" because no rule was cited
- ✅ This proves `found_rule_ids()` correctly filters out made-up rules

---

### 5. System Checks (Step 23)
**Command:** `uv run check.py`

**Result:** ✅ PASS - All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

**Checks passed:**
1. ✅ All .env settings have values
2. ✅ GET / returns the chat page
3. ✅ GET /api/employees returns staff list
4. ✅ POST /api/chat returns reply, steps, usage
5. ✅ Gemini answers test question
6. ✅ LangSmith tracing is configured
7. ✅ handle() returns a reply
8. ✅ Handbook index exists (Module 2)

---

## Implementation Summary

### What works

**`split_into_rules()` in `build_index.py`:**
- Uses `RULE_ID_PATTERN.finditer()` to find all rule headings
- Extracts rule_id and title from regex groups
- Correctly calculates text boundaries (from end of heading to start of next heading)
- Returns list of dicts with rule_id, title, text, and full_content
- Successfully splits the handbook into exactly 12 rules

**`search()` in `handbook_search.py`:**
- Embeds the question using `embed_question()`
- Queries ChromaDB with TOP_K=5 results
- Calculates score as `1 - distance`, clamped to [0, 1]
- Returns passages sorted best-first with all required fields
- Search completes in ~0.7-1.0 seconds

**`found_rule_ids()` in `handbook_search.py`:**
- Extracts all rule IDs from reply using RULE_ID regex
- Filters to keep only IDs that appear in passages
- Preserves first-mention order from the reply
- Prevents made-up rules (like FIN-099) from appearing as sources

### How the RAG flow works

1. **User asks a question** (e.g., "What is my meal limit?")
2. **Handbook search** (`search()`):
   - Question is embedded into a vector
   - ChromaDB finds the 5 closest rule passages by cosine similarity
   - Each passage gets a score from 0 to 1
3. **Context building** (handler.py):
   - The 5 passages are formatted as "HANDBOOK PASSAGES" context
   - Context + question sent to Gemini
4. **Gemini generates answer**:
   - Uses only the provided passages
   - Cites rule IDs when referencing rules
5. **Citation filtering** (`found_rule_ids()`):
   - Only rule IDs that appear in BOTH the reply AND the search results are shown
   - Made-up IDs (like FIN-099) are filtered out
6. **Confidence calculation** (handler.py):
   - "verified": cited rules match with score >= 0.7
   - "partial": cited rules match with score < 0.7
   - "unsure": no rules cited

This ensures the finance team can verify every answer against the actual handbook.

## Conclusion

✅ All success criteria met:
1. Unit tests pass (6 passed, 1 skipped)
2. Build index shows "Rules indexed: 12"
3. Real question cites FIN-001 correctly
4. Made-up rule FIN-099 is not cited
5. All system checks pass (8/8)

The module is complete and ready for use.
