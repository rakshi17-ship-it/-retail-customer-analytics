
# ==========================================================
# Project: Retail Analytics & Customer Segmentation
# File: 04_cohort_analysis.py
# Purpose: Cohort and Customer Retention Analysis
# ==========================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ==========================================================
# 1. Define File Paths
# ==========================================================

base_dir = Path(__file__).resolve().parent.parent

data_dir = base_dir / "data"
vis_dir = base_dir / "visualizations"
summary_dir = base_dir / "reports"

vis_dir.mkdir(exist_ok=True)
summary_dir.mkdir(exist_ok=True)

# ==========================================================
# 2. Load Customer Transaction Dataset
# ==========================================================

df = pd.read_csv(
    data_dir / "customer_transactions.csv",
    parse_dates=["invoice_date"],
    dtype={"customer_id": "Int64"}
)

coverage = pd.read_csv(
    data_dir / "cleaned_retail.csv",
    usecols=["invoice_date"],
    parse_dates=["invoice_date"]
)

start_date = coverage["invoice_date"].min()
end_date = coverage["invoice_date"].max()

print("Dataset loaded successfully!")

print("Observation Start:", start_date)
print("Observation End:", end_date)

# ==========================================================
# 3. Identify Purchase Month
# ==========================================================

df["purchase_month"] = (
    df["invoice_date"]
    .dt.to_period("M")
    .dt.to_timestamp()
)

# One row per customer per active month

customer_months = (
    df[["customer_id", "purchase_month"]]
    .drop_duplicates()
    .copy()
)

# ==========================================================
# 4. Identify Cohort Month
# ==========================================================

customer_months["cohort_month"] = (
    customer_months.groupby("customer_id")
    ["purchase_month"]
    .transform("min")
)

print("\n========== CUSTOMER COHORT SAMPLE ==========")

print(customer_months.head(10))

# ==========================================================
# 5. Calculate Cohort Index
# ==========================================================

customer_months["cohort_index"] = (

    (
        customer_months["purchase_month"].dt.year
        - customer_months["cohort_month"].dt.year
    ) * 12

    +

    (
        customer_months["purchase_month"].dt.month
        - customer_months["cohort_month"].dt.month
    )
)

# M0 = First observed purchase month
# M1 = One month after the first purchase month

# ==========================================================
# 6. Calculate Cohort Sizes
# ==========================================================

cohort_sizes = (
    customer_months[
        customer_months["cohort_index"] == 0
    ]
    .groupby("cohort_month")
    .agg(
        cohort_size=("customer_id", "nunique")
    )
    .reset_index()
)

print("\n========== COHORT SIZES ==========")

print(cohort_sizes.to_string(index=False))

# ==========================================================
# 7. Calculate Active Customers
# ==========================================================

active_customers = (
    customer_months.groupby(
        ["cohort_month", "purchase_month"]
    )
    ["customer_id"]
    .nunique()
    .reset_index(name="active_customers")
)

# ==========================================================
# 8. Build Observed Cohort Periods
# ==========================================================

all_months = pd.DataFrame({
    "purchase_month": pd.date_range(
        start=start_date.to_period("M").to_timestamp(),
        end=end_date.to_period("M").to_timestamp(),
        freq="MS"
    )
})

cohort_data = cohort_sizes.merge(
    all_months,
    how="cross"
)

# Exclude months before the cohort started

cohort_data = cohort_data[
    cohort_data["purchase_month"]
    >= cohort_data["cohort_month"]
].copy()

cohort_data = cohort_data.merge(
    active_customers,
    on=["cohort_month", "purchase_month"],
    how="left",
    validate="one_to_one"
)

# Zero means no customers purchased in an observed month

cohort_data["active_customers"] = (
    cohort_data["active_customers"]
    .fillna(0)
    .astype(int)
)

# ==========================================================
# 9. Calculate Cohort Retention
# ==========================================================

cohort_data["cohort_index"] = (

    (
        cohort_data["purchase_month"].dt.year
        - cohort_data["cohort_month"].dt.year
    ) * 12

    +

    (
        cohort_data["purchase_month"].dt.month
        - cohort_data["cohort_month"].dt.month
    )
)

cohort_data["retention_rate"] = (
    cohort_data["active_customers"]
    / cohort_data["cohort_size"]
)

cohort_data["retention_pct"] = (
    cohort_data["retention_rate"] * 100
).round(2)

# ==========================================================
# 10. Identify Partial Months
# ==========================================================

first_month = start_date.to_period("M").to_timestamp()
last_month = end_date.to_period("M").to_timestamp()

first_month_partial = start_date.day != 1

last_month_partial = (
    end_date.day != end_date.days_in_month
)

cohort_data["is_partial_month"] = (

    (
        (cohort_data["purchase_month"] == first_month)
        & first_month_partial
    )

    |

    (
        (cohort_data["purchase_month"] == last_month)
        & last_month_partial
    )
)

cohort_data["is_partial_cohort"] = (

    (
        (cohort_data["cohort_month"] == first_month)
        & first_month_partial
    )

    |

    (
        (cohort_data["cohort_month"] == last_month)
        & last_month_partial
    )
)

# ==========================================================
# 11. Create Cohort Matrices
# ==========================================================

cohort_count_matrix = cohort_data.pivot(
    index="cohort_month",
    columns="cohort_index",
    values="active_customers"
)

retention_matrix = cohort_data.pivot(
    index="cohort_month",
    columns="cohort_index",
    values="retention_pct"
)

print("\n========== COHORT CUSTOMER COUNTS ==========")

print(cohort_count_matrix)

