from __future__ import annotations

import re
from datetime import date

from .data_loader import load_customer_records
from .models import CustomerRecord, ScoredCustomerRecord

TOKEN_RE = re.compile(r"[a-z0-9]+")
STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "for",
    "from",
    "in",
    "of",
    "show",
    "the",
    "to",
    "with",
}


def _tokenize(text: str) -> set[str]:
    return {token for token in TOKEN_RE.findall(text.lower()) if token}


def _record_tokens(record: CustomerRecord) -> set[str]:
    return _tokenize(
        f"{record.name} {record.segment} {record.industry} {record.arr_usd} {record.last_active_date.isoformat()}"
    )


def _segment_boost(record: CustomerRecord, tokens: set[str]) -> float:
    if "enterprise" in tokens and record.segment == "Enterprise":
        return 0.7
    if {"mid", "market", "midmarket"} & tokens and record.segment == "Mid-Market":
        return 0.7
    if "smb" in tokens and record.segment == "SMB":
        return 0.7
    return 0.0


def _industry_boost(record: CustomerRecord, tokens: set[str]) -> float:
    industry = record.industry.lower()
    boosts = {
        "healthcare": "health",
        "finance": "finan",
        "retail": "retail",
        "manufacturing": "manufact",
        "logistics": "logist",
    }
    score = 0.0
    for token, matcher in boosts.items():
        if token in tokens and matcher in industry:
            score += 0.5
    return score


def query_customers(
    query: str,
    max_results: int = 5,
    *,
    today: date | None = None,
) -> list[ScoredCustomerRecord]:
    records = load_customer_records()
    normalized = query.strip()
    if not normalized:
        return []

    lower_query = normalized.lower()
    this_month_requested = "this month" in lower_query
    tokens = _tokenize(normalized) - STOP_WORDS

    if not tokens and not this_month_requested:
        return []

    now = today or date.today()
    scored: list[ScoredCustomerRecord] = []

    for record in records:
        score = 0.0
        if tokens:
            overlap = len(tokens & _record_tokens(record))
            score += overlap / max(len(tokens), 1)
            score += _segment_boost(record, tokens)
            score += _industry_boost(record, tokens)

        if this_month_requested:
            if (
                record.last_active_date.year == now.year
                and record.last_active_date.month == now.month
            ):
                score += 0.5
            else:
                continue

        if score <= 0:
            continue

        scored.append(
            ScoredCustomerRecord(
                **record.model_dump(),
                match_score=round(score, 3),
            )
        )

    scored.sort(key=lambda row: (-row.match_score, -row.arr_usd, row.name))
    return scored[: max(1, min(max_results, 20))]
