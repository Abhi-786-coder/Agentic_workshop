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

1.1. The architecture runs as a chat page → handle() → LangGraph agent → Gemini model → MCP tool server. Module 3b uses the get_my_expense_claims tool in steps such as: AI call, tool call, second AI call, and final answer for Karan's claim.

2.
3.The agent is not allowed to name or choose another employee’s expense claims. The get_my_expense_claims tool takes no employee-ID input, and reads the asker from the protected _meta.asker_id value supplied by the desk in mcp_runtime.py. This means the model cannot override the identity by changing a tool argument.
The agent is not allowed to name or choose another employee’s expense claims. The `get_my_expense_claims` tool takes no employee-ID input and reads the asker from the protected `_meta.asker_id` value supplied by the desk in `mcp_runtime.py`, preventing the model from changing identity through a tool argument. The Module 3b guard also refuses a cross-employee ID such as `e012`.
The agent is not allowed to approve or reject a claim itself. Module 4 enforces this with claim_decision.py, which returns a four_ways-style decision containing status, decided_by, and the three rule checks; the employee-facing system cannot bypass these checks.
The agent cannot act on another employee's claims: guard.py matches staff IDs in STAFF_ID and refuses cross-employee requests before the AI call. Manager decisions are also restricted to signed links in links.py, and record_decision() changes a claim only with a guarded UPDATE while its status is manager_review.
4.
5.
6.The system relies on a set of normalized (vendor, expense_date) pairs to detect duplicate claims efficiently. For example, "Cafe Aroma" is normalized by ignoring capitalization and extra spaces, allowing the duplicate check to produce FIN-008 in constant-time lookup while keeping the limit and deadline rules separate.
The module relies on an HMAC-SHA256 signed token and a conditional SQL state update. links.py signs claim_id.decision.expiry as 64 hexadecimal characters and validates it with hmac.compare_digest; record_decision() then uses a guarded UPDATE whose row count makes exactly one click win.




7.
8.
