using Google.Cloud.Firestore;
using SpendWise.Api.Models;
using SpendWise.Api.Services;

var builder = WebApplication.CreateBuilder(args);

// ---------------------------------------------------------------------------
// 1. Connect to Firestore.
//    If the FIRESTORE_EMULATOR_HOST environment variable is set (Docker Compose sets it),
//    the library talks to the local emulator and needs no Google account or password.
// ---------------------------------------------------------------------------
string projectId = builder.Configuration["Firebase:ProjectId"] ?? "demo-spendwise";

builder.Services.AddSingleton(_ => new FirestoreDbBuilder
{
    ProjectId = projectId,
    EmulatorDetection = Google.Api.Gax.EmulatorDetection.EmulatorOrProduction
}.Build());

builder.Services.AddSingleton<ExpenseRepository>();

var app = builder.Build();

// ---------------------------------------------------------------------------
// 2. Define the REST endpoints.
//    REST = resources (here: "expenses") + HTTP verbs:
//      GET = read, POST = create, PUT = replace/update, DELETE = remove.
// ---------------------------------------------------------------------------

app.MapGet("/", () => Results.Ok(new
{
    name = "SpendWise API",
    endpoints = new[]
    {
        "GET    /health",
        "GET    /api/expenses?category=food&month=2026-12",
        "GET    /api/expenses/{id}",
        "POST   /api/expenses",
        "PUT    /api/expenses/{id}",
        "DELETE /api/expenses/{id}"
    }
}));

app.MapGet("/health", () => Results.Ok(new { status = "ok", service = "api-csharp" }));

var expenses = app.MapGroup("/api/expenses");

// GET /api/expenses  -> 200 OK + list
expenses.MapGet("/", async (string? category, string? month, ExpenseRepository repo) =>
{
    if (month is not null && !System.Text.RegularExpressions.Regex.IsMatch(month, @"^\d{4}-\d{2}$"))
        return Results.BadRequest(new { error = "month must look like 2026-12" });

    return Results.Ok(await repo.ListAsync(category, month));
});

// GET /api/expenses/{id}  -> 200 OK, or 404 Not Found
expenses.MapGet("/{id}", async (string id, ExpenseRepository repo) =>
    await repo.GetAsync(id) is Expense e ? Results.Ok(e) : Results.NotFound());

// POST /api/expenses  -> 201 Created (+ Location header), or 400 Bad Request
expenses.MapPost("/", async (ExpenseInput input, ExpenseRepository repo) =>
{
    var errors = input.Validate();
    if (errors.Count > 0) return Results.ValidationProblem(errors);

    var created = await repo.CreateAsync(input.ToExpense());
    return Results.Created($"/api/expenses/{created.Id}", created);
});

// PUT /api/expenses/{id}  -> 200 OK, 400, or 404
expenses.MapPut("/{id}", async (string id, ExpenseInput input, ExpenseRepository repo) =>
{
    var errors = input.Validate();
    if (errors.Count > 0) return Results.ValidationProblem(errors);

    var updated = input.ToExpense(id);
    return await repo.UpdateAsync(id, updated) ? Results.Ok(updated) : Results.NotFound();
});

// DELETE /api/expenses/{id}  -> 204 No Content, or 404
expenses.MapDelete("/{id}", async (string id, ExpenseRepository repo) =>
    await repo.DeleteAsync(id) ? Results.NoContent() : Results.NotFound());

app.Run();
