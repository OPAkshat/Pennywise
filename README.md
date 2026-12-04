# Pennywise — Student Expense Manager

Pennywise is a student finance project with a command-line application and a zero-dependency local web dashboard. It helps students record expenses, review spending by category, and track a budget. The web app also supports income entries and CSV export.

## Requirements

- Python 3.9 or newer
- No third-party Python packages

## Command-line app

From the repository root:

```bash
python expense_manager.py
```

The app saves entries to `expenses.csv` in the current working directory.

## Web dashboard

Start the local server from the repository root:

```bash
python webapp/server.py
```

Open [http://127.0.0.1:8080](http://127.0.0.1:8080). On first run, the app creates sample transactions. It stores transactions in `webapp/expenses.csv` and preferences in `webapp/config.json`.

## Tests

Run the command-line test suite:

```bash
python test_expense_manager.py
```

The standalone edition also includes tests:

```bash
python student_expense_manager_single_file/student_expense_manager.py --test
```

## Project files

- `expense_manager.py` — menu-driven command-line app
- `test_expense_manager.py` — command-line app tests
- `student_expense_manager_single_file/` — standalone edition with bundled tests
- `webapp/server.py` — local HTTP server and JSON API
- `webapp/index.html` — browser dashboard

Runtime CSV files, local settings, Python caches, virtual environments, and environment files are excluded by `.gitignore`. The demo profile uses generic values.
