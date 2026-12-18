# SpendWise Learning Guide

Nine short lessons. Each one has a **goal**, **steps**, a **"what just happened"** explanation, an **exercise**, and a **Git commit** at the end, so your project history becomes a record of what you learned.

Plan on about one evening per lesson. Don't rush: breaking things and fixing them is how this sticks.

| # | Lesson | Main tool |
|---|---|---|
| 0 | Install everything | all |
| 1 | Your first Git repository | Git |
| 2 | Run the whole app with Docker | Docker |
| 3 | Speak REST | REST APIs |
| 4 | Look inside the database | Firebase |
| 5 | Read and change the C# API | C# |
| 6 | Python: tests, a CLI and a second API | Python |
| 7 | A full feature on a Git branch | all together |
| 8 | Going further | real Firebase, CI, security |

All commands are for **PowerShell** on Windows. Open it from the Start menu, or in VS Code with *Terminal → New Terminal*.

---

## Lesson 0: Install everything

**Goal:** have every tool installed and know how to check it works.

Install these (default options are fine unless noted):

1. **Git**: https://git-scm.com/download/win
2. **Docker Desktop**: https://www.docker.com/products/docker-desktop/
   When asked, keep **"Use WSL 2"** ticked. Restart the PC if it asks. Then open Docker Desktop once and wait until it says *Engine running*.
3. **.NET 10 SDK**: https://dotnet.microsoft.com/download (choose the SDK, not just the runtime)
4. **Python 3.13**: https://www.python.org/downloads/
   Tick **"Add python.exe to PATH"** on the first screen.
5. **VS Code**: https://code.visualstudio.com/ then install these extensions (Extensions icon on the left bar):
   - *C# Dev Kit* (Microsoft)
   - *Python* (Microsoft)
   - *REST Client* (Huachao Mao)
   - *Docker* (Microsoft)

**Check:** close and reopen PowerShell, then run each line. Each should print a version number.

```powershell
git --version
docker --version
dotnet --version
py --version
```

Tell Git who you are (once per computer):

```powershell
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
```

---

## Lesson 1: Your first Git repository

**Goal:** put the project under version control and understand the basic Git loop.

Unzip the project somewhere simple, for example `C:\dev\spendwise`, then:

```powershell
cd C:\dev\spendwise
git init
git status
```

`git status` lists every file as *untracked*: Git sees them but isn't recording them yet.

Open `.gitignore` and read it. It lists files Git should never record: build output, Python caches, and **secrets** (anything like a Firebase service-account key). Getting this right early is a habit that saves careers.

Now make your first commit:

```powershell
git add .
git status          # files are now "staged" (green)
git commit -m "Initial commit: SpendWise starter project"
git log --oneline
```

**What just happened:** Git's basic loop is always the same:

```
edit files  ->  git add (choose what to save)  ->  git commit (save a snapshot with a message)
```

A commit is a permanent snapshot you can always return to.

**Optional: put it on GitHub.** Create a free account at github.com, click **New repository**, name it `spendwise`, leave it **empty** (no README), then:

```powershell
git remote add origin https://github.com/YOUR-USERNAME/spendwise.git
git push -u origin main
```

From now on, `git push` uploads your new commits.

**Exercise:** edit `README.md` (add your name under the title). Run `git diff` to see exactly what changed, then commit it.

---

## Lesson 2: Run the whole app with Docker

**Goal:** start three services written in three different stacks with one command, and understand images, containers and Compose.

Make sure Docker Desktop is running, then from the project folder:

```powershell
docker compose up --build
```

The first time takes a while. When the logs calm down, open:

- http://localhost:5000: the C# API says hello and lists its endpoints
- http://localhost:8000/docs: the Python API's interactive page
- http://localhost:4000: Firebase Emulator UI

Press `Ctrl + C` to stop. Useful commands (run them in a second PowerShell window while it runs):

```powershell
docker compose ps                 # what's running
docker compose logs api           # logs from one service
docker compose up -d --build      # start in the background ("detached")
docker compose down               # stop and remove the containers
docker images                     # images you've built or downloaded
```

**What just happened:**

- A **Dockerfile** is a recipe. Open `api-csharp/Dockerfile`: it starts from Microsoft's .NET SDK image, copies the code in, compiles it, then copies the result into a smaller runtime image.
- An **image** is the result of following that recipe. A **container** is a running copy of an image.
- **Docker Compose** (`docker-compose.yml`) starts several containers together on a private network, where they reach each other by name: the API connects to `firebase:8081`, the Python service to `http://api:8080`.
- `ports: "5000:8080"` means *"localhost:5000 on Windows goes to port 8080 inside the container."*

