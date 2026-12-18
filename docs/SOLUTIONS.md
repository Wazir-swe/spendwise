# Exercise solutions

Try each exercise yourself first. Struggling for 20 minutes teaches more than reading the answer.

---

## 5a: `GET /api/categories` (C#, `Program.cs`)

Add near the other endpoints:

```csharp
app.MapGet("/api/categories", () => Results.Ok(ExpenseInput.AllowedCategories));
```

## 5b: `GET /api/expenses/summary` (C#, `Program.cs`)

```csharp
expenses.MapGet("/summary", async (string? month, ExpenseRepository repo) =>
{
    var list = await repo.ListAsync(null, month);
    return Results.Ok(new
    {
        month,
        count = list.Count,
        total = Math.Round(list.Sum(e => e.Amount), 2)
    });
});
```

## 5c: stricter validation (C#, `Models/Expense.cs`, inside `Validate()`)

```csharp
if (Amount > 100_000)
    errors["amount"] = ["Amount must be 100,000 or less."];

if (DateOnly.TryParseExact(Date, "yyyy-MM-dd", out var parsed)
    && parsed > DateOnly.FromDateTime(DateTime.Today))
    errors["date"] = ["Date can't be in the future."];
```

---

## 6a: `GET /reports/top?n=5` (Python)

Test first, in `tests/test_reports.py`:

```python
from app.reports import top_expenses

def test_top_expenses():
    top = top_expenses(SAMPLE, 2)
    assert [e["description"] for e in top] == ["Groceries", "Taxi"]
```

Then in `app/reports.py`:

```python
def top_expenses(expenses: list[dict], n: int) -> list[dict]:
    """The n most expensive expenses, biggest first."""
    return sorted(expenses, key=lambda e: e["amount"], reverse=True)[:n]
```

And in `app/main.py` (add `top_expenses` to the `from app.reports import ...` line):

```python
@app.get("/reports/top")
def top_report(n: int = Query(5, ge=1, le=100)):
    """The n most expensive expenses of all time."""
    return top_expenses(_fetch(), n)
```

## 6b: `delete` command (Python, `cli.py`)

```python
def cmd_delete(args):
    api_client.delete_expense(args.id)
    print(f"Deleted {args.id}")
```

and in `main()`:

```python
    p = sub.add_parser("delete", help="delete an expense by id")
    p.add_argument("id")
    p.set_defaults(func=cmd_delete)
```

To see ids, change `cmd_list` to also print `e['id']`.

---

## Lesson 7: payment method

`Models/Expense.cs`, in `Expense`:

```csharp
[FirestoreProperty("paymentMethod")]
public string? PaymentMethod { get; set; }
```

In `ExpenseInput`, add a parameter at the end, `string? PaymentMethod = null`, then in `Validate()`:

```csharp
string[] methods = ["cash", "card", "transfer"];
if (PaymentMethod is not null && !methods.Contains(PaymentMethod))
    errors["paymentMethod"] = ["Payment method must be cash, card or transfer."];
```

and in `ToExpense`: `PaymentMethod = PaymentMethod`.

`app/reports.py`, inside `summarize()` (old expenses may not have the field, hence `.get`):

```python
by_method: dict[str, float] = defaultdict(float)
for e in expenses:
    by_method[e.get("paymentMethod") or "unknown"] += e["amount"]
# ...and add to the returned dict:
"by_payment_method": {k: round(v, 2) for k, v in by_method.items()},
```

(Also add `"by_payment_method": {}` to the empty-list return at the top.)
