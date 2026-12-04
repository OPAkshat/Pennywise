"""
Automated test cases matching Section 8 (Testing) of the project report.
"""

import os
import tempfile

from expense_manager import (
    add_expense_record,
    calculate_totals,
    get_budget_status,
    load_expenses,
)


def run_tests():
    with tempfile.TemporaryDirectory() as tmpdir:
        test_csv = os.path.join(tmpdir, "test_expenses.csv")
        expenses = load_expenses(test_csv)
        assert expenses == [], "Missing CSV should return empty list"

        # Test 1: Food, 250 -> Expense saved
        ok, msg = add_expense_record(
            expenses, "2026-10-02", "Food", "250", "Lunch at Canteen", filename=test_csv
        )
        assert ok is True and msg == "Expense saved.", f"Test 1 failed: {ok}, {msg}"

        # Test 2: Travel, 120 -> Expense saved
        ok, msg = add_expense_record(
            expenses, "2026-10-02", "Travel", "120", "Auto fare", filename=test_csv
        )
        assert ok is True and msg == "Expense saved.", f"Test 2 failed: {ok}, {msg}"

        # Verify CSV persistence
        reloaded = load_expenses(test_csv)
        assert len(reloaded) == 2, f"Expected 2 saved records, got {len(reloaded)}"

        # Test 3: Budget = 5000; Total = 370 -> Within budget; Remaining = 4630
        total, by_category = calculate_totals(reloaded)
        assert total == 370.0, f"Expected total 370.0, got {total}"
        assert by_category == {"Food": 250.0, "Travel": 120.0}, f"Unexpected categories: {by_category}"
        status = get_budget_status(total, 5000.0)
        assert "Within budget; Remaining = Rs. 4630.00" == status, f"Test 3 failed: {status}"

        # Test 4: Amount = 0 -> Reject input: amount > 0
        ok, msg = add_expense_record(
            expenses, "2026-10-02", "Food", "0", "", filename=test_csv
        )
        assert ok is False and "greater than 0" in msg, f"Test 4 failed: {ok}, {msg}"

        # Test 5: Amount = abc -> Reject invalid numeric input
        ok, msg = add_expense_record(
            expenses, "2026-10-02", "Food", "abc", "", filename=test_csv
        )
        assert ok is False and "Invalid numeric input" in msg, f"Test 5 failed: {ok}, {msg}"

        # Extra edge cases: negative amount, invalid date, over budget
        ok, _ = add_expense_record(
            expenses, "2026-10-02", "Food", "-50", "", filename=test_csv
        )
        assert ok is False, "Negative amount should be rejected"

        ok, _ = add_expense_record(
            expenses, "02-10-2026", "Food", "50", "", filename=test_csv
        )
        assert ok is False, "Wrong date format should be rejected"

        over = get_budget_status(6000.0, 5000.0)
        assert "Over budget; Exceeded by = Rs. 1000.00" == over, f"Over budget test failed: {over}"

    print("All tests passed! (5 report test cases + 3 edge cases)")


if __name__ == "__main__":
    run_tests()
