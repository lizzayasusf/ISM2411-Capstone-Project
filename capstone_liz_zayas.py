import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ---------------------------------
# 1. LOAD DATA
# ---------------------------------

DATA_FILE = "data/capstone_accounting.csv"

df = pd.read_csv(DATA_FILE)

print("Raw shape:", df.shape)
print("\nFirst 5 rows:")
print(df.head())

print("\nDataset Info:")
print(df.info())

print("\nMissing Values:")
print(df.isnull().sum())

print("\nSummary Statistics:")
print(df.describe(include="all"))

# ---------------------------------
# OBSERVATIONS
# ---------------------------------

# Missing values:
# - Invoice Date has missing values.
# - Department has 103 missing values.
# - Days To Pay has 96 missing values.

# Data quality issues found:
# - Invoice Date uses multiple date formats.
# - Some invoice dates are invalid.
# - Expense Category contains spelling errors.
# - Expense Category contains capitalization inconsistencies.
# - Duplicate records are present.
# - Amount contains dollar signs and commas and is stored as text.
# - Days To Pay contains extreme outliers such as 9999.
# - Some departments are missing.