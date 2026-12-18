"""SpendWise Reports: a small REST API written in Python with FastAPI.

It does not store anything itself. It asks the C# API for expenses
and returns calculated reports. Two services, two languages, talking over REST.

Run locally:   uvicorn app.main:app --reload --port 8000
Then open:     http://localhost:8000/docs   (interactive API page, generated automatically)
"""

from datetime import date

from fastapi import FastAPI, HTTPException, Query

from app import api_client
from app.reports import budget_status, daily_totals, summarize

app = FastAPI(title="SpendWise Reports", version="1.0.0")

MONTH_PATTERN = r"^\d{4}-\d{2}$"


def _current_month() -> str:
    return date.today().strftime("%Y-%m")


def _fetch(category: str | None = None, month: str | None = None) -> list[dict]:
    try:
        return api_client.list_expenses(category=category, month=month)
    except api_client.ApiError as err:
        raise HTTPException(status_code=502, detail=str(err)) from err
    except Exception as err:  # e.g. the C# API is not running
        raise HTTPException(status_code=503, detail=f"Could not reach the expenses API: {err}") from err


@app.get("/health")
def health():
    return {"status": "ok", "service": "reports-python"}


@app.get("/reports/monthly")
def monthly_report(month: str | None = Query(None, pattern=MONTH_PATTERN, examples=["2026-12"])):
    """Summary of one month (defaults to the current month)."""
    month = month or _current_month()
    expenses = _fetch(month=month)
    return {"month": month, **summarize(expenses), "daily": daily_totals(expenses)}


@app.get("/reports/budget")
def budget_report(
    budget: float = Query(..., gt=0, description="Your monthly budget"),
    month: str | None = Query(None, pattern=MONTH_PATTERN),
):
    """How much of your monthly budget is used?"""
    month = month or _current_month()
    summary = summarize(_fetch(month=month))
    return {"month": month, **budget_status(summary["total"], budget)}


@app.get("/reports/all-time")
def all_time_report():
    """Summary of every expense ever recorded."""
    return summarize(_fetch())
