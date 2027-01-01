
# ==========================================================
# Project: Retail Analytics & Customer Segmentation
# File: 03_rfm_segmentation.py
# Purpose: RFM Customer Segmentation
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
# 2. Load Datasets
# ==========================================================

df = pd.read_csv(
    data_dir / "cleaned_retail.csv",
    parse_dates=["invoice_date"],
    dtype={
        "customer_id": "Int64",
        "invoice_no": str
    }
)

customer_df = pd.read_csv(
    data_dir / "customer_transactions.csv",
    parse_dates=["invoice_date"],
    dtype={
        "customer_id": "Int64",
        "invoice_no": str
    }
)

print("Datasets loaded successfully!")

# ==========================================================
# 3. Define Reference Date
# ==========================================================

reference_date = (
    df["invoice_date"].max().normalize()
    + pd.Timedelta(days=1)
)

print("\nReference Date:", reference_date)

# ==========================================================
# 4. Calculate RFM Metrics
# ==========================================================

rfm = (
    customer_df.groupby("customer_id")
    .agg(
        last_purchase=("invoice_date", "max"),
        frequency=("invoice_no", "nunique"),
        gross_monetary=("sales_revenue", "sum")
    )
    .reset_index()
)

rfm["recency"] = (
    reference_date
    - rfm["last_purchase"].dt.normalize()
).dt.days

# ==========================================================
# 5. Calculate Return-Adjusted Spending
# ==========================================================

customer_returns = (
    df[df["customer_id"].notna()]
    .groupby("customer_id")
    ["return_amount"]
    .sum()
    .reset_index()
)

