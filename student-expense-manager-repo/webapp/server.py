"""
Student Expense Manager - Web Application Server
Course: Computational Thinking and Programming (2026CSAE100)

Zero-dependency Python HTTP server serving the Student Expense Manager web app
with CSV file persistence matching the project report.

Usage:
    python3 webapp/server.py [port]
"""

import csv
import json
import os
import sys
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "expenses.csv")
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")
INDEX_FILE = os.path.join(BASE_DIR, "index.html")

CSV_HEADERS = ["id", "date", "description", "category", "amount", "type"]

DEFAULT_CONFIG = {
    "student_name": "Student",
    "full_name": "Student Name",
    "enrollment": "",
    "batch": "",
    "monthly_budget": 12000.0,
}

# Initial demo dataset matching the exact figures in Section 7 of the PDF report:
# Total Income = Rs. 12,000 | Total Expenses = Rs. 8,450 | Remaining = Rs. 3,550 | 24 Transactions
DEMO_TRANSACTIONS = [
    {"id": 1, "date": "2026-10-02", "description": "Lunch at Canteen", "category": "Food", "amount": 120.0, "type": "expense"},
    {"id": 2, "date": "2026-10-01", "description": "Metro Recharge", "category": "Transport", "amount": 300.0, "type": "expense"},
    {"id": 3, "date": "2026-09-30", "description": "Stationery", "category": "Study", "amount": 450.0, "type": "expense"},
    {"id": 4, "date": "2026-09-29", "description": "Received from Parents", "category": "Income", "amount": 5000.0, "type": "income"},
    {"id": 5, "date": "2026-09-28", "description": "Movie with Friends", "category": "Entertainment", "amount": 500.0, "type": "expense"},
    {"id": 6, "date": "2026-09-25", "description": "Mess & Snacks", "category": "Food", "amount": 640.0, "type": "expense"},
    {"id": 7, "date": "2026-09-24", "description": "Hoodie & Essentials", "category": "Shopping", "amount": 400.0, "type": "expense"},
    {"id": 8, "date": "2026-09-22", "description": "Auto & Cab Fare", "category": "Transport", "amount": 490.0, "type": "expense"},
    {"id": 9, "date": "2026-09-21", "description": "Hostel Laundry", "category": "Others", "amount": 220.0, "type": "expense"},
    {"id": 10, "date": "2026-09-20", "description": "Dinner with Friends", "category": "Food", "amount": 550.0, "type": "expense"},
    {"id": 11, "date": "2026-09-18", "description": "Python Textbook", "category": "Study", "amount": 520.0, "type": "expense"},
    {"id": 12, "date": "2026-09-16", "description": "Streaming Subscription", "category": "Entertainment", "amount": 260.0, "type": "expense"},
    {"id": 13, "date": "2026-09-15", "description": "USB-C Cable", "category": "Shopping", "amount": 250.0, "type": "expense"},
    {"id": 14, "date": "2026-09-14", "description": "Groceries & Fruits", "category": "Food", "amount": 600.0, "type": "expense"},
    {"id": 15, "date": "2026-09-12", "description": "Bus Pass Renewal", "category": "Transport", "amount": 500.0, "type": "expense"},
    {"id": 16, "date": "2026-09-11", "description": "Mobile Recharge", "category": "Others", "amount": 250.0, "type": "expense"},
    {"id": 17, "date": "2026-09-08", "description": "Campus Cafe & Coffee", "category": "Food", "amount": 450.0, "type": "expense"},
    {"id": 18, "date": "2026-09-07", "description": "Bowling Night", "category": "Entertainment", "amount": 250.0, "type": "expense"},
    {"id": 19, "date": "2026-09-06", "description": "Lab Printouts & Binding", "category": "Study", "amount": 300.0, "type": "expense"},
    {"id": 20, "date": "2026-09-05", "description": "Airport Shuttle", "category": "Transport", "amount": 400.0, "type": "expense"},
    {"id": 21, "date": "2026-09-04", "description": "Water Bottle", "category": "Shopping", "amount": 200.0, "type": "expense"},
    {"id": 22, "date": "2026-09-03", "description": "Weekly Tiffin", "category": "Food", "amount": 600.0, "type": "expense"},
    {"id": 23, "date": "2026-09-02", "description": "Pharmacy & First Aid", "category": "Others", "amount": 200.0, "type": "expense"},
    {"id": 24, "date": "2026-09-01", "description": "Monthly Allowance", "category": "Income", "amount": 7000.0, "type": "income"},
]


def load_config():
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            merged = dict(DEFAULT_CONFIG)
            merged.update(data)
            return merged
    except (OSError, ValueError):
        return dict(DEFAULT_CONFIG)


def save_config(cfg):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def save_transactions(records):
    with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for rec in records:
            writer.writerow(
                {
                    "id": rec["id"],
                    "date": rec["date"],
                    "description": rec["description"],
                    "category": rec["category"],
                    "amount": f"{float(rec['amount']):.2f}",
                    "type": rec["type"],
                }
            )


