"""
Student Expense Manager
Course: Computational Thinking and Programming (2026CSAE100)

A simple menu-driven Python program to record, store, and analyze student
expenses using CSV file storage and basic Python concepts.
"""

import csv
from datetime import datetime

DATA_FILE = "expenses.csv"
CSV_HEADERS = ["date", "category", "amount", "note"]
SUGGESTED_CATEGORIES = (
    "Food",
    "Travel",
    "Hostel",
    "Study",
    "Entertainment",
    "Shopping",
    "Personal",
    "Others",
)


def load_expenses(filename=DATA_FILE):
    """Load saved expense records from a CSV file."""
    expenses = []
    try:
        with open(filename, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    amount = float(row["amount"])
                    if amount > 0:
                        expenses.append(
                            {
                                "date": row["date"].strip(),
                                "category": row["category"].strip(),
                                "amount": amount,
                                "note": row.get("note", "").strip(),
                            }
                        )
                except (ValueError, KeyError, TypeError):
                    # Skip malformed rows safely
                    continue
    except FileNotFoundError:
        # First run: file does not exist yet
        return []
    return expenses


def save_expenses(expenses, filename=DATA_FILE):
    """Save all expense records to a CSV file."""
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for exp in expenses:
            writer.writerow(
                {
                    "date": exp["date"],
                    "category": exp["category"],
                    "amount": f"{exp['amount']:.2f}",
                    "note": exp["note"],
                }
            )


def validate_amount(amount_text):
    """Validate that the entered amount is a number greater than 0."""
    try:
        amount = float(amount_text)
    except ValueError:
        return False, "Invalid numeric input. Please enter a valid number."

    if amount <= 0:
        return False, "Invalid input: amount must be greater than 0."

    return True, amount


def validate_date(date_text):
    """Validate date in YYYY-MM-DD format; default to today if left blank."""
    date_text = date_text.strip()
    if not date_text:
        return True, datetime.now().strftime("%Y-%m-%d")

    try:
        parsed = datetime.strptime(date_text, "%Y-%m-%d")
        return True, parsed.strftime("%Y-%m-%d")
    except ValueError:
        return False, "Invalid date format. Please use YYYY-MM-DD."


def validate_category(category_text):
    """Validate that the category is not empty."""
    category = category_text.strip()
    if not category:
        return False, "Category cannot be empty."
    return True, category.title()


def add_expense_record(expenses, date_text, category_text, amount_text, note="", filename=DATA_FILE):
    """Validate inputs, add an expense to the list, and save to CSV."""
    ok_date, date_result = validate_date(date_text)
    if not ok_date:
        return False, date_result

    ok_cat, cat_result = validate_category(category_text)
    if not ok_cat:
        return False, cat_result

    ok_amt, amt_result = validate_amount(amount_text)
    if not ok_amt:
        return False, amt_result

    record = {
        "date": date_result,
        "category": cat_result,
        "amount": amt_result,
        "note": note.strip(),
    }
    expenses.append(record)
    save_expenses(expenses, filename)
    return True, "Expense saved."


def calculate_totals(expenses):
    """Calculate total spending and category-wise spending."""
    total = 0.0
    category_totals = {}

    for exp in expenses:
        amount = exp["amount"]
        category = exp["category"]
        total += amount
        category_totals[category] = category_totals.get(category, 0.0) + amount

    return total, category_totals


def get_budget_status(total_spending, budget):
    """Compare total spending with the user-defined budget."""
    remaining = budget - total_spending
    if remaining >= 0:
        return f"Within budget; Remaining = Rs. {remaining:.2f}"
    return f"Over budget; Exceeded by = Rs. {abs(remaining):.2f}"


def handle_add_expense(expenses):
    """Prompt the user for expense details and save the record."""
    print("\n--- Add Expense ---")
    print("Suggested categories:", ", ".join(SUGGESTED_CATEGORIES))

    category_text = input("Enter category: ")
    amount_text = input("Enter amount (Rs.): ")
    date_text = input("Enter date (YYYY-MM-DD) [Leave blank for today]: ")
    note = input("Enter note (optional): ")

    success, message = add_expense_record(
        expenses, date_text, category_text, amount_text, note
    )
    print(message)


def handle_view_expenses(expenses):
    """Display all saved expense records in a formatted table."""
    print("\n--- View Expenses ---")
    if not expenses:
        print("No expenses recorded yet.")
        return

    print(f"{'No.':<4} {'Date':<12} {'Category':<15} {'Amount (Rs.)':>12}  Note")
    print("-" * 65)
    for index, exp in enumerate(expenses, start=1):
        print(
            f"{index:<4} {exp['date']:<12} {exp['category']:<15} "
            f"{exp['amount']:>12.2f}  {exp['note']}"
        )

    total, _ = calculate_totals(expenses)
    print("-" * 65)
    print(f"Total Spending: Rs. {total:.2f}")


def handle_category_summary(expenses):
    """Display category-wise spending and percentage breakdown."""
    print("\n--- Category Summary ---")
    if not expenses:
        print("No expenses recorded yet.")
        return

    total, category_totals = calculate_totals(expenses)
    print(f"{'Category':<18} {'Amount (Rs.)':>14} {'Share':>10}")
    print("-" * 45)
    for category, amount in sorted(
        category_totals.items(), key=lambda item: item[1], reverse=True
    ):
        share = (amount / total) * 100 if total > 0 else 0
        print(f"{category:<18} {amount:>14.2f} {share:>9.1f}%")

    print("-" * 45)
    print(f"{'Total':<18} {total:>14.2f} {'100.0%':>10}")


def handle_budget_tracker(expenses, current_budget):
    """Set or check spending against a user-defined budget."""
    print("\n--- Budget Tracker ---")
    if current_budget is not None:
        print(f"Current Budget: Rs. {current_budget:.2f}")
        change = input("Enter new budget (or press Enter to keep current): ").strip()
    else:
        change = input("Enter your budget (Rs.): ").strip()

    if change:
        ok, result = validate_amount(change)
        if not ok:
            print(result)
            return current_budget
        current_budget = result

    if current_budget is None:
        print("No budget set.")
        return None

    total, _ = calculate_totals(expenses)
    print(f"Budget        : Rs. {current_budget:.2f}")
    print(f"Total Spent   : Rs. {total:.2f}")
    print(f"Status        : {get_budget_status(total, current_budget)}")
    return current_budget


def main():
    """Run the main menu loop for Student Expense Manager."""
    expenses = load_expenses()
    budget = None

    print("========================================")
    print("        STUDENT EXPENSE MANAGER         ")
    print("========================================")

    while True:
        print("\nMenu:")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Category Summary")
        print("4. Budget Tracker")
        print("5. Exit")

        choice = input("Enter your choice (1-5): ").strip()

        if choice == "1":
            handle_add_expense(expenses)
        elif choice == "2":
            handle_view_expenses(expenses)
        elif choice == "3":
            handle_category_summary(expenses)
        elif choice == "4":
            budget = handle_budget_tracker(expenses, budget)
        elif choice == "5":
            print("Goodbye! Your expenses are saved in", DATA_FILE)
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
