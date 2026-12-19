# Execution Plan - Module 2: RAG over the Handbook

## Overview

Implement three functions to enable retrieval-augmented generation: parse the handbook into searchable rules, search for relevant rules by semantic similarity, and filter AI citations to prevent hallucinated sources.

## Files to Modify

### 1. `build_index.py`
**What changes:** Fill in the body of `split_into_rules(text)` function (currently raises NotImplementedError).

**Why:** This function parses the cleaned handbook markdown into individual rule dicts that can be embedded and stored in ChromaDB.

**What stays the same:**
- All imports and constants (including RULE_ID_PATTERN)
- download_handbook(), clean_markdown(), embed_passages(), build_index(), main()
- The function signature and docstring

### 2. `handbook_search.py`
**What changes:** Fill in the bodies of two functions:
- `search(question)` - Query ChromaDB for TOP_K relevant passages
- `found_rule_ids(reply, passages)` - Filter rule IDs to only those the search found

**Why:** These functions enable the RAG flow: search finds relevant context, found_rule_ids prevents hallucinated citations.

**What stays the same:**
- All imports and constants (TOP_K, RULE_ID pattern)
- open_collection(), embed_question()
- Helper functions like _fix_windows_stream_limit()
- The function signatures and docstrings

### 3. No Other Files Modified
**What stays the same:**
- handler.py (uses our functions but doesn't change)
- main.py, ask.py, check.py, ui/
- tests/test_module2.py (locked test file)
- pyproject.toml (library versions)

## Work Units

### Unit 1: Implement split_into_rules() in build_index.py

**Steps:**
1. Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
2. For each match, extract rule_id (group 1) and title (group 2)
3. Extract text from end of current heading to start of next heading (or end of file)
4. Trim whitespace from the extracted text
5. Build full_content as `f"{rule_id} {title}\n\n{text}"`
6. Return list of dicts with rule_id, title, text, full_content

**Approach:** Use regex matches to find heading positions, then slice text between consecutive headings.

### Unit 2: Implement search() in handbook_search.py

**Steps:**
1. Call `embed_question(question)` to get the question embedding
2. Call `open_collection()` to get the ChromaDB collection
3. Query the collection with query_embeddings=[embedding], n_results=TOP_K
4. Extract results from the query response (ids, distances, metadatas)
5. For each result, calculate score = max(0, min(1, 1 - distance))
6. Build passage dicts with rule_id, title, text, source (from metadata) and score
7. Return passages sorted by score descending (best first)

**Approach:** ChromaDB's query() returns dict with lists. We'll iterate through results and build passage dicts with calculated scores.

### Unit 3: Implement found_rule_ids() in handbook_search.py

**Steps:**
1. Extract all rule IDs mentioned in the reply using RULE_ID.findall(reply)
2. Build a set of rule IDs present in passages: {p["rule_id"] for p in passages}
3. Filter mentioned IDs to keep only those in the passages set
4. Preserve order of first mention (use dict.fromkeys() to deduplicate while preserving order)
5. Return list of filtered rule IDs

**Approach:** Plain Python - regex findall for IDs in reply, set intersection to filter, preserve order with dict.fromkeys().

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` - All tests should pass (live test skipped)
2. **Build index:** `uv run build_index.py` - Should end with "Rules indexed: 12"
3. **Real query test:** `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001
4. **Hallucination test:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - Should show no citation for FIN-099
5. **Full check:** `uv run check.py` - All checks should pass

## What We Will NOT Do

- Not modifying download, cleaning, or embedding logic
- Not changing open_collection() or embed_question()
- Not modifying handler.py or other given files
- Not changing library versions or adding dependencies
- Not adding logging of API keys
- Not creating additional helper functions beyond the three required
