"""Pure calculation functions.

"Pure" means: no network, no database, no printing. Data in -> answer out.
That makes them very easy to test (see tests/test_reports.py).
"""

from collections import defaultdict


def summarize(expenses: list[dict]) -> dict:
    """Turn a list of expenses (dicts from the C# API) into a summary."""
    if not expenses:
        return {
            "count": 0,
            "total": 0.0,
            "average": 0.0,
            "by_category": {},
            "biggest": None,
        }

    total = sum(e["amount"] for e in expenses)

    by_category: dict[str, float] = defaultdict(float)
    for e in expenses:
        by_category[e["category"]] += e["amount"]

    # Sort categories from most to least money spent.
    sorted_categories = dict(
        sorted(
            ((cat, round(amount, 2)) for cat, amount in by_category.items()),
            key=lambda item: item[1],
            reverse=True,
        )
    )

    biggest = max(expenses, key=lambda e: e["amount"])

    return {
        "count": len(expenses),
        "total": round(total, 2),
        "average": round(total / len(expenses), 2),
        "by_category": sorted_categories,
        "biggest": {
            "description": biggest["description"],
            "amount": biggest["amount"],
            "date": biggest["date"],
        },
    }


def daily_totals(expenses: list[dict]) -> dict[str, float]:
    """Total spent per day, oldest day first: {"2026-12-01": 12.5, ...}."""
    per_day: dict[str, float] = defaultdict(float)
    for e in expenses:
        per_day[e["date"]] += e["amount"]
    return {day: round(per_day[day], 2) for day in sorted(per_day)}


def budget_status(total: float, budget: float) -> dict:
    """Compare what was spent with a budget."""
    remaining = round(budget - total, 2)
    percent_used = round(total / budget * 100, 1) if budget > 0 else None
    return {
        "budget": budget,
        "spent": round(total, 2),
        "remaining": remaining,
        "percent_used": percent_used,
        "over_budget": remaining < 0,
    }
