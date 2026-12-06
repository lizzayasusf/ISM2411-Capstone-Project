"""
ISM2411 Capstone - Accounting Analysis

Author: Liz Zayas
Date: December 6th 2026

Business Questions:
1. Which vendors receive the largest total payments?
2. Which departments spend the most money?
3. Which vendors are paid late most often?

AI Disclosure:
Used Microsoft Copilot to help understand project requirements, identify data quality issues, troubleshoot setup problems, and
review code structure.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# --- 1. LOAD ----------------------------------

DATA_FILE = "data/capstone_accounting.csv"

df = pd.read_csv(DATA_FILE)

print("Raw shape:", df.shape)

print("\nFirst 5 rows:")
print(df.head())

print("\nDataset Info:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

print("\nSummary Statistics:")
print(df.describe(include="all"))

print("\nExpense Categories:")
print(df["Expense Category"].unique())

print("\nDepartments:")
print(df["Department"].unique())

print("\nPayment Terms:")
print(df["Payment Terms"].unique())


# Observations:
# - Invoice Date contains missing values.
# - Department contains missing values.
# - Days To Pay contains missing values.
# - Amount contains dollar signs and commas.
# - Expense Category contains capitalization inconsistencies.
# - Expense Category contains spelling errors.
# - Duplicate records appear to exist.
# - Invoice Date contains mixed date formats.
# - Days To Pay contains extreme outliers (ex: 9999).


# --- 2. CLEAN ----------------------------------

# Standardize column names
# Reason: Consistent lowercase names are easier to work with.

df.columns = (
    df.columns
    .str.lower()
    .str.replace(" ", "_")
)

print("\nColumn Names:")
print(df.columns.tolist())

# Convert Amount from text to numeric
# Reason: Amount contains dollar signs and commas, which prevent mathematical calculations.

df["amount"] = (
    df["amount"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)

df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

print("\nAmount Data Type:")
print(df["amount"].dtype)

print("\nAmount Summary:")
print(df["amount"].describe())

# Parse invoice_date column
# Reason: Invoice Date contains mixed formats and invalid dates.
# Invalid dates will be converted to NaT (missing date values).

df["invoice_date"] = pd.to_datetime(
    df["invoice_date"],
    errors="coerce"
)

print("\nInvoice Date Summary:")
print(df["invoice_date"].describe())

print("\nMissing Invoice Dates:")
print(df["invoice_date"].isnull().sum())

# Drop rows missing invoice dates
# Reason: Time-based analysis requires a valid invoice date.

df = df.dropna(subset=["invoice_date"])

print("\nShape After Removing Missing Invoice Dates:")
print(df.shape)

# Cannot perform spending analysis without an invoice date

# Fix expense_category capitalization and spacing
# Reason: Categories should be consistent for accurate grouping and analysis.

df["expense_category"] = (
    df["expense_category"]
    .str.strip()
    .str.title()
)

# Fix known misspellings
# Reason: Different spellings represent the same category.

df["expense_category"] = df["expense_category"].replace({
    "Office Suplies": "Office Supplies",
    "Sofware": "Software"
})

print("\nExpense Categories After Cleaning:")
print(sorted(df["expense_category"].unique()))

# Check missing department values
print("\nMissing Departments:")
print(df["department"].isnull().sum())

# Fill missing department values
# Reason: Department is useful for grouping, but the transaction still contains valuable financial information. Missing departments
# are labeled as "Unknown" rather than removing the record.

df["department"] = df["department"].fillna("Unknown")

print("\nMissing Departments After Cleaning:")
print(df["department"].isnull().sum())

# Check Days To Pay
print("\nDays To Pay Summary:")
print(df["days_to_pay"].describe())

print("\nMissing Days To Pay:")
print(df["days_to_pay"].isnull().sum())

# Remove impossible Days To Pay values
# Reason: A value of 9999 is not a realistic payment period and would distort summary statistics and analysis.

df = df[df["days_to_pay"] != 9999]


# Fill missing Days To Pay values with the median
# Reason: Missing values represent a small percentage of the data. Median is less sensitive to outliers than the mean.

df["days_to_pay"] = (
    df["days_to_pay"]
    .fillna(df["days_to_pay"].median())
)

print("\nDays To Pay After Cleaning:")
print(df["days_to_pay"].describe())

print("\nMissing Days To Pay After Cleaning:")
print(df["days_to_pay"].isnull().sum())

# Remove duplicate records
# Reason: Duplicate transactions would inflate spending totals and distort business analysis.

rows_before = df.shape[0]

df = df.drop_duplicates()

rows_after = df.shape[0]

print("\nRows Before Duplicate Removal:")
print(rows_before)

print("\nRows After Duplicate Removal:")
print(rows_after)

print("\nDuplicates Removed:")
print(rows_before - rows_after)

# --- 3. DERIVED COLUMNS ------------------------

# Create month column
# Reason: Makes monthly spending analysis easier.

df["month"] = df["invoice_date"].dt.month_name()


# Create late_payment flag
# Reason: Allows analysis of vendors paid after terms.

df["allowed_days"] = (
    df["payment_terms"]
    .str.extract(r'(\d+)')
    .astype(float)
)

df["late_payment"] = (
    df["days_to_pay"] > df["allowed_days"]
)

print("\nLate Payment Counts:")
print(df["late_payment"].value_counts())


# --- 4. DESCRIPTIVE SUMMARY --------------------

# Summary statistics for cleaned dataset

print("\n--- DESCRIPTIVE SUMMARY ---")

print("\nDataset Shape:")
print(df.shape)

print("\nTotal Spending:")
print(df["amount"].sum())

print("\nAverage Invoice Amount:")
print(df["amount"].mean())

print("\nInvoices by Department:")
print(df["department"].value_counts())

print("\nInvoices by Expense Category:")
print(df["expense_category"].value_counts())


# --- 5. BUSINESS QUESTION 1 --------------------

# Question:
# Which vendors receive the largest total payments?

vendor_totals = (
    df.groupby("vendor")["amount"]
    .sum()
    .sort_values(ascending=False)
)

top_vendors = vendor_totals.head(10)

print("\nTop 10 Vendors by Total Payments:")
print(top_vendors)

plt.figure(figsize=(10, 6))

top_vendors.plot(kind="bar")

plt.title("Top 10 Vendors by Total Payments")
plt.xlabel("Vendor")
plt.ylabel("Total Payments ($)")

plt.xticks(rotation=45)
plt.grid(axis="y", linestyle="--", alpha=0.7)
plt.tight_layout()

plt.savefig("charts/chart1_top_vendors.png")

plt.close()

# --- 6. BUSINESS QUESTION 2 --------------------

print("Starting Question 2")

# Question:
# Which departments spend the most money?

department_totals = (
    df.groupby("department")["amount"]
    .sum()
    .sort_values(ascending=False)
)

print("\nDepartment Spending:")
print(department_totals)

print("Question 2 analysis complete")
print("Starting Question 2 chart")

plt.figure(figsize=(10, 6))

department_totals.plot(kind="bar")

plt.title("Total Spending by Department")
plt.xlabel("Department")
plt.ylabel("Total Spending ($)")

plt.xticks(rotation=45)

plt.grid(axis="y", linestyle="--", alpha=0.7)

plt.tight_layout()

plt.savefig("charts/chart2_department_spending.png")

plt.close()
print("Question 2 chart complete")

# --- 7. BUSINESS QUESTION 3 --------------------

# Question:
# Which vendors are paid late most often?

late_vendor_pct = (
    df.groupby("vendor")["late_payment"]
    .mean()
    .sort_values(ascending=False)
)

top_late_vendors = late_vendor_pct.head(10)

print("\nVendors With Highest Late Payment Rate:")
print(top_late_vendors)

plt.figure(figsize=(10, 6))

top_late_vendors.plot(kind="bar")

plt.title("Vendors With Highest Late Payment Rate")
plt.xlabel("Vendor")
plt.ylabel("Late Payment Rate")

plt.xticks(rotation=45)

plt.grid(axis="y", linestyle="--", alpha=0.7)

plt.tight_layout()

plt.savefig("charts/chart3_late_payment_rate.png")

plt.close()

print("Question 3 complete")

# --- 8. SAVE CLEAN DATA ------------------------

df.to_csv("data/clean_data.csv", index=False)

print("\nClean dataset saved successfully.")