def load_transactions():
    if not os.path.exists(DATA_FILE):
        save_transactions(DEMO_TRANSACTIONS)
        return [dict(r) for r in DEMO_TRANSACTIONS]

    records = []
    try:
        with open(DATA_FILE, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for idx, row in enumerate(reader, start=1):
                try:
                    amount = float(row["amount"])
                    if amount <= 0:
                        continue
                    rec_id = int(row.get("id") or idx)
                    rec_type = (row.get("type") or "expense").strip().lower()
                    if rec_type not in ("expense", "income"):
                        rec_type = "expense"
                    records.append(
                        {
                            "id": rec_id,
                            "date": row["date"].strip(),
                            "description": row.get("description", "").strip(),
                            "category": row["category"].strip(),
                            "amount": amount,
                            "type": rec_type,
                        }
                    )
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError:
        return []
    return records


def validate_transaction(payload):
    # Validate amount
    raw_amount = payload.get("amount", "")
    try:
        amount = float(raw_amount)
    except (ValueError, TypeError):
        return False, "Invalid numeric input. Please enter a valid number."
    if amount <= 0:
        return False, "Invalid input: amount must be greater than 0."

    # Validate date
    date_text = str(payload.get("date", "")).strip()
    if not date_text:
        date_text = datetime.now().strftime("%Y-%m-%d")
    else:
        try:
            date_text = datetime.strptime(date_text, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            return False, "Invalid date format. Please use YYYY-MM-DD."

    # Validate category
    category = str(payload.get("category", "")).strip()
    if not category:
        return False, "Category cannot be empty."

    rec_type = str(payload.get("type", "expense")).strip().lower()
    if category.lower() == "income":
        rec_type = "income"
    if rec_type not in ("expense", "income"):
        rec_type = "expense"

    description = str(payload.get("description", "")).strip() or f"{category} Expense"

    return True, {
        "date": date_text,
        "description": description,
        "category": category,
        "amount": round(amount, 2),
        "type": rec_type,
    }


class ExpenseHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Clean concise logging
        sys.stdout.write(f"[{self.log_date_time_string()}] {format % args}\n")
        sys.stdout.flush()

    def _send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            return json.loads(raw.decode("utf-8"))
        except ValueError:
            return None

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            try:
                with open(INDEX_FILE, "rb") as f:
                    content = f.read()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            except OSError:
                self.send_error(HTTPStatus.NOT_FOUND, "index.html not found")
            return

        if path == "/api/state":
            records = load_transactions()
            cfg = load_config()
            self._send_json(HTTPStatus.OK, {"transactions": records, "config": cfg})
            return

        if path == "/api/export.csv":
            load_transactions()
            with open(DATA_FILE, "rb") as f:
                content = f.read()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header(
                "Content-Disposition", 'attachment; filename="expenses.csv"'
            )
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        payload = self._read_json()
        if payload is None:
            self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Invalid JSON"})
            return

        if path == "/api/transactions":
            ok, result = validate_transaction(payload)
            if not ok:
                self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": result})
                return
            records = load_transactions()
            next_id = max((r["id"] for r in records), default=0) + 1
            record = {"id": next_id, **result}
            records.insert(0, record)
            save_transactions(records)
            self._send_json(
                HTTPStatus.CREATED,
                {"ok": True, "message": "Expense saved.", "transaction": record},
            )
            return

        if path == "/api/config":
            cfg = load_config()
            if "monthly_budget" in payload:
                try:
                    budget = float(payload["monthly_budget"])
                    if budget <= 0:
                        self._send_json(
                            HTTPStatus.BAD_REQUEST,
                            {"ok": False, "error": "Invalid input: amount must be greater than 0."},
                        )
                        return
                    cfg["monthly_budget"] = round(budget, 2)
                except (ValueError, TypeError):
                    self._send_json(
                        HTTPStatus.BAD_REQUEST,
                        {"ok": False, "error": "Invalid numeric input. Please enter a valid number."},
                    )
                    return
            if "student_name" in payload and str(payload["student_name"]).strip():
                cfg["student_name"] = str(payload["student_name"]).strip()
            if "full_name" in payload and str(payload["full_name"]).strip():
                cfg["full_name"] = str(payload["full_name"]).strip()
            save_config(cfg)
            self._send_json(HTTPStatus.OK, {"ok": True, "config": cfg})
            return

        if path == "/api/reset":
            save_transactions(DEMO_TRANSACTIONS)
            save_config(DEFAULT_CONFIG)
            self._send_json(
                HTTPStatus.OK,
                {
                    "ok": True,
                    "transactions": load_transactions(),
                    "config": load_config(),
                },
            )
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/transactions/"):
            raw_id = path.rsplit("/", 1)[-1]
            try:
                target_id = int(raw_id)
            except ValueError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Invalid ID"})
                return
            records = load_transactions()
            updated = [r for r in records if r["id"] != target_id]
            if len(updated) == len(records):
                self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Record not found"})
                return
            save_transactions(updated)
            self._send_json(HTTPStatus.OK, {"ok": True})
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")


def run_server(host="127.0.0.1", port=8080):
    load_transactions()
    load_config()
    server = ThreadingHTTPServer((host, port), ExpenseHandler)
    print(f"Student Expense Manager Web App running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_server(port=port)

