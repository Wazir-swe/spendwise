# SpendWise: a learning project

My Name is Sami AKA "Wazir-swe" 

A small **expense tracker** built to teach six tools at once, by using them together the way real teams do:

| Tool | What it does in this project |
|---|---|
| **C#** (ASP.NET Core, .NET 10) | The main REST API: create, read, update and delete expenses |
| **Python** (FastAPI) | A reports service + a command-line tool that call the C# API |
| **Firebase** (Firestore) | The database where expenses are stored (runs locally in the emulator) |
| **Docker** | Runs all three pieces with one command |
| **REST APIs** | How the pieces talk: HTTP verbs, JSON, status codes |
| **Git** | Tracks every change you make while you learn |

```
 you (browser / PowerShell / Python CLI)
        |
        v
 [reports :8000] --REST--> [api :5000] -----> [Firestore emulator :8081]
  Python / FastAPI          C# / ASP.NET        Firebase database
                                                 (UI at :4000)
```

No Google account or credit card needed: the Firebase Emulator runs everything on your computer.

## Quick start (Windows)

1. Install the tools: see **Lesson 0** in [`docs/LEARNING-GUIDE.md`](docs/LEARNING-GUIDE.md).
2. Open PowerShell in this folder and run:

   ```powershell
   docker compose up --build
   ```

   The first build takes several minutes (it downloads .NET, Python, Node and Java images).
3. Open in your browser:
   - http://localhost:5000/api/expenses: the C# API (empty list `[]` at first)
   - http://localhost:8000/docs: the Python reports API, with clickable "Try it out" buttons
   - http://localhost:4000: the Firebase Emulator UI, where you can see your database
4. Add sample data from a second PowerShell window (needs Python, see Lesson 6):

   ```powershell
   cd reports-python
   py -m pip install -r requirements.txt
   py cli.py seed
   py cli.py report
   ```

## Folder map

```
spendwise/
├─ docker-compose.yml        all services wired together
├─ api-csharp/               C# REST API
│  ├─ Program.cs             the endpoints (start reading here)
│  ├─ Models/Expense.cs      the data shape + validation
│  ├─ Services/ExpenseRepository.cs   Firestore code
│  ├─ requests.http          ready-made requests to click and send
│  └─ Dockerfile
├─ reports-python/           Python service + CLI
│  ├─ app/main.py            FastAPI endpoints
│  ├─ app/reports.py         the maths (pure functions)
│  ├─ app/api_client.py      calls the C# API
│  ├─ cli.py                 command-line tool
│  ├─ tests/                 pytest tests
│  └─ Dockerfile
├─ firebase/                 Firestore emulator setup
└─ docs/
   ├─ LEARNING-GUIDE.md      the lessons, step by step
   └─ SOLUTIONS.md           answers to the exercises (try first!)
```

Start with **[docs/LEARNING-GUIDE.md](docs/LEARNING-GUIDE.md)**.
