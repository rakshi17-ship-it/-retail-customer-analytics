
# ==========================================================
# Project: Retail Analytics & Customer Segmentation
# File: 01_data_cleaning.py
# Purpose: Data Cleaning, Feature Engineering and Validation
# ==========================================================

import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================================
# 1. Define File Paths
# ==========================================================

base_dir = Path(__file__).resolve().parent.parent
data_dir = base_dir / "data"

file_path = data_dir / "Online Retail.csv"

# ==========================================================
# 2. Load Dataset
# ==========================================================

df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype={"InvoiceNo": str, "StockCode": str},
    low_memory=False
)

original_rows = len(df)

print("Dataset loaded successfully!")

print("\nOriginal Dataset Shape:")
print(df.shape)

print("\nFirst Five Records:")
print(df.head())

print("\nDataset Information:")
df.info()

# ==========================================================
# 3. Standardize Column Names
# ==========================================================

df.rename(columns={
    "InvoiceNo": "invoice_no",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "UnitPrice": "unit_price",
    "CustomerID": "customer_id",
    "Country": "country"
}, inplace=True)

print("\nStandardized Column Names:")
print(df.columns.tolist())

# ==========================================================
# 4. Missing Value Analysis
# ==========================================================

missing_summary = pd.DataFrame({
    "missing_count": df.isnull().sum(),
    "missing_percentage": (
        df.isnull().mean() * 100
    ).round(2)
})

print("\nMissing Value Summary:")
print(missing_summary)

# ==========================================================
# 5. Duplicate Handling
# ==========================================================

duplicate_count = df.duplicated().sum()

print("\nDuplicate Records:", duplicate_count)

# Remove exact duplicate records
df = df.drop_duplicates().copy()

print("Shape After Removing Duplicates:", df.shape)

# ==========================================================
# 6. Clean Text Columns
# ==========================================================

text_columns = [
    "invoice_no",
    "stock_code",
    "description",
    "country"
]

for col in text_columns:
    df[col] = df[col].astype("string").str.strip()
    df[col] = df[col].replace("", pd.NA)

df["invoice_no"] = df["invoice_no"].str.upper()
df["stock_code"] = df["stock_code"].str.upper()
df["description"] = df["description"].str.upper()
df["country"] = df["country"].str.title()

# Fill missing descriptions and countries
df["description"] = df["description"].fillna(
    "UNKNOWN PRODUCT"
)

df["country"] = df["country"].fillna("Unknown")

# ==========================================================
# 7. Convert Data Types
# ==========================================================

df["invoice_date"] = pd.to_datetime(
    df["invoice_date"],
    dayfirst=True,
    errors="coerce"
)

df["quantity"] = pd.to_numeric(
    df["quantity"],
    errors="coerce"
)

df["unit_price"] = pd.to_numeric(
    df["unit_price"],
    errors="coerce"
)

df["customer_id"] = pd.to_numeric(
    df["customer_id"],
    errors="coerce"
).astype("Int64")

print("\nUpdated Data Types:")
print(df.dtypes)

# ==========================================================
# 8. Identify Invalid Records
# ==========================================================

invalid_mask = (
    df["invoice_no"].isna() |
    df["stock_code"].isna() |
    df["invoice_date"].isna() |
    df["quantity"].isna() |
    df["unit_price"].isna() |
    (df["quantity"] == 0) |
    (df["unit_price"] < 0)
)

invalid_records = df[invalid_mask].copy()

print("\nInvalid Records:", len(invalid_records))

# Keep invalid records separately for auditing
invalid_records.to_csv(
    data_dir / "invalid_records.csv",
    index=False
)

df = df[~invalid_mask].copy()

# ==========================================================
# 9. Identify Returns and Cancellations
# ==========================================================

df["is_cancelled"] = df["invoice_no"].str.startswith(
    "C", na=False
)

df["is_return"] = df["quantity"] < 0

df["transaction_type"] = np.select(
    [
        df["is_cancelled"],
        df["is_return"],
        df["unit_price"] == 0
    ],
    [
        "Cancellation",
        "Return",
        "Zero Price"
    ],
    default="Sale"
)

print("\nTransaction Type Summary:")
print(df["transaction_type"].value_counts())

# ==========================================================
# 10. Customer Identification Status
# ==========================================================

df["customer_status"] = np.where(
    df["customer_id"].isna(),
    "Unknown Customer",
    "Identified Customer"
)

