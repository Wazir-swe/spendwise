"""Tests run with:  python -m pytest

Unit tests check the pure functions. API tests use FastAPI's TestClient and
replace the real C# API with fake data ("mocking"), so they run without Docker.
"""

from fastapi.testclient import TestClient

from app import api_client, main
from app.reports import budget_status, daily_totals, summarize

SAMPLE = [
    {"id": "a", "description": "Groceries", "amount": 100.0, "category": "food", "date": "2026-12-01"},
    {"id": "b", "description": "Taxi", "amount": 25.5, "category": "transport", "date": "2026-12-01"},
    {"id": "c", "description": "Coffee", "amount": 10.0, "category": "food", "date": "2026-12-03"},
]


# ---------- unit tests ----------

def test_summarize_empty():
    assert summarize([])["total"] == 0.0
    assert summarize([])["biggest"] is None


def test_summarize_totals():
    s = summarize(SAMPLE)
    assert s["count"] == 3
    assert s["total"] == 135.5
    assert s["average"] == 45.17
    assert s["by_category"] == {"food": 110.0, "transport": 25.5}
    assert s["biggest"]["description"] == "Groceries"


def test_daily_totals_sorted_by_day():
    assert daily_totals(SAMPLE) == {"2026-12-01": 125.5, "2026-12-03": 10.0}


def test_budget_over():
    status = budget_status(total=120, budget=100)
    assert status["over_budget"] is True
    assert status["remaining"] == -20
    assert status["percent_used"] == 120.0


# ---------- API tests (with a fake C# API) ----------

def test_monthly_endpoint(monkeypatch):
    calls = {}

    def fake_list(category=None, month=None):
        calls["month"] = month
        return SAMPLE

    monkeypatch.setattr(api_client, "list_expenses", fake_list)
    client = TestClient(main.app)

    response = client.get("/reports/monthly", params={"month": "2026-12"})

    assert response.status_code == 200
    assert calls["month"] == "2026-12"
    assert response.json()["total"] == 135.5


def test_bad_month_is_rejected():
    client = TestClient(main.app)
    assert client.get("/reports/monthly", params={"month": "December"}).status_code == 422


def test_api_down_gives_503(monkeypatch):
    def broken(category=None, month=None):
        raise ConnectionError("connection refused")

    monkeypatch.setattr(api_client, "list_expenses", broken)
    client = TestClient(main.app)
    assert client.get("/reports/all-time").status_code == 503
