"""
Spending Analysis with pandas
Run: python spending_analysis.py
Or:  python spending_analysis.py --input data/your_expenses.csv

The script cleans a messy expense CSV, summarizes spending, creates two charts,
writes five plain-language findings, and saves a cleaned CSV.
"""
from pathlib import Path
import argparse
import re
import sys
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DEFAULT_INPUT = ROOT / "data" / "messy_expenses.csv"
OUTPUT_DIR = ROOT / "output"

DATE_CANDIDATES = ["date", "expense_date", "transaction_date", "day"]
AMOUNT_CANDIDATES = ["amount", "price", "cost", "spent", "expense", "total"]
CATEGORY_CANDIDATES = ["category", "type", "expense_category", "spending_category"]

def normalize_name(name):
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")

def find_column(columns, candidates, label):
    normalized = {normalize_name(c): c for c in columns}
    for candidate in candidates:
        if candidate in normalized:
            return normalized[candidate]
    # Allow columns such as "Expense Amount" or "Transaction Date".
    for key, original in normalized.items():
        if any(candidate in key for candidate in candidates):
            return original
    raise ValueError(
        f"Could not identify the {label} column. Available columns: {list(columns)}. "
        f"Rename one column to Date, Amount, or Category."
    )

def clean_amount(value):
    if pd.isna(value):
        return None
    text = str(value).strip()
    if not text:
        return None
    negative = text.startswith("(") and text.endswith(")")
    text = text.replace(",", "")
    text = re.sub(r"[^0-9.\-]", "", text)
    try:
        number = float(text)
        return -abs(number) if negative else number
    except ValueError:
        return None

def clean_category(value):
    if pd.isna(value) or not str(value).strip():
        return "Uncategorized"
    raw = re.sub(r"\s+", " ", str(value).strip())
    key = re.sub(r"[^a-z]", "", raw.lower())
    known = {
        "food": "Food", "foods": "Food", "grocery": "Groceries",
        "groceries": "Groceries", "transport": "Transport",
        "transportation": "Transport", "travel": "Travel",
        "shopping": "Shopping", "entertainment": "Entertainment",
        "bills": "Bills", "utilities": "Bills", "health": "Health",
        "healthcare": "Health", "education": "Education",
        "rent": "Rent", "fuel": "Fuel"
    }
    return known.get(key, raw.title())

def main():
    parser = argparse.ArgumentParser(description="Clean and analyze expense data.")
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="Path to input CSV file")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.is_absolute():
        input_path = (Path.cwd() / input_path).resolve()
    if not input_path.exists():
        print(f"ERROR: File not found: {input_path}")
        print("Place your CSV in the data folder or run with --input path/to/file.csv")
        sys.exit(1)

    OUTPUT_DIR.mkdir(exist_ok=True)
    df = pd.read_csv(input_path)
    if df.empty:
        raise ValueError("The input CSV has no rows.")

    date_col = find_column(df.columns, DATE_CANDIDATES, "date")
    amount_col = find_column(df.columns, AMOUNT_CANDIDATES, "amount")
    category_col = find_column(df.columns, CATEGORY_CANDIDATES, "category")

    cleaned = df.copy()
    cleaned["Date"] = pd.to_datetime(cleaned[date_col], errors="coerce", dayfirst=True, format="mixed")
    cleaned["Amount"] = cleaned[amount_col].apply(clean_amount)
    cleaned["Category"] = cleaned[category_col].apply(clean_category)

    before = len(cleaned)
    cleaned = cleaned.dropna(subset=["Date", "Amount"])
    # Expenses should be positive values; negative/refund rows are excluded from spending totals.
    cleaned = cleaned[cleaned["Amount"] > 0].copy()
    cleaned = cleaned.drop_duplicates(subset=["Date", "Amount", "Category"])
    removed = before - len(cleaned)

    if cleaned.empty:
        raise ValueError("No valid expense rows remain after cleaning. Check date and amount formats.")

    cleaned["Month"] = cleaned["Date"].dt.to_period("M").astype(str)
    cleaned = cleaned.sort_values("Date")

    monthly = cleaned.groupby("Month")["Amount"].sum().sort_index()
    category = cleaned.groupby("Category")["Amount"].sum().sort_values(ascending=False)
    total = cleaned["Amount"].sum()

    # Save cleaned records.
    cleaned["Date"] = cleaned["Date"].dt.strftime("%Y-%m-%d")
    cleaned.to_csv(OUTPUT_DIR / "cleaned_expenses.csv", index=False)

    # Chart 1: monthly spending total.
    plt.figure(figsize=(10, 5))
    monthly.plot(kind="bar")
    plt.title("Monthly Spending Total")
    plt.xlabel("Month")
    plt.ylabel("Amount")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "monthly_spending.png", dpi=150)
    plt.close()

    # Chart 2: share of spending by category.
    plt.figure(figsize=(8, 6))
    category.plot(kind="pie", autopct="%1.1f%%", startangle=90)
    plt.title("Share of Spending by Category")
    plt.ylabel("")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "category_share.png", dpi=150)
    plt.close()

    # Save reusable summary tables.
    monthly.rename("Total_Amount").to_csv(OUTPUT_DIR / "monthly_summary.csv")
    category.rename("Total_Amount").to_csv(OUTPUT_DIR / "category_summary.csv")

    findings = []
    findings.append(f"Total recorded spending is {total:,.2f} across {len(cleaned)} valid transactions.")
    findings.append(f"The highest-spending category is {category.index[0]} ({category.iloc[0]:,.2f}, {category.iloc[0]/total:.1%} of total).")
    findings.append(f"The month with the highest spending is {monthly.idxmax()} ({monthly.max():,.2f}).")
    findings.append(f"The month with the lowest spending is {monthly.idxmin()} ({monthly.min():,.2f}).")
    findings.append(f"{removed} rows were removed because of invalid dates/amounts, non-positive amounts, or duplicate transactions.")

    report = [
        "SPENDING ANALYSIS – FIVE FINDINGS",
        "=================================",
        *[f"{i}. {item}" for i, item in enumerate(findings, 1)],
        "",
        f"Valid transactions: {len(cleaned)}",
        f"Rows removed: {removed}",
        f"Total spending: {total:,.2f}",
        "",
        "Monthly totals:",
        monthly.to_string(),
        "",
        "Category totals:",
        category.to_string(),
    ]
    (OUTPUT_DIR / "spending_summary.txt").write_text("\n".join(report), encoding="utf-8")

    print("\n".join(report))
    print("\nCompleted! Check the output folder for cleaned CSV, charts, summaries.")

if __name__ == "__main__":
    main()