print("\n========== CUSTOMER RETENTION PERCENTAGES ==========")

print(retention_matrix.round(2))

# ==========================================================
# 12. Complete-Month Retention Heatmap
# ==========================================================

complete_data = cohort_data[
    ~cohort_data["is_partial_month"]
    & ~cohort_data["is_partial_cohort"]
].copy()

complete_matrix = complete_data.pivot(
    index="cohort_month",
    columns="cohort_index",
    values="retention_pct"
)

complete_matrix.index = (
    complete_matrix.index.strftime("%Y-%m")
)

complete_matrix.columns = [
    f"M{i}" for i in complete_matrix.columns
]

sns.set_theme(style="whitegrid")

plt.figure(figsize=(15, 8))

sns.heatmap(
    complete_matrix,
    annot=True,
    fmt=".1f",
    cmap="YlGnBu",
    mask=complete_matrix.isna(),
    vmin=0,
    vmax=100,
    linewidths=0.5,
    cbar_kws={"label": "Retention Rate (%)"}
)

plt.title("Monthly Customer Retention Heatmap")
plt.xlabel("Months Since First Observed Purchase")
plt.ylabel("Customer Cohort")

plt.tight_layout()

plt.savefig(
    vis_dir / "15_cohort_retention_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================================
# 13. New vs Returning Customers
# ==========================================================

customer_months["customer_type"] = np.where(
    customer_months["cohort_index"] == 0,
    "New Customer",
    "Returning Customer"
)

monthly_customer_activity = (
    customer_months.groupby(
        ["purchase_month", "customer_type"]
    )
    ["customer_id"]
    .nunique()
    .reset_index(name="customer_count")
)

customer_activity_matrix = (
    monthly_customer_activity.pivot(
        index="purchase_month",
        columns="customer_type",
        values="customer_count"
    )
    .reindex(
        columns=["New Customer", "Returning Customer"]
    )
    .fillna(0)
    .astype(int)
)

customer_activity_matrix.index = (
    customer_activity_matrix.index.strftime("%Y-%m")
)

print("\n========== MONTHLY CUSTOMER ACTIVITY ==========")

print(customer_activity_matrix)

ax = customer_activity_matrix.plot(
    kind="bar",
    stacked=True,
    figsize=(13, 6),
    color=["#169A80", "#E8B65B"]
)

plt.title(
    "New vs Returning Customers "
    "(Final Month May Be Partial)"
)

plt.xlabel("Purchase Month")
plt.ylabel("Active Customers")
plt.xticks(rotation=45)
plt.legend(title="Customer Type")
plt.tight_layout()

plt.savefig(
    vis_dir / "16_new_vs_returning_customers.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================================
# 14. Average Retention by Cohort Age
# ==========================================================

average_retention = (
    complete_data.groupby("cohort_index")
    .agg(
        active_customers=("active_customers", "sum"),
        eligible_customers=("cohort_size", "sum"),
        cohorts_observed=("cohort_month", "nunique")
    )
    .reset_index()
)

average_retention["retention_pct"] = (
    average_retention["active_customers"]
    / average_retention["eligible_customers"]
    * 100
).round(2)

print("\n========== WEIGHTED RETENTION BY MONTH ==========")

print(average_retention.to_string(index=False))

plt.figure(figsize=(12, 6))

sns.lineplot(
    data=average_retention,
    x="cohort_index",
    y="retention_pct",
    marker="o",
    linewidth=3,
    color="#169A80"
)

plt.title("Weighted Customer Retention by Cohort Age")
plt.xlabel("Months Since First Observed Purchase")
plt.ylabel("Retention Rate (%)")
plt.ylim(0, 105)

plt.tight_layout()

plt.savefig(
    vis_dir / "17_average_retention_trend.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ==========================================================
# 15. Data Validation
# ==========================================================

total_customers = df["customer_id"].nunique()

cohort_customer_count = (
    cohort_sizes["cohort_size"].sum()
)

month_zero = cohort_data[
    cohort_data["cohort_index"] == 0
]

invalid_retention = (
    (cohort_data["retention_pct"] < 0)
    | (cohort_data["retention_pct"] > 100)
).sum()

print("\n========== COHORT VALIDATION ==========")

print("Total Customers:", total_customers)

print("Customers Assigned to Cohorts:", cohort_customer_count)

print("Invalid Retention Rates:", invalid_retention)

print(
    "Invalid Cohort Index:",
    (cohort_data["cohort_index"] < 0).sum()
)

print(
    "All Month 0 Retention Rates Equal 100%:",
    (month_zero["retention_pct"] == 100).all()
)

assert total_customers == cohort_customer_count

assert invalid_retention == 0

assert (month_zero["retention_pct"] == 100).all()

assert (cohort_data["cohort_index"] >= 0).all()

# ==========================================================
# 16. Export Cohort Reports
# ==========================================================

cohort_data.to_csv(
    data_dir / "cohort_retention.csv",
    index=False
)

cohort_count_matrix.to_csv(
    summary_dir / "cohort_customer_counts.csv"
)

retention_matrix.to_csv(
    summary_dir / "cohort_retention_matrix.csv"
)

cohort_sizes.to_csv(
    summary_dir / "cohort_sizes.csv",
    index=False
)

customer_activity_matrix.to_csv(
    summary_dir / "monthly_customer_activity.csv"
)

average_retention.to_csv(
    summary_dir / "average_retention.csv",
    index=False
)

print("\nAll cohort reports exported successfully!")

print("3 cohort visualization charts generated.")

print("\n========== COHORT ANALYSIS COMPLETED ==========")
