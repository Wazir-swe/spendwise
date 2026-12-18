"""A tiny client for the C# REST API.

This is the "consumer" side of REST: we send HTTP requests and read JSON responses.
"""

import os

import requests

# Inside Docker Compose the C# service is reachable by its service name "api".
# On your own machine (without Docker) it's http://localhost:5000.
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:5000")
TIMEOUT_SECONDS = 10


class ApiError(Exception):
    """Raised when the C# API answers with an error."""


def _check(response: requests.Response) -> requests.Response:
    if response.status_code >= 400:
        raise ApiError(f"{response.status_code} from API: {response.text}")
    return response


def list_expenses(category: str | None = None, month: str | None = None) -> list[dict]:
    params = {}
    if category:
        params["category"] = category
    if month:
        params["month"] = month
    response = requests.get(f"{API_BASE_URL}/api/expenses", params=params, timeout=TIMEOUT_SECONDS)
    return _check(response).json()


def create_expense(description: str, amount: float, category: str, date: str) -> dict:
    body = {"description": description, "amount": amount, "category": category, "date": date}
    response = requests.post(f"{API_BASE_URL}/api/expenses", json=body, timeout=TIMEOUT_SECONDS)
    return _check(response).json()


def delete_expense(expense_id: str) -> None:
    response = requests.delete(f"{API_BASE_URL}/api/expenses/{expense_id}", timeout=TIMEOUT_SECONDS)
    _check(response)
