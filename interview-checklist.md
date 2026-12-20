# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Module 1:** The architecture has a browser chat page, a FastAPI server in `main.py`, a `handle()` function in `handler.py`, and `gemini_client.py` for Gemini API calls. These parts separate HTTP/UI handling from AI calls and make the chat flow easy to trace. **Module 3b:** The full architecture adds a LangGraph agent and MCP tool server, using a model step, tool step, and routing edge.

2. **Module 1:** The answer is checked against the real Gemini response and usage metadata: `test_module1.py` verifies that 12 input and 5 output tokens become a total of 17. **Module 2:** `handbook_search.found_rule_ids()` keeps only rule IDs returned by the search and removes made-up IDs such as `FIN-099`; `handler.py` marks a citation as verified only when its score is at least `0.7`.

3. **Module 3b:** The agent cannot act on another employee's claims. `guard.py` refuses text containing another employee's staff ID before the AI call, and the claims tool receives the protected `_meta.asker_id` value instead of an employee-ID tool argument. **Module 5:** Manager decisions are restricted to signed links in `links.py`, and `record_decision()` changes a claim only with a guarded `UPDATE` while its status is `manager_review`; the row count makes only the first click succeed.

4. **Module 1:** `gemini_client.py` retries a failed Gemini call at most 3 times, and each later attempt waits longer through exponential backoff. If all 3 attempts fail, `GeminiAPIError` is raised and `handler.py` returns an apology instead of pretending the AI answered.

5. **Module 1:** The model receives the current question and a system instruction, not private employee details read from the chat message. `main.py` obtains employee context separately, and API keys stay in `.env` rather than source code. **Module 2:** The model is also given only the top handbook passages found by the search, with instructions to answer from them and cite real rule IDs.

6. **Module 1:** The retry waits use exponential backoff, so the delay increases and gives an overloaded service time to recover. **Module 2:** The handbook uses embedded vectors, cosine similarity, and `TOP_K = 5` to keep the five closest passages. A set of retrieved rule IDs supports direct membership checks and removes made-up citations.

**Module 4:** Duplicate claims use a set of normalized `(vendor, expense_date)` pairs for constant-time lookup. **Module 5:** Approval links use HMAC-SHA256 with a 64-character signature, and the conditional SQL `UPDATE` makes exactly one click succeed.

7. **Module 1:** The test suite uses 17 fake tokens for one call: 12 input and 5 output. The chat response exposes `usage`, and the AI step reports call seconds, making cost and latency visible. **Module 2:** Search is one retriever step followed by one AI call, with separate search and AI seconds plus a citation score.

**Module 3b:** A tool-using answer can require multiple AI calls because the graph can return to the model after a tool step, with a maximum of 4 AI calls.

8. **Module 1:** I built `gemini_client.py`, the FastAPI chat flow, retries, usage reporting, and my own tests. The starter provided the tracing, FastAPI and UI shell, and test structure. **Module 2:** I would point to `handbook_search.py`, `build_index.py`, and the 12-rule handbook, plus the fake and live tests. I can distinguish code I completed from code supplied by the facilitator and use Git tags or LangSmith traces only if they are available.

I can distinguish code I completed from code supplied by the facilitator. I can show Git tags and LangSmith traces as evidence for the final script if they have been created.

I am keeping Git tags and LangSmith traces as evidence for the final script, and I will distinguish code I personally completed from code the facilitator supplied.
