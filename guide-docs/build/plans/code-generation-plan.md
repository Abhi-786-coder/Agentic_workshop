# Code Generation Plan - Module 2: RAG over the Handbook

## Implementation Steps

### Step 1: Implement split_into_rules() - Find all headings
- [x] Remove the `raise NotImplementedError()` line
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches (rule headings)
- [x] Convert matches to a list so we can access them by index
- [x] Handle edge case: if no matches found, return empty list []

**Why finditer():** Returns match objects with positions, which we need to extract text between headings.

### Step 2: Implement split_into_rules() - Extract each rule's data
- [x] Loop through matches with enumeration to get index
- [x] For each match, extract rule_id = match.group(1) and title = match.group(2)
- [x] Find text start position: match.end() (right after the heading)
- [x] Find text end position: next match's start() if exists, else len(text)
- [x] Extract text slice: text[start:end]
- [x] Trim whitespace: text.strip()
- [x] Build full_content: f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list

**Why slice between matches:** Each rule's text is everything from its heading to the next heading, which naturally prevents rule boundaries from overlapping.

### Step 3: Implement split_into_rules() - Return results
- [x] Return the list of rule dicts
- [x] Verify return type matches docstring: list[dict]

### Step 4: Implement search() - Get embedding and collection
- [x] Remove the `raise NotImplementedError()` line
- [x] Call `embedding = embed_question(question)` to convert question to vector
- [x] Call `collection = open_collection()` to get the ChromaDB collection
- [x] Don't catch exceptions - let open_collection() errors propagate

**Why not catch errors:** Per requirements, if index doesn't exist, the FileNotFoundError should propagate so the caller knows the index needs to be built.

### Step 5: Implement search() - Query ChromaDB
- [x] Call `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Check if results are empty: if no ids or empty lists, return []
- [x] Extract from results dict: ids[0], distances[0], metadatas[0] (ChromaDB wraps in nested lists)

**ChromaDB query structure:** Returns `{"ids": [[...]], "distances": [[...]], "metadatas": [[...]], "documents": [[...]]}` where the outer list is for multiple queries (we have one).

### Step 6: Implement search() - Build passage dicts with scores
- [x] Loop through results using zip(ids, distances, metadatas)
- [x] For each result, calculate score = 1 - distance
- [x] Clamp score: score = max(0, min(1, score))
- [x] Build passage dict with:
  - rule_id: metadata["rule_id"]
  - title: metadata["title"]
  - text: metadata["text"]
  - source: metadata["source"]
  - score: calculated score
- [x] Append to passages list

**Why clamp:** Prevents unexpected negative scores or scores > 1 from breaking the UI's confidence calculations.

### Step 7: Implement search() - Sort and return
- [x] Sort passages by score descending: sorted(passages, key=lambda p: p["score"], reverse=True)
- [x] Return sorted passages list
- [x] Verify this returns empty list [] when no passages match

### Step 8: Implement found_rule_ids() - Extract IDs from reply
- [x] Remove the `raise NotImplementedError()` line
- [x] Use `RULE_ID.findall(reply)` to find all rule ID matches in the reply
- [x] This gives us a list of rule IDs mentioned by Gemini (may include hallucinations)

**Why findall():** Simple way to extract all occurrences of the RULE_ID pattern from the text.

### Step 9: Implement found_rule_ids() - Filter to real IDs only
- [x] Build set of valid rule IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Filter mentioned IDs: keep only those in valid_ids
- [x] Preserve order and remove duplicates: use `list(dict.fromkeys(filtered_ids))`
- [x] Return the filtered list

**Why dict.fromkeys():** Preserves insertion order (Python 3.7+) while removing duplicates. Mentioned IDs are already in order from findall(), and dict.fromkeys() keeps first occurrence.

### Step 10: Implement found_rule_ids() - Ensure correctness
- [x] Verify no AI call is made (plain Python only)
- [x] Verify case-sensitive matching (RULE_ID pattern uses [A-Z])
- [x] Verify each ID appears at most once in result
- [x] Return empty list if no matches or no passages

## Code Structure Overview

```python
# build_index.py
def split_into_rules(text: str) -> list[dict]:
    """Split handbook into rules."""
    # Step 1: Find all headings
    matches = list(RULE_ID_PATTERN.finditer(text))
    if not matches:
        return []
    
    rules = []
    # Step 2: Extract each rule
    for i, match in enumerate(matches):
        rule_id = match.group(1)
        title = match.group(2)
        
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        
        text_content = text[start:end].strip()
        full_content = f"{rule_id} {title}\n\n{text_content}"
        
        rules.append({
            "rule_id": rule_id,
            "title": title,
            "text": text_content,
            "full_content": full_content
        })
    
    # Step 3: Return
    return rules


# handbook_search.py
def search(question: str) -> List[dict]:
    """Search for TOP_K relevant passages."""
    # Step 4: Get embedding and collection
    embedding = embed_question(question)
    collection = open_collection()
    
    # Step 5: Query ChromaDB
    results = collection.query(query_embeddings=[embedding], n_results=TOP_K)
    
    if not results["ids"] or not results["ids"][0]:
        return []
    
    ids = results["ids"][0]
    distances = results["distances"][0]
    metadatas = results["metadatas"][0]
    
    # Step 6: Build passages with scores
    passages = []
    for rule_id, distance, metadata in zip(ids, distances, metadatas):
        score = max(0, min(1, 1 - distance))
        passages.append({
            "rule_id": metadata["rule_id"],
            "title": metadata["title"],
            "text": metadata["text"],
            "source": metadata["source"],
            "score": score
        })
    
    # Step 7: Sort and return
    return sorted(passages, key=lambda p: p["score"], reverse=True)


def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    """Filter rule IDs to only those search found."""
    # Step 8: Extract IDs from reply
    mentioned_ids = RULE_ID.findall(reply)
    
    # Step 9: Filter to real IDs only
    valid_ids = {p["rule_id"] for p in passages}
    filtered = [id for id in mentioned_ids if id in valid_ids]
    
    # Step 10: Remove duplicates, preserve order
    return list(dict.fromkeys(filtered))
```

## Verification After Implementation

1. Run unit tests: `uv run pytest tests/test_module2.py`
2. Build index: `uv run build_index.py`
3. Test real query: `uv run ask.py "What is my meal limit?" --as E012`
4. Test hallucination blocking: `uv run ask.py "What does rule FIN-099 say?" --as E012`
5. Run full checks: `uv run check.py`
