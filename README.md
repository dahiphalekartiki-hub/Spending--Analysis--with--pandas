# Spending Analysis with pandas

## What this project does
1. Loads an expense CSV file with pandas.
2. Cleans date, amount and category values.
3. Removes rows with invalid dates/amounts, non-positive amounts and duplicate transactions.
4. Groups expenses by month and category.
5. Creates two matplotlib charts:
   - `monthly_spending.png` – monthly spending total
   - `category_share.png` – share of spending by category
6. Writes five findings in `spending_summary.txt`.
7. Saves the cleaned data as `cleaned_expenses.csv`.

## Setup in VS Code (Windows)
1. Extract this ZIP.
2. Open the extracted `spending_analysis_pandas_project` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment (recommended):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
5. Install libraries:
   ```powershell
   python -m pip install -r requirements.txt
   ```
6. Run:
   ```powershell
   python spending_analysis.py
   ```

## IMPORTANT: Use your original task data
The CSV in `data/messy_expenses.csv` is only demonstration data. To use the actual file from your task kit:
- Copy the original messy expenses CSV into the `data` folder.
- Either rename it to `messy_expenses.csv` (replace the demo file), then run the normal command; OR keep its name and run:
  ```powershell
  python spending_analysis.py --input "data/your_original_file.csv"
  ```
- The input file must have columns that identify Date, Amount and Category. Column names such as `Expense Date`, `Amount (INR)`, and `Expense Category` are also recognized.
- If the script reports that it cannot identify a column, rename the three relevant columns to `Date`, `Amount`, and `Category`.

## Output files
After running, open the `output` folder:
- `cleaned_expenses.csv`
- `monthly_spending.png`
- `category_share.png`
- `monthly_summary.csv`
- `category_summary.csv`
- `spending_summary.txt`

## Submission checklist
Submit your Colab/Jupyter notebook or GitHub repository link together with the two charts and cleaned CSV. This project provides a Python script version; you can upload the folder to GitHub. If your instructor specifically requires a notebook, create/open a Jupyter notebook and copy the code from `spending_analysis.py` into cells, or ask me to convert this project into a notebook.

## Troubleshooting
- If `pip` is missing: run `python -m ensurepip --upgrade`, then `python -m pip install --upgrade pip`.
- If `python` is not recognized, try `py` instead of `python`.
- If dates are in day/month/year format, the script uses `dayfirst=True`.