print("\nCustomer Identification Summary:")
print(df["customer_status"].value_counts())

# ==========================================================
# 11. Feature Engineering
# ==========================================================

# Signed transaction amount
df["total_amount"] = (
    df["quantity"] * df["unit_price"]
).round(2)

# Gross sales revenue
df["sales_revenue"] = np.where(
    df["transaction_type"] == "Sale",
    df["total_amount"],
    0
)

# Value of negative-quantity returns
df["return_amount"] = np.where(
    df["quantity"] < 0,
    df["total_amount"].abs(),
    0
)

# Date-related features
df["year"] = df["invoice_date"].dt.year
df["month"] = df["invoice_date"].dt.month
df["month_name"] = df["invoice_date"].dt.month_name()

df["year_month"] = df["invoice_date"].dt.strftime(
    "%Y-%m"
)

df["quarter"] = df["invoice_date"].dt.quarter
df["day"] = df["invoice_date"].dt.day
df["day_name"] = df["invoice_date"].dt.day_name()
df["hour"] = df["invoice_date"].dt.hour

df["weekend_status"] = np.where(
    df["invoice_date"].dt.dayofweek >= 5,
    "Weekend",
    "Weekday"
)

df["time_of_day"] = pd.cut(
    df["hour"],
    bins=[-1, 5, 11, 17, 23],
    labels=[
        "Night",
        "Morning",
        "Afternoon",
        "Evening"
    ]
)

# ==========================================================
# 12. Create Separate Analytical Datasets
# ==========================================================

# Valid sales transactions
sales_df = df[
    df["transaction_type"] == "Sale"
].copy()

# Identified customers for RFM and cohort analysis
customer_df = sales_df[
    sales_df["customer_id"].notna()
].copy()

# Returns and cancellations
returns_df = df[
    df["is_cancelled"] | df["is_return"]
].copy()

# ==========================================================
# 13. Final Data Validation
# ==========================================================

print("\n========== DATA VALIDATION ==========")

print("Invalid Dates:",
      df["invoice_date"].isna().sum())

print("Missing Quantities:",
      df["quantity"].isna().sum())

print("Missing Unit Prices:",
      df["unit_price"].isna().sum())

print("Negative Unit Prices:",
      (df["unit_price"] < 0).sum())

print("Zero Quantities:",
      (df["quantity"] == 0).sum())

print("Remaining Exact Duplicates:",
      df.duplicated().sum())

print("Missing Customer IDs in Customer Dataset:",
      customer_df["customer_id"].isna().sum())

print("\nRemaining Missing Values:")
print(df.isnull().sum())

# ==========================================================
# 14. Data Cleaning Summary
# ==========================================================

print("\n========== CLEANING SUMMARY ==========")

print("Original Records:", original_rows)
print("Duplicates Removed:", duplicate_count)
print("Invalid Records Removed:", len(invalid_records))
print("Final Records:", len(df))
print("Final Columns:", df.shape[1])
print("Sales Records:", len(sales_df))
print("Customer Analysis Records:", len(customer_df))
print("Return and Cancellation Records:", len(returns_df))

print("Unique Identified Customers:",
      customer_df["customer_id"].nunique())

print("Unique Sales Orders:",
      sales_df["invoice_no"].nunique())

print("Unique Products:",
      sales_df["stock_code"].nunique())

print("Total Countries:",
      sales_df["country"].nunique())

print(f"Gross Sales Revenue: £{sales_df['sales_revenue'].sum():,.2f}")

print(f"Return Amount: £{df['return_amount'].sum():,.2f}")

print("\nDate Range:")
print("Start Date:", df["invoice_date"].min())
print("End Date:", df["invoice_date"].max())

# ==========================================================
# 15. Export Cleaned Datasets
# ==========================================================

df.to_csv(
    data_dir / "cleaned_retail.csv",
    index=False
)

sales_df.to_csv(
    data_dir / "retail_sales.csv",
    index=False
)

customer_df.to_csv(
    data_dir / "customer_transactions.csv",
    index=False
)

returns_df.to_csv(
    data_dir / "returns_cancellations.csv",
    index=False
)

missing_summary.to_csv(
    data_dir / "missing_value_summary.csv"
)

print("\nAll cleaned datasets exported successfully!")

print("\nOutput Folder:", data_dir)

print("\n========== DATA CLEANING COMPLETED ==========")

