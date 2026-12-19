"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


def _load_expense_claims() -> list[dict]:
    """Load all expense claims from data/expense_claims.csv.
    
    Returns a list of claim dictionaries with all CSV fields.
    Raises an error if the file doesn't exist or can't be read.
    """
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    if not csv_path.exists():
        raise FileNotFoundError(f"Expense claims file not found: {csv_path}")
    
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Input: None. This tool takes no parameters.
    
    Returns: a JSON list of the employee's expense claims, newest first (sorted by expense_date).
    Each claim has these fields:
    - claim_id: the claim's ID, for example "EXP-0033"
    - employee_id: the employee who made the claim, for example "E017"
    - expense_date: when the expense happened, in YYYY-MM-DD format, for example "2026-12-07"
    - vendor: the vendor name, for example "The Bay Leaf"
    - category: expense category, for example "client_entertainment"
    - amount: expense amount in rupees as a number, for example 4200
    - status: claim status, for example "approved" or "pending"
    - decided_by: who approved or rejected the claim (may be empty for pending claims)
    - submitted_on: when the claim was submitted, in YYYY-MM-DD format, for example "2026-12-08"
    
    The tool returns only claims belonging to the employee who is asking. It cannot access
    other employees' claims.
    """
    asker_id = asker_id_from(ctx)
    
    if asker_id is None:
        raise ValueError("No asker ID in request")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Load all claims from CSV
    all_claims = _load_expense_claims()
    
    # Filter to only this employee's claims
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Sort by expense_date, newest first
    sorted_claims = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(sorted_claims, ensure_ascii=False)

