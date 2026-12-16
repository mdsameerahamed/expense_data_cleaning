"""
Expense Data Cleaning & Exploratory Analysis
Run: python expense_analysis.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "expenses.csv"
CLEAN_FILE = BASE_DIR / "clean.csv"
SUMMARY_FILE = BASE_DIR / "category_totals.csv"
CHART_FILE = BASE_DIR / "category_expenses.png"

REQUIRED_COLUMNS = ["date", "category", "description", "amount", "payment_method"]

def clean_expenses(data: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy; do not modify the caller's DataFrame."""
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in data.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    cleaned = data[REQUIRED_COLUMNS].copy()
    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce")
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    cleaned["amount"] = cleaned["amount"].where(np.isfinite(cleaned["amount"]))
    for col in ["category", "description", "payment_method"]:
        cleaned[col] = cleaned[col].astype("string").str.strip()
        cleaned[col] = cleaned[col].replace("", pd.NA)

    # A transaction without a valid date or amount cannot be analysed reliably.
    cleaned = cleaned.dropna(subset=["date", "amount"])
    # Expenses cannot be negative. Zero-value transactions are retained as valid boundary values.
    cleaned = cleaned[cleaned["amount"] >= 0]
    # Keep rows with unknown category, but label them consistently.
    cleaned["category"] = cleaned["category"].fillna("Uncategorized")
    cleaned["description"] = cleaned["description"].fillna("No description")
    cleaned["payment_method"] = cleaned["payment_method"].fillna("Unknown")
    # Remove exact duplicate transactions after standardising values.
    cleaned = cleaned.drop_duplicates()
    cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")
    cleaned["amount"] = cleaned["amount"].round(2)
    return cleaned.reset_index(drop=True)

def category_summary(cleaned: pd.DataFrame) -> pd.DataFrame:
    """Calculate total spend and transaction count for each category."""
    if cleaned.empty:
        return pd.DataFrame(columns=["category", "total_expense", "transaction_count"])
    summary = (cleaned.groupby("category", as_index=False)
               .agg(total_expense=("amount", "sum"),
                    transaction_count=("amount", "size"))
               .sort_values("total_expense", ascending=False))
    summary["total_expense"] = summary["total_expense"].round(2)
    return summary.reset_index(drop=True)

def save_chart(summary: pd.DataFrame, output_path: Path) -> None:
    plt.figure(figsize=(9, 5))
    if summary.empty:
        plt.text(0.5, 0.5, "No expense data available", ha="center", va="center")
        plt.xticks([])
        plt.yticks([])
    else:
        plt.bar(summary["category"], summary["total_expense"])
        plt.xlabel("Expense category")
        plt.ylabel("Total expense")
        plt.title("Category-wise Expense Totals")
        plt.xticks(rotation=25, ha="right")
        plt.grid(axis="y", linestyle="--", alpha=0.35)
        for index, value in enumerate(summary["total_expense"]):
            plt.text(index, value, f"₹{value:.0f}", ha="center", va="bottom")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()

def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")
    original = pd.read_csv(INPUT_FILE)
    cleaned = clean_expenses(original)
    summary = category_summary(cleaned)
    cleaned.to_csv(CLEAN_FILE, index=False)
    summary.to_csv(SUMMARY_FILE, index=False)
    save_chart(summary, CHART_FILE)
    print(f"Original records: {len(original)}")
    print(f"Cleaned records: {len(cleaned)}")
    print(f"Removed records: {len(original) - len(cleaned)}")
    print("\nCategory-wise totals:")
    print(summary.to_string(index=False))
    print(f"\nSaved: {CLEAN_FILE.name}, {SUMMARY_FILE.name}, {CHART_FILE.name}")

if __name__ == "__main__":
    main()
