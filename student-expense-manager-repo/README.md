# Student Expense Manager

A small Python project for recording student expenses, reviewing category totals, and tracking a budget. It includes a command-line version, a zero-dependency local web app, and tests for the command-line logic.

## Requirements

- Python 3.9 or newer
- No third-party packages are required

## Command-line app

From the repository root, run:

```bash
python expense_manager.py
```

The app asks for expenses and stores them in `expenses.csv` in the current working directory. This file is generated at runtime and is ignored by Git.

## Web app

Start the local server from the repository root:

```bash
python webapp/server.py
```

Then open <http://127.0.0.1:8080> in a browser. The web app stores its transaction data in `webapp/expenses.csv` and settings in `webapp/config.json`; both are local runtime files and are ignored by Git. The app creates sample transactions on first run.

## Tests

Run the command-line app's test suite with:

```bash
python test_expense_manager.py
```

The single-file edition can also run its bundled tests:

```bash
python student_expense_manager_single_file/student_expense_manager.py --test
```

## Project layout

- `expense_manager.py` — menu-driven command-line app
- `test_expense_manager.py` — tests for validation, CSV persistence, totals, and budget status
- `student_expense_manager_single_file/` — standalone version with bundled tests
- `webapp/server.py` — local HTTP server and JSON API
- `webapp/index.html` — browser interface

## Privacy

The published project uses generic student profile values. Personal profile details and local transaction/configuration files are not included.