rfm = rfm.merge(
    customer_returns,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

rfm["return_amount"] = (
    rfm["return_amount"].fillna(0)
)

rfm["monetary"] = (
    rfm["gross_monetary"]
    - rfm["return_amount"]
).round(2)

print("\n========== RFM METRICS ==========")

print(rfm.head())

print("\nRFM Statistical Summary:")

print(
    rfm[["recency", "frequency", "monetary"]]
    .describe()
    .round(2)
)

# ==========================================================
# 6. Separate Customers With Non-Positive Spending
# ==========================================================

scored = rfm[
    rfm["monetary"] > 0
].copy()

excluded = rfm[
    rfm["monetary"] <= 0
].copy()

excluded["segment"] = "Non-Positive Net Spend"

# ==========================================================
# 7. Calculate RFM Scores
# ==========================================================

# Customers with equal metric values receive equal scores.

scored["r_score"] = np.ceil(
    scored["recency"].rank(
        method="average",
        ascending=False,
        pct=True
    ) * 5
).clip(1, 5).astype(int)

scored["f_score"] = np.ceil(
    scored["frequency"].rank(
        method="average",
        ascending=True,
        pct=True
    ) * 5
).clip(1, 5).astype(int)

scored["m_score"] = np.ceil(
    scored["monetary"].rank(
        method="average",
        ascending=True,
        pct=True
    ) * 5
).clip(1, 5).astype(int)

# ==========================================================
# 8. Combined RFM Score
# ==========================================================

scored["rfm_score"] = (
    scored["r_score"].astype(str)
    + scored["f_score"].astype(str)
    + scored["m_score"].astype(str)
)

scored["rfm_total_score"] = (
    scored["r_score"]
    + scored["f_score"]
    + scored["m_score"]
)

print("\n========== RFM SCORES ==========")

print(
    scored[[
        "customer_id",
        "recency",
        "frequency",
        "monetary",
        "rfm_score",
        "rfm_total_score"
    ]].head(10)
)

# ==========================================================
# 9. Customer Segmentation
# ==========================================================

conditions = [

    # Champions
    (scored["r_score"] >= 4)
    & (scored["f_score"] >= 4)
    & (scored["m_score"] >= 4),

    # Loyal Customers
    (scored["r_score"] >= 3)
    & (scored["f_score"] >= 4),

    # At-Risk Customers
    (scored["r_score"] <= 2)
    & (
        (scored["f_score"] >= 3)
        | (scored["m_score"] >= 4)
    ),

    # Hibernating Customers
    (scored["r_score"] == 1)
    & (scored["f_score"] <= 2),

    # New Customers
    (scored["r_score"] >= 4)
    & (scored["frequency"] == 1),

    # Potential Loyalists
    (scored["r_score"] >= 4)
    & (scored["frequency"] > 1)
]

segments = [
    "Champions",
    "Loyal Customers",
    "At-Risk Customers",
    "Hibernating Customers",
    "New Customers",
    "Potential Loyalists"
]

scored["segment"] = np.select(
    conditions,
    segments,
    default="Needs Attention"
)

# Combine all customers

rfm = pd.concat(
    [scored, excluded],
    ignore_index=True
)

rfm = rfm.sort_values(
    "monetary",
    ascending=False
)

# ==========================================================
# 10. Business Recommendations
# ==========================================================

recommendations = {
    "Champions":
        "VIP rewards and exclusive offers",

    "Loyal Customers":
        "Introduce loyalty and referral programmes",

    "At-Risk Customers":
        "Run personalized re-engagement campaigns",

    "Hibernating Customers":
        "Offer targeted win-back promotions",

    "New Customers":
        "Provide welcome and second-purchase offers",

    "Potential Loyalists":
        "Encourage frequent purchases",

    "Needs Attention":
        "Send personalized product recommendations",

    "Non-Positive Net Spend":
        "Review returns and transaction adjustments"
}

rfm["recommendation"] = (
    rfm["segment"].map(recommendations)
)

# ==========================================================
# 11. Customer Segment Summary
# ==========================================================

segment_summary = (
    rfm.groupby("segment")
    .agg(
        customer_count=("customer_id", "nunique"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
        gross_revenue=("gross_monetary", "sum"),
        total_returns=("return_amount", "sum"),
        adjusted_revenue=("monetary", "sum")
    )
    .reset_index()
)

segment_summary["customer_share_pct"] = (
    segment_summary["customer_count"]
    / rfm["customer_id"].nunique()
    * 100
)

segment_summary["recommendation"] = (
    segment_summary["segment"].map(recommendations)
)

segment_summary = (
    segment_summary
    .round(2)
    .sort_values("customer_count", ascending=False)
)

print("\n========== CUSTOMER SEGMENT SUMMARY ==========")

print(segment_summary.to_string(index=False))

# ==========================================================
# 12. Visualization Settings
# ==========================================================

sns.set_theme(style="whitegrid")

colors = {
    "Champions": "#169A80",
    "Loyal Customers": "#6489DD",
    "Potential Loyalists": "#829E53",
    "New Customers": "#9874C9",
    "Needs Attention": "#E8B65B",
    "At-Risk Customers": "#D97742",
    "Hibernating Customers": "#D05B65",
    "Non-Positive Net Spend": "#8494AE"
}

def save_chart(filename):
    plt.tight_layout()
    plt.savefig(
        vis_dir / filename,
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()

# ==========================================================
# 13. Customer Segment Distribution
# ==========================================================

plt.figure(figsize=(12, 6))

plt.barh(
    segment_summary["segment"],
    segment_summary["customer_count"],
    color=[
        colors[s]
        for s in segment_summary["segment"]
    ]
)

plt.gca().invert_yaxis()

plt.title("Customer Segment Distribution")
plt.xlabel("Number of Customers")
plt.ylabel("Customer Segment")

save_chart("12_customer_segment_distribution.png")

# ==========================================================
# 14. Return-Adjusted Revenue by Segment
# ==========================================================

revenue_segments = segment_summary.sort_values(
    "adjusted_revenue",
    ascending=False
)

plt.figure(figsize=(12, 6))

plt.barh(
    revenue_segments["segment"],
    revenue_segments["adjusted_revenue"],
    color=[
        colors[s]
        for s in revenue_segments["segment"]
    ]
)

plt.gca().invert_yaxis()

plt.title("Return-Adjusted Revenue by Customer Segment")
plt.xlabel("Adjusted Revenue (£)")
plt.ylabel("Customer Segment")

save_chart("13_revenue_by_segment.png")

# ==========================================================
# 15. Recency vs Frequency Scatter Plot
# ==========================================================

plt.figure(figsize=(13, 7))

sns.scatterplot(
    data=rfm,
    x="recency",
    y="frequency",
    hue="segment",
    palette=colors,
    alpha=0.7,
    s=35
)

plt.title("Customer Recency vs Purchase Frequency")
plt.xlabel("Days Since Last Purchase")
plt.ylabel("Number of Orders")

plt.legend(
    bbox_to_anchor=(1.02, 1),
    loc="upper left"
)

save_chart("14_recency_frequency_scatter.png")

# ==========================================================
# 16. Data Validation
# ==========================================================

print("\n========== RFM VALIDATION ==========")

print("Total Customers:", len(rfm))

print(
    "Unique Customer IDs:",
    rfm["customer_id"].nunique()
)

print(
    "Duplicate Customers:",
    rfm["customer_id"].duplicated().sum()
)

print(
    "Missing Customer Segments:",
    rfm["segment"].isna().sum()
)

print(
    "Invalid Recency:",
    (rfm["recency"] <= 0).sum()
)

print(
    "Invalid Frequency:",
    (rfm["frequency"] <= 0).sum()
)

print(
    "Customers With Non-Positive Net Spend:",
    len(excluded)
)

assert len(rfm) == customer_df["customer_id"].nunique()

assert rfm["customer_id"].is_unique

assert rfm["segment"].notna().all()

assert (rfm["recency"] > 0).all()

assert (rfm["frequency"] > 0).all()

# ==========================================================
# 17. Export RFM Datasets
# ==========================================================

rfm.to_csv(
    data_dir / "customer_segments.csv",
    index=False
)

segment_summary.to_csv(
    summary_dir / "rfm_segment_summary.csv",
    index=False
)

print("\nCustomer segmentation dataset exported.")

print("RFM summary report exported.")

print("3 RFM visualization charts generated.")

print("\n========== RFM SEGMENTATION COMPLETED ==========")
