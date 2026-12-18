# Requirements - Module 2: RAG over the Handbook

## Goal

Implement three functions that enable retrieval-augmented generation (RAG): split the handbook into searchable rules, search for relevant rules by semantic similarity, and filter AI citations to show only rules the search actually found (preventing hallucinated sources).

## Functional Requirements

### FR1: Split Handbook into Rules
Implement `split_into_rules(text)` in `build_index.py` to parse the cleaned handbook markdown into individual rule passages.

**Input:** Cleaned handbook text with headings like `### FIN-001 Meals`

**Output:** List of dicts in handbook order, each with:
- `rule_id`: The rule ID (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content from end of heading to start of next heading (or end of file), with surrounding whitespace trimmed
- `full_content`: Formatted as `f"{rule_id} {title}\n\n{text}"` (the text that gets embedded)

**Rules:**
- Use the given `RULE_ID_PATTERN` regex to find headings: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`
- Each rule's text runs from its heading to the next heading (or end of file for the last rule)
- If a heading has no content before the next heading, store empty string ""
- Trim whitespace from text after extraction

**Test:** Unit test verifies 12 rules are extracted, FIN-001 contains "2,500" but not "FIN-003", and full_content starts with "FIN-001 Meals"

### FR2: Search for Relevant Rules
Implement `search(question)` in `handbook_search.py` to find the TOP_K (5) most relevant handbook passages.

**Input:** Question string (e.g., "What is my meal limit?")

**Output:** List of dicts, best match first (up to TOP_K), each with:
- `rule_id`, `title`, `text`, `source`: From the passage's metadata
- `score`: Relevance score from 0 to 1, calculated as `max(0, min(1, 1 - cosine_distance))`

**How it works:**
1. Convert question to embedding vector using `embed_question(question)`
2. Open the ChromaDB collection using `open_collection()`
3. Query the collection with the question embedding to get TOP_K results
4. For each result, calculate score = 1 - cosine_distance, clamped to [0, 1]
5. Return passages sorted best first (highest score first)
6. Return empty list [] if no passages match
7. Let `open_collection()` errors propagate (don't catch FileNotFoundError)

**Test:** Unit test with fake embedder verifies FIN-003 comes first (best match), scores are sorted descending, all scores in [0, 1], and all required fields present.

### FR3: Filter Citations to Real Rule IDs
Implement `found_rule_ids(reply, passages)` in `handbook_search.py` to extract only rule IDs that the search actually found.

**Input:**
- `reply`: Gemini's reply text (may cite rules)
- `passages`: The list of passage dicts from `search()`

**Output:** List of rule IDs (strings) that:
1. Appear in the reply text (matched by regex `r"\b[A-Z]+-\d{3}\b"`, case-sensitive)
2. AND exist in the passages list (by checking passage["rule_id"])
3. Each ID appears once, in order of first mention in the reply
4. Plain Python only - no AI call

**Purpose:** Prevent hallucinated rule IDs (like FIN-099) from appearing as sources. Only show rules the search actually retrieved.

**Test:** Unit test verifies FIN-099 (made-up) is filtered out even though reply mentions it, while FIN-001 (found by search) is kept. Handler test verifies confidence level is "verified" when citations exist.

## Guardrails

### G1: Preserve Rule Boundaries
Each rule must contain only its own text, not the next rule's content.

**How enforced:** 
- Text extraction stops at the next heading match
- Tests verify FIN-001's text doesn't contain "FIN-003"

**Test:** Unit test checks that one rule's text doesn't include the next rule's content.

### G2: Score Range [0, 1]
Search scores must be between 0 and 1, where 1 is perfect match and 0 is completely dissimilar.

**How enforced:**
- Calculate `1 - cosine_distance` (cosine similarity)
- Clamp with `max(0, min(1, calculated_score))`
- ChromaDB uses cosine distance where 0 = identical, 2 = opposite

**Test:** Unit test verifies all scores are in [0, 1] range and closest match has score > 0.99.

### G3: No Hallucinated Sources
A rule ID that appears in the AI reply but wasn't found by the search must never appear as a citation.

**How enforced:**
- `found_rule_ids()` checks each ID against passages list
- Only return IDs that exist in `passage["rule_id"]` for some passage
- Use plain Python regex matching, no AI call

**Test:** Unit test and handler test verify FIN-099 (not in passages) is filtered out even when Gemini mentions it.

### G4: Don't Change Given Code
Only modify the three function bodies. Don't change:
- Download, cleaning, or embedding logic in `build_index.py`
- `open_collection()` or `embed_question()` in `handbook_search.py`
- `handler.py`, `main.py`, `ui/`
- Locked test file `tests/test_module2.py`
- Library versions (keep `chromadb==1.5.9`)

**How enforced:** Code review during execution plan confirms scope.

**Test:** Execution plan checklist confirms only three function bodies changed.

## Success Criteria

The module is complete when these five outputs are verified:

1. **Unit tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (live test skipped)
2. **Index builds:** `uv run build_index.py` ends with "Rules indexed: 12"
3. **Real query works:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and citations list only rules the reply names
4. **Hallucination blocked:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. **All checks pass:** `uv run check.py` prints PASS for every check
