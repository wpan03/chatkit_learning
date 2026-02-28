from __future__ import annotations

from datetime import date

from backend.app.query import query_customers


def test_query_returns_relevant_segment_and_industry_results() -> None:
    results = query_customers("enterprise healthcare")
    assert results
    assert any(row.segment == "Enterprise" for row in results)
    assert any("health" in row.industry.lower() for row in results)


def test_query_respects_max_results() -> None:
    results = query_customers("enterprise", max_results=2)
    assert len(results) == 2


def test_query_with_no_match_returns_empty() -> None:
    results = query_customers("orbital shipyards")
    assert results == []


def test_query_is_robust_to_case_and_punctuation() -> None:
    base = query_customers("enterprise healthcare", max_results=1)
    noisy = query_customers("Enterprise, HEALTHCARE!!!", max_results=1)
    assert base
    assert noisy
    assert noisy[0].id == base[0].id


def test_query_handles_this_month_filter() -> None:
    results = query_customers(
        "enterprise customers active this month",
        max_results=5,
        today=date(2026, 2, 27),
    )
    assert results
    assert all(row.last_active_date.year == 2026 for row in results)
    assert all(row.last_active_date.month == 2 for row in results)
