using Google.Cloud.Firestore;
using SpendWise.Api.Models;

namespace SpendWise.Api.Services;

/// <summary>
/// All the code that talks to Firestore lives here ("repository pattern").
/// The rest of the app never needs to know which database we use.
/// </summary>
public class ExpenseRepository
{
    private readonly CollectionReference _expenses;

    public ExpenseRepository(FirestoreDb db)
    {
        // A "collection" is like a table; each "document" is like a row.
        _expenses = db.Collection("expenses");
    }

    public async Task<List<Expense>> ListAsync(string? category, string? month)
    {
        Query query = _expenses;

        if (!string.IsNullOrWhiteSpace(category))
            query = query.WhereEqualTo("category", category.ToLowerInvariant());

        if (!string.IsNullOrWhiteSpace(month)) // month looks like "2026-12"
        {
            query = query
                .WhereGreaterThanOrEqualTo("date", $"{month}-01")
                .WhereLessThanOrEqualTo("date", $"{month}-31");
        }

        QuerySnapshot snapshot = await query.GetSnapshotAsync();

        return snapshot.Documents
            .Select(doc => doc.ConvertTo<Expense>())
            .OrderByDescending(e => e.Date)
            .ToList();
    }

    public async Task<Expense?> GetAsync(string id)
    {
        DocumentSnapshot doc = await _expenses.Document(id).GetSnapshotAsync();
        return doc.Exists ? doc.ConvertTo<Expense>() : null;
    }

    public async Task<Expense> CreateAsync(Expense expense)
    {
        DocumentReference newDoc = await _expenses.AddAsync(expense);
        expense.Id = newDoc.Id;
        return expense;
    }

    public async Task<bool> UpdateAsync(string id, Expense expense)
    {
        DocumentReference docRef = _expenses.Document(id);
        if (!(await docRef.GetSnapshotAsync()).Exists) return false;

        await docRef.SetAsync(expense);
        return true;
    }

    public async Task<bool> DeleteAsync(string id)
    {
        DocumentReference docRef = _expenses.Document(id);
        if (!(await docRef.GetSnapshotAsync()).Exists) return false;

        await docRef.DeleteAsync();
        return true;
    }
}
