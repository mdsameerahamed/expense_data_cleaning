import unittest
import pandas as pd
from expense_analysis import clean_expenses, category_summary

class ExpenseCleaningTests(unittest.TestCase):
    def test_normal_case_removes_duplicate_and_fills_category(self):
        data = pd.DataFrame([
            ["2026-01-01", "Food", "Lunch", 100, "UPI"],
            ["2026-01-01", "Food", "Lunch", 100, "UPI"],
            ["2026-01-02", None, "Tea", 20, "Cash"],
        ], columns=["date", "category", "description", "amount", "payment_method"])
        result = clean_expenses(data)
        self.assertEqual(len(result), 2)
        self.assertIn("Uncategorized", result["category"].tolist())

    def test_missing_amount_and_invalid_date_are_removed(self):
        data = pd.DataFrame([
            ["2026-01-01", "Food", "Lunch", None, "UPI"],
            ["not-a-date", "Food", "Tea", 20, "Cash"],
            ["2026-01-03", "Food", "Snack", 30, "Cash"],
        ], columns=["date", "category", "description", "amount", "payment_method"])
        result = clean_expenses(data)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["amount"], 30)

    def test_boundary_zero_amount_is_retained(self):
        data = pd.DataFrame([
            ["2026-01-01", "Food", "Free sample", 0, "Cash"],
        ], columns=["date", "category", "description", "amount", "payment_method"])
        result = clean_expenses(data)
        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["amount"], 0)

    def test_negative_amount_is_removed(self):
        data = pd.DataFrame([
            ["2026-01-01", "Food", "Refund-like negative", -10, "UPI"],
        ], columns=["date", "category", "description", "amount", "payment_method"])
        self.assertTrue(clean_expenses(data).empty)

    def test_empty_dataset_and_summary(self):
        data = pd.DataFrame(columns=["date", "category", "description", "amount", "payment_method"])
        result = clean_expenses(data)
        self.assertTrue(result.empty)
        self.assertTrue(category_summary(result).empty)

    def test_missing_required_column_raises_error(self):
        data = pd.DataFrame({"date": ["2026-01-01"], "amount": [10]})
        with self.assertRaises(ValueError):
            clean_expenses(data)

if __name__ == "__main__":
    unittest.main()
