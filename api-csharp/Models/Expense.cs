using Google.Cloud.Firestore;

namespace SpendWise.Api.Models;

/// <summary>
/// One expense, exactly as it is stored in Firestore.
/// [FirestoreData] tells the Firestore library it may convert this class to and from a document.
/// [FirestoreProperty("name")] sets the field name used inside the document.
/// </summary>
[FirestoreData]
public class Expense
{
    // The document ID (Firestore generates it). Not stored as a field, filled in when reading.
    [FirestoreDocumentId]
    public string? Id { get; set; }

    [FirestoreProperty("description")]
    public string Description { get; set; } = "";

    // Firestore has no "decimal" type, so we use double.
    // (A real banking app would store whole cents as an integer instead - see the guide's challenges.)
    [FirestoreProperty("amount")]
    public double Amount { get; set; }

    [FirestoreProperty("category")]
    public string Category { get; set; } = "other";

    // Stored as text "yyyy-MM-dd". Text dates in this format sort correctly,
    // which makes "all expenses in December" an easy range query.
    [FirestoreProperty("date")]
    public string Date { get; set; } = "";
}

/// <summary>
/// What a client sends us when creating or updating an expense (the request body).
/// Keeping it separate from Expense means clients can't set the Id themselves.
/// </summary>
public record ExpenseInput(string? Description, double Amount, string? Category, string? Date)
{
    public static readonly string[] AllowedCategories =
        ["food", "transport", "housing", "bills", "health", "fun", "shopping", "other"];

    /// <summary>Returns a list of problems. An empty list means the input is valid.</summary>
    public Dictionary<string, string[]> Validate()
    {
        var errors = new Dictionary<string, string[]>();

        if (string.IsNullOrWhiteSpace(Description))
            errors["description"] = ["Description is required."];

        if (Amount <= 0)
            errors["amount"] = ["Amount must be greater than 0."];

        if (string.IsNullOrWhiteSpace(Category) || !AllowedCategories.Contains(Category.ToLowerInvariant()))
            errors["category"] = [$"Category must be one of: {string.Join(", ", AllowedCategories)}."];

        if (!DateOnly.TryParseExact(Date, "yyyy-MM-dd", out _))
            errors["date"] = ["Date must look like 2026-12-18."];

        return errors;
    }

    public Expense ToExpense(string? id = null) => new()
    {
        Id = id,
        Description = Description!.Trim(),
        Amount = Math.Round(Amount, 2),
        Category = Category!.ToLowerInvariant(),
        Date = Date!
    };
}
