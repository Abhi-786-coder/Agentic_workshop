# Requirements Verification Questions - Module 2

## Question 1: Rule Text Boundaries
When extracting a rule's text, what happens at the end of the handbook (after the last rule)?

**Options:**
- A. The last rule's text runs to the end of the file (recommended)
- B. The last rule's text should be empty
- C. Stop before any trailing whitespace or empty lines
- D. Other (please describe)

**Recommendation:** A
**Why:** The pattern is consistent - a rule's text runs from its heading to the next heading (or end of file for the last rule). Whitespace trimming happens after extraction.

[Answer]: A

---

## Question 2: Score Calculation Edge Cases
What if Chroma returns a negative distance or a distance greater than 2 (the max for cosine)?

**Options:**
- A. Clamp the score to [0, 1] range: max(0, min(1, 1 - distance)) (recommended)
- B. Let it be negative or > 1 and let the caller handle it
- C. Raise an error
- D. Other (please describe)

**Recommendation:** A
**Why:** The requirement says "score from 0 to 1, kept between 0 and 1". Clamping handles any unexpected values gracefully and prevents bad data from breaking the UI.

[Answer]: A

---

## Question 3: Rule ID Matching in Reply
Should `found_rule_ids()` match rule IDs case-sensitively?

**Options:**
- A. Case-sensitive only: FIN-001 matches, fin-001 doesn't (recommended)
- B. Case-insensitive: both FIN-001 and fin-001 match
- C. Normalize to uppercase before matching
- D. Other (please describe)

**Recommendation:** A
**Why:** The RULE_ID pattern and the handbook both use uppercase (FIN-001, AUTO-001). Gemini should cite them correctly. Case-sensitive matching is simpler and matches the actual format.

[Answer]: A

---

## Question 4: Duplicate Rule IDs in Reply
If the reply mentions the same rule ID multiple times (e.g., "FIN-001... and FIN-003... see also FIN-001"), should it appear once or twice in the result?

**Options:**
- A. Each ID appears once, in order of first mention (recommended)
- B. Each ID can appear multiple times
- C. Each ID appears once, but in order of last mention
- D. Other (please describe)

**Recommendation:** A
**Why:** The requirement says "in the order the reply first names them". The handler uses this list to build citations, so each rule should appear once to avoid duplicate citation entries.

[Answer]: A

---

## Question 5: Empty Search Results
What should `search()` return if the index is empty or no passages match?

**Options:**
- A. Return an empty list [] (recommended)
- B. Raise an exception
- C. Return a list with a placeholder message
- D. Other (please describe)

**Recommendation:** A
**Why:** An empty list is a natural Python way to represent "no results". The handler already checks `if passages:` and handles the empty case gracefully.

[Answer]: D - Return [] when no passages match. Let open_collection() errors propagate (don't catch them).

---

## Question 6: Rule Text with No Content
What if a rule heading is followed immediately by another heading with no text in between?

**Options:**
- A. Store an empty string "" as the rule's text (recommended)
- B. Skip that rule entirely
- C. Use a placeholder like "[No content]"
- D. Other (please describe)

**Recommendation:** A
**Why:** Every heading in the handbook should become a rule. An empty text is valid - it accurately represents that the rule has no content. The embedder and search will handle it.

[Answer]: A

---

## Assumptions

1. **Handbook Format:** The handbook follows the given format: `### **RULE-ID Title**` for headings, with rule text as paragraphs between headings.

2. **RULE_ID_PATTERN:** The given regex `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'` correctly matches all rule headings. We'll use `finditer()` to find all matches.

3. **ChromaDB Query:** The `collection.query()` method returns a dict with keys `ids`, `distances`, `metadatas`, and `documents`, where each is a list (possibly nested for multiple queries).

4. **Embedding Dimensions:** Gemini's embedding model returns vectors with consistent dimensions. ChromaDB handles the vector comparison.

5. **TOP_K Availability:** ChromaDB will return up to TOP_K results. If the index has fewer than TOP_K rules, it returns all available rules.

6. **Rule ID Format:** All rule IDs follow the pattern: uppercase letters, hyphen, three digits (e.g., FIN-001, AUTO-001, HR-017). The RULE_ID regex in `handbook_search.py` matches this.

