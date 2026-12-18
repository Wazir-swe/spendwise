"""SpendWise command-line tool. Uses the C# REST API from Python.

Examples (from the reports-python folder, with the API running):
    python cli.py add "Coffee" 12.5 food 2026-12-18
    python cli.py list
    python cli.py list --month 2026-12 --category food
    python cli.py report --month 2026-12
    python cli.py seed            # adds a month of sample expenses
"""

import argparse
import random
from datetime import date, timedelta

from app import api_client
from app.reports import summarize


def cmd_add(args):
    created = api_client.create_expense(args.description, args.amount, args.category, args.date)
    print(f"Saved! id = {created['id']}")


def cmd_list(args):
    expenses = api_client.list_expenses(category=args.category, month=args.month)
    if not expenses:
        print("No expenses found.")
        return
    print(f"{'DATE':<12}{'CATEGORY':<12}{'AMOUNT':>10}  DESCRIPTION")
    for e in expenses:
        print(f"{e['date']:<12}{e['category']:<12}{e['amount']:>10.2f}  {e['description']}")


def cmd_report(args):
    summary = summarize(api_client.list_expenses(month=args.month))
    print(f"Expenses: {summary['count']}   Total: {summary['total']:.2f}   Average: {summary['average']:.2f}")
    for category, amount in summary["by_category"].items():
        bar = "#" * int(amount / max(summary["total"], 1) * 40)
        print(f"  {category:<10}{amount:>10.2f}  {bar}")
    if summary["biggest"]:
        b = summary["biggest"]
        print(f"Biggest: {b['description']} ({b['amount']:.2f} on {b['date']})")


SAMPLES = [
    ("Groceries", "food", 80, 250),
    ("Coffee", "food", 8, 25),
    ("Restaurant dinner", "food", 60, 200),
    ("Taxi", "transport", 15, 60),
    ("Fuel", "transport", 60, 120),
    ("Electricity bill", "bills", 150, 400),
    ("Phone bill", "bills", 100, 150),
    ("Cinema", "fun", 40, 90),
    ("Pharmacy", "health", 20, 120),
    ("New shoes", "shopping", 150, 450),
]


def cmd_seed(args):
    start = date.today().replace(day=1)
    count = 0
    for day in range(date.today().day):  # from the 1st of this month up to today
        for _ in range(random.randint(0, 2)):
            description, category, low, high = random.choice(SAMPLES)
            amount = round(random.uniform(low, high), 2)
            api_client.create_expense(description, amount, category, (start + timedelta(days=day)).isoformat())
            count += 1
    print(f"Added {count} sample expenses for {start:%Y-%m}.")


def main():
    parser = argparse.ArgumentParser(description="SpendWise CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add", help="add an expense")
    p.add_argument("description")
    p.add_argument("amount", type=float)
    p.add_argument("category")
    p.add_argument("date", nargs="?", default=date.today().isoformat())
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("list", help="list expenses")
    p.add_argument("--category")
    p.add_argument("--month")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("report", help="print a summary")
    p.add_argument("--month")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("seed", help="add sample data for this month")
    p.set_defaults(func=cmd_seed)

    args = parser.parse_args()
    try:
        args.func(args)
    except api_client.ApiError as err:
        print(f"The API said no: {err}")
    except Exception as err:
        print(f"Could not reach the API at {api_client.API_BASE_URL}. Is it running? ({err})")


if __name__ == "__main__":
    main()