You now have .NET, Python, Node and Java running without installing any of them for this app. That's why teams use Docker.

**Exercise:**

1. Change the API's Windows port from 5000 to 5050 in `docker-compose.yml`, run `docker compose up -d`, and open http://localhost:5050. Then change it back.
2. Open `reports-python/Dockerfile` and explain to yourself, line by line, what each instruction does.

```powershell
git add .
git commit -m "Lesson 2: explored Docker Compose"
```

(If you changed nothing, Git will say "nothing to commit". That's fine.)

---

## Lesson 3: Speak REST

**Goal:** understand resources, HTTP verbs, JSON and status codes by calling the API yourself.

Start the stack (`docker compose up -d`), then try these three ways of calling an API.

**1. The browser** can only send `GET`: open http://localhost:5000/api/expenses.

**2. VS Code + REST Client.** Open `api-csharp/requests.http`. Above each request is a small **Send Request** link. Send them in order:

1. *Create an expense* (POST): the response is **201 Created** with the new expense and its `id`
2. *List all expenses* (GET): **200 OK**
3. Copy the `id`, paste it over `PASTE_ID_HERE`, then try *Get one*, *Update* (PUT) and *Delete* (DELETE → **204 No Content**)
4. *Get one* again with the deleted id: **404 Not Found**
5. *A bad request*: **400** with a list of everything wrong

**3. PowerShell:**

```powershell
# GET
Invoke-RestMethod http://localhost:5000/api/expenses

# POST
$body = @{ description = "Bus ticket"; amount = 4; category = "transport"; date = "2026-12-18" } | ConvertTo-Json
Invoke-RestMethod http://localhost:5000/api/expenses -Method Post -Body $body -ContentType "application/json"
```

> Note: in Windows PowerShell, `curl` is a nickname for `Invoke-WebRequest`. To use the real curl, type `curl.exe`.

**What just happened:** REST is a set of conventions for HTTP APIs.

| Verb | URL | Meaning | Success code |
|---|---|---|---|
| GET | `/api/expenses` | list | 200 |
| GET | `/api/expenses/{id}` | read one | 200 (404 if missing) |
| POST | `/api/expenses` | create | 201 |
| PUT | `/api/expenses/{id}` | replace | 200 |
| DELETE | `/api/expenses/{id}` | remove | 204 |

- The **URL** names a resource (a thing); the **verb** says what to do with it.
- **Query parameters** filter: `/api/expenses?category=food&month=2026-12`
- Bodies are **JSON**. Codes in the 200s mean success, 400s mean *the client* made a mistake, 500s mean *the server* failed.

**Exercise:** using any of the three methods, add 5 expenses across at least 3 categories, then fetch only the `food` ones for this month. Also try `?month=December` and look at the error.

---

## Lesson 4: Look inside the database (Firebase)

**Goal:** understand Firestore's data model and watch your API write to it.

Open http://localhost:4000 and click **Firestore**. You'll see a collection called `expenses` with one document per expense.

**What just happened:** Firebase is Google's app platform; **Firestore** is its database.

- It's a **document database** (NoSQL): no tables or fixed columns.
- A **collection** (`expenses`) holds **documents**. Each document has an auto-generated **ID** and **fields** (`description`, `amount`, `category`, `date`).
- The **emulator** is a local copy of Firestore for development. The project ID starts with `demo-`, which tells Firebase tools never to touch the real cloud.

Now look at how C# talks to it in `api-csharp/Services/ExpenseRepository.cs`:

```csharp
_expenses = db.Collection("expenses");          // pick the collection
await _expenses.AddAsync(expense);              // create a document
query.WhereEqualTo("category", "food");         // filter
await query.GetSnapshotAsync();                 // run the query
```

And how `Expense.cs` maps C# properties to document fields with `[FirestoreProperty("amount")]`.

**Try it:**

1. In the Emulator UI, click a document and **edit** its amount. Refresh http://localhost:5000/api/expenses: the API sees the change.
2. Click **Add document** in the UI and create one by hand (fields: `description` string, `amount` number, `category` string, `date` string like `2026-12-18`). It appears in the API too.
3. Run `docker compose down` then `up -d` again. Your data is gone. The emulator keeps data in memory only. (Lesson 8 shows how to keep it.)

**Exercise:** in the UI, add a document with `amount` set to a *string* `"ten"`. Then load the API list. What happens and why? (Hint: C# expected a number. This is why APIs validate input instead of letting anyone write to the database directly.) Delete that document afterwards.

---

## Lesson 5: Read and change the C# API

**Goal:** run the C# code directly on Windows, understand it, and add your first endpoint.

**Run it outside Docker** so you can edit and restart quickly:

```powershell
docker compose stop api reports     # free up port 5000
docker compose up -d firebase       # keep only the database running
cd api-csharp
dotnet run
```

`Properties/launchSettings.json` tells it to listen on http://localhost:5000 and to use the emulator at `localhost:8081`. Stop it with `Ctrl + C`.

**Read the code in this order:**

1. `Program.cs`: top part connects to Firestore and registers services (*dependency injection*: endpoints ask for an `ExpenseRepository` and ASP.NET provides one). Bottom part maps URLs and verbs to code: `MapGet`, `MapPost`, `MapPut`, `MapDelete`.
2. `Models/Expense.cs`: `Expense` is what's stored; `ExpenseInput` is what clients send, with `Validate()`.
3. `Services/ExpenseRepository.cs`: all database code in one place.

Notice the C# ideas used: classes and records, properties, `async`/`await` (waiting for the database without freezing), LINQ (`.Select(...)`, `.OrderByDescending(...)`), pattern matching (`is Expense e`), nullable types (`string?`).

**Exercise 5a: a categories endpoint.** Add `GET /api/categories` that returns the list of allowed categories. (Hint: `ExpenseInput.AllowedCategories` already exists. One line of code.)

**Exercise 5b: a summary endpoint.** Add `GET /api/expenses/summary?month=2026-12` returning `{ "count": 3, "total": 135.5 }`. Use `repo.ListAsync(null, month)` and LINQ's `.Sum(e => e.Amount)`.
Question to think about: how does ASP.NET know that `/api/expenses/summary` isn't an expense whose id is `"summary"`? (It prefers fixed words over `{placeholders}`. Many other frameworks, including FastAPI, use the *first* match instead, so there the order matters.)

**Exercise 5c: stricter validation.** Reject expenses with a date in the future, or over 100,000.

Restart with `dotnet run` and test using `requests.http`. Solutions are in `docs/SOLUTIONS.md`.

```powershell
cd ..
git add .
git commit -m "Lesson 5: add categories and summary endpoints"
```

---

## Lesson 6: Python: tests, a CLI and a second API

**Goal:** set up a Python virtual environment, run tests, and use Python as both a REST *client* and a REST *server*.

```powershell
cd reports-python
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell refuses to run the script, run this once and try again:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

Your prompt now starts with `(.venv)`. Install packages and run the tests:

```powershell
pip install -r requirements.txt
python -m pytest -v
```

All 7 tests pass, **without** the C# API running. Open `tests/test_reports.py` to see how: the API tests swap the real network call for fake data (`monkeypatch`). That's called *mocking*.

**Python as a REST client.** With the C# API running (Docker or `dotnet run`):

```powershell
python cli.py seed
python cli.py list --category food
python cli.py report
python cli.py add "Cinema tickets" 70 fun
```

Read `app/api_client.py`: `requests.get(...)`, `requests.post(..., json=body)`, then `.json()` to turn the reply into Python dictionaries.

**Python as a REST server.**

```powershell
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs. FastAPI built this page from your code. Try `/reports/monthly` and `/reports/budget?budget=3000`. `--reload` restarts the server whenever you save a file.

**What just happened:** one request to the Python API causes a second request to the C# API, which queries Firestore. That's a small **microservices** setup.

**Exercise 6a:** add `GET /reports/top?n=5` that returns the 5 most expensive expenses (all time). Write a test for it first, in `tests/test_reports.py`, and watch it fail, then make it pass. That's *test-driven development*.

**Exercise 6b:** add a `delete` command to `cli.py` (`api_client.delete_expense` already exists).

```powershell
git add .
git commit -m "Lesson 6: top expenses report and CLI delete"
```

`.venv` is listed in `.gitignore`, so it isn't committed. Others recreate it from `requirements.txt`.

---

## Lesson 7: A full feature on a Git branch

**Goal:** work like a team member: make a branch, change every layer, merge.

**The feature:** expenses get an optional `paymentMethod` (`cash`, `card` or `transfer`).

```powershell
git switch -c feature/payment-method
```

You're now on a separate branch. `main` is untouched until you merge.

Steps (commit after each one, so the history tells the story):

1. **Firestore + C# model**: add a `PaymentMethod` property to `Expense` (with `[FirestoreProperty("paymentMethod")]`) and to `ExpenseInput`, plus validation.
   `git commit -am "Add paymentMethod to the expense model"`
2. **REST**: update `requests.http` to send it, and check it appears in the Emulator UI.
   `git commit -am "Send paymentMethod in example requests"`
3. **Python**: add `by_payment_method` totals to `summarize()` in `reports.py`, with a test. Add a `--pay` option to `cli.py add`.
   `git commit -am "Report totals by payment method"`
4. **Docker**: rebuild and check everything works together: `docker compose up --build`.

Then merge:

```powershell
git switch main
git merge feature/payment-method
git log --oneline --graph
git branch -d feature/payment-method
git tag v1.0
git push --follow-tags     # if you set up GitHub
```

**Bonus: a merge conflict on purpose.** Create two branches that both change the same line of `README.md`, merge one, then the other. Git will stop and mark the conflict with `<<<<<<<`, `=======`, `>>>>>>>`. Edit the file to keep what you want, then `git add README.md` and `git commit`. VS Code shows buttons for this ("Accept Current / Incoming / Both").

**Bonus 2: Pull Request.** On GitHub, instead of merging locally, push the branch (`git push -u origin feature/payment-method`) and open a **Pull Request**. This is how almost every team reviews code.

---

## Lesson 8: Going further

Pick whatever interests you.

**Keep emulator data between restarts.** In `firebase/Dockerfile`, change the last line to:

```dockerfile
CMD ["firebase", "emulators:start", "--project", "demo-spendwise", "--only", "firestore", "--import=/data", "--export-on-exit=/data"]
```

and add a volume to the `firebase` service in `docker-compose.yml`:

```yaml
    volumes:
      - ./emulator-data:/data
```

(`emulator-data/` is already in `.gitignore`.) Stop with `docker compose stop` so the export runs.

**Use a real Firebase project.**

1. Create a project at https://console.firebase.google.com and add a Firestore database.
2. *Project settings → Service accounts → Generate new private key* downloads a JSON key.
3. **Never commit that file.** `.gitignore` already blocks names like `*-firebase-adminsdk-*.json`, but check `git status` anyway.
4. Run the API with the environment variable `GOOGLE_APPLICATION_CREDENTIALS` pointing to the key file, `Firebase__ProjectId` set to your project ID, and **without** `FIRESTORE_EMULATOR_HOST`.
5. Filtering by category *and* month needs a **composite index** in real Firestore. The first time, the error message contains a link that creates it for you.

**Security rules.** `firebase/firestore.rules` blocks all direct access from browsers and phones. Your C# server uses admin credentials, which skip rules. Rules matter when an app talks to Firestore directly. Read Firebase's docs on rules + Firebase Authentication.

**Money as integers.** `double` can't store 0.1 exactly. Real finance apps store **cents** as whole numbers (`4550` = 45.50). Try converting the project.

**Automatic tests on GitHub (CI).** Create `.github/workflows/ci.yml` that runs `python -m pytest` and `dotnet build` on every push. Search "GitHub Actions Python" to start.

**A front end.** Build a small web page (HTML + JavaScript `fetch`) that calls your API. You'll meet **CORS**, a browser security rule. ASP.NET's `builder.Services.AddCors(...)` handles it.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `docker: command not found` / "cannot connect to the Docker daemon" | Open Docker Desktop and wait for *Engine running*. |
| "port is already allocated" | Something else uses that port. Stop it (`docker compose down`, or stop `dotnet run`), or change the left number in `ports:`. |
| API logs say it can't reach Firestore | The emulator is still starting. Wait 30 seconds; Compose waits for its health check. |
| `Activate.ps1 cannot be loaded` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `py` not found | Reinstall Python with "Add to PATH" ticked, then reopen PowerShell. |
| CLI says "Could not reach the API" | Is the C# API running on http://localhost:5000? |
| Code changes don't show up in Docker | Rebuild: `docker compose up --build`. |
| Data disappeared | Normal: the emulator forgets data on restart. See Lesson 8. |
