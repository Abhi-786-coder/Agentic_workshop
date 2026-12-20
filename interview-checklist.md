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

1. **Module 1:** The architecture has a browser chat page, a FastAPI server in `main.py`, a `handle()` function in `handler.py`, and `gemini_client.py` for Gemini API calls. **Module 3b** adds a LangGraph agent and MCP tool server, while **Module 6** runs evals in replay through GitHub Actions.

2. **Module 1:** `test_module1.py` checks that the fake Gemini response’s 12 input and 5 output tokens are reported as 17 total. **Module 2:** `handbook_search.found_rule_ids()` filters out rule IDs the search did not return, and `handler.py` marks a citation verified at a score of `0.7` or higher. **Module 6:** All 14 replay evals passed with a `0%` hallucination rate, including checks for `AUTO-001` and `manager_review`.

3. **Module 3b:** `guard.py` refuses requests naming another employee’s staff ID before the AI call, and the claims tool gets the protected `_meta.asker_id` rather than an employee ID from the model. **Module 4:** Claim decisions are made by code, not by the agent. **Module 5:** Manager decisions require signed links, and a guarded `UPDATE` makes only the first click count.

4. **Module 1:** `gemini_client.py` retries a failed call at most 3 times, with increasing waits from exponential backoff. If all attempts fail, `handler.py` returns an apology instead of a made-up answer.

5. **Module 1:** The Gemini call receives the question and system instruction; employee identity is handled separately, and API keys stay in `.env`. **Module 2:** The model also receives the top handbook passages from search and is instructed to answer from them and cite rule IDs.

6. **Module 1:** Exponential backoff increases the wait between retries. **Module 2:** Vector similarity ranks handbook passages, `TOP_K = 5` keeps the closest five, and a set of retrieved rule IDs helps filter citations. **Modules 4 and 5:** A set of normalized `(vendor, expense_date)` pairs checks duplicates, while an HMAC-SHA256 signature and guarded SQL `UPDATE` protect manager approvals.

7. **Module 1:** The chat reports token usage and call time; the test example uses 17 fake tokens. **Module 3b:** The agent has a maximum of 4 AI calls, limiting loops. **Module 6:** The eval report estimated `$0.0090` across 16 AI calls (16,752 input and 1,598 output tokens), with a median latency of `3.73 seconds per case`; these are suite-level figures, not per-answer cost.

8. **Module 1:** I worked on `gemini_client.py`, the chat flow, retries, usage reporting, and tests; the starter provided the tracing and UI/server shell. **Module 2:** I can point to `handbook_search.py`, `build_index.py`, and the 12-rule handbook. **Module 6:** I added two eval cases and can distinguish my work from starter code, using Git tags or LangSmith traces as evidence when available.