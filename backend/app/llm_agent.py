from __future__ import annotations

import os
from typing import Any

from agents import Agent, function_tool

from .query import query_customers as run_customer_query

SYSTEM_INSTRUCTIONS = """
You are a customer data query assistant.

Rules:
1. Use query_customers for factual answers.
2. Never invent customers, ARR values, industries, or dates.
3. If query_customers returns no rows, explicitly say no matching customers were found.
4. Keep responses short and list concrete records.
""".strip()


@function_tool
def query_customers(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    """
    Find customer records in the local dataset by natural-language query terms.
    """
    rows = run_customer_query(query=query, max_results=max_results)
    return [row.model_dump(mode="json") for row in rows]


assistant_agent = Agent(
    name="Customer Data Query Agent",
    model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
    instructions=SYSTEM_INSTRUCTIONS,
    tools=[query_customers],
)
