
# ==========================================================
# Project: Retail Analytics & Customer Segmentation
# File: 02_exploratory_analysis.py
# Purpose: Exploratory Data Analysis and Visualization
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
# 2. Load Cleaned Datasets
# ==========================================================

df = pd.read_csv(
    data_dir / "cleaned_retail.csv",
    parse_dates=["invoice_date"],
    dtype={"invoice_no": str, "stock_code": str}
)

sales_df = pd.read_csv(
    data_dir / "retail_sales.csv",
    parse_dates=["invoice_date"],
    dtype={"invoice_no": str, "stock_code": str}
)

customer_df = pd.read_csv(
    data_dir / "customer_transactions.csv",
    parse_dates=["invoice_date"],
    dtype={"invoice_no": str, "stock_code": str}
)

print("All datasets loaded successfully!")

# ==========================================================
# 3. Visualization Settings
# ==========================================================

sns.set_theme(style="whitegrid")

primary_color = "#169A80"
secondary_color = "#284B63"
accent_color = "#E8B65B"

plt.rcParams["figure.dpi"] = 120

# Function to save charts automatically

def save_chart(filename):
    plt.tight_layout()
    plt.savefig(
        vis_dir / filename,
        dpi=300,
        bbox_inches="tight"
    )
    plt.close()

# ==========================================================
# 4. Key Performance Indicators
# ==========================================================

total_revenue = sales_df["sales_revenue"].sum()

total_orders = sales_df["invoice_no"].nunique()

total_customers = customer_df["customer_id"].nunique()

total_products = sales_df["stock_code"].nunique()

total_units = sales_df["quantity"].sum()

total_countries = sales_df["country"].nunique()

average_order_value = total_revenue / total_orders

total_returns = df["return_amount"].sum()

print("\n========== BUSINESS KPIs ==========")

print(f"Gross Sales Revenue: £{total_revenue:,.2f}")
print(f"Total Sales Orders: {total_orders:,}")
print(f"Identified Customers: {total_customers:,}")
print(f"Unique Stock Codes: {total_products:,}")
print(f"Total Units Sold: {total_units:,}")
print(f"Total Countries: {total_countries}")
print(f"Average Order Value: £{average_order_value:,.2f}")
print(f"Return Amount: £{total_returns:,.2f}")

# ==========================================================
# 5. Monthly Sales Analysis
# ==========================================================

monthly_sales = (
    sales_df.groupby("year_month")
    .agg(
        revenue=("sales_revenue", "sum"),
        orders=("invoice_no", "nunique"),
        units_sold=("quantity", "sum")
    )
    .reset_index()
    .sort_values("year_month")
)

monthly_sales["revenue_growth_pct"] = (
    monthly_sales["revenue"].pct_change() * 100
).round(2)

print("\n========== MONTHLY SALES ==========")
print(monthly_sales.to_string(index=False))

monthly_sales.to_csv(
    summary_dir / "monthly_sales.csv",
    index=False
)

plt.figure(figsize=(13, 6))

sns.lineplot(
    data=monthly_sales,
    x="year_month",
    y="revenue",
    marker="o",
    color=primary_color,
    linewidth=3
)

plt.title("Monthly Retail Sales Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue (£)")
plt.ticklabel_format(style="plain", axis="y")
plt.xticks(rotation=45)

save_chart("01_monthly_revenue_trend.png")

# ==========================================================
# 6. Monthly Order Volume
# ==========================================================

plt.figure(figsize=(13, 6))

sns.barplot(
    data=monthly_sales,
    x="year_month",
    y="orders",
    color=secondary_color
)

plt.title("Monthly Order Volume")
plt.xlabel("Month")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)

save_chart("02_monthly_order_volume.png")

# ==========================================================
# 7. Country-Wise Performance
# ==========================================================

country_sales = (
    sales_df.groupby("country")
    .agg(
        revenue=("sales_revenue", "sum"),
        orders=("invoice_no", "nunique"),
        units_sold=("quantity", "sum")
    )
    .reset_index()
    .sort_values("revenue", ascending=False)
)

country_sales["revenue_share_pct"] = (
    country_sales["revenue"] / total_revenue * 100
).round(2)

print("\n========== TOP 10 COUNTRIES ==========")
print(country_sales.head(10).to_string(index=False))

country_sales.to_csv(
    summary_dir / "country_performance.csv",
    index=False
)

plt.figure(figsize=(11, 6))

sns.barplot(
    data=country_sales.head(10),
    x="revenue",
    y="country",
    color=primary_color
)

plt.title("Top 10 Countries by Revenue")
plt.xlabel("Revenue (£)")
plt.ylabel("Country")
plt.ticklabel_format(style="plain", axis="x")

save_chart("03_country_revenue.png")

# ==========================================================
# 8. Product Performance Analysis
# ==========================================================

product_sales = (
    sales_df.groupby("stock_code")
    .agg(
        description=("description", "first"),
        revenue=("sales_revenue", "sum"),
        units_sold=("quantity", "sum"),
        orders=("invoice_no", "nunique")
    )
    .reset_index()
    .sort_values("revenue", ascending=False)
)

product_sales["product_label"] = (
    product_sales["stock_code"]
    + " - "
    + product_sales["description"].str.slice(0, 32)
)

print("\n========== TOP 10 STOCK CODES BY REVENUE ==========")
print(product_sales.head(10).to_string(index=False))

product_sales.to_csv(
    summary_dir / "product_performance.csv",
    index=False
)

plt.figure(figsize=(13, 7))

sns.barplot(
    data=product_sales.head(10),
    x="revenue",
    y="product_label",
    color=primary_color
)

plt.title("Top 10 Stock Codes by Revenue")
plt.xlabel("Revenue (£)")
plt.ylabel("Stock Code")

save_chart("04_top_products_revenue.png")

# ==========================================================
# 9. Top Products by Quantity
# ==========================================================

top_quantity = product_sales.nlargest(
    10, "units_sold"
)

print("\n========== TOP STOCK CODES BY QUANTITY ==========")
print(top_quantity.to_string(index=False))

plt.figure(figsize=(13, 7))

sns.barplot(
    data=top_quantity,
    x="units_sold",
    y="product_label",
    color=secondary_color
)

plt.title("Top 10 Stock Codes by Units Sold")
plt.xlabel("Units Sold")
plt.ylabel("Stock Code")

save_chart("05_top_products_quantity.png")

# ==========================================================
# 10. Weekly Sales Performance
# ==========================================================

day_order = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

weekday_sales = (
    sales_df.groupby("day_name")
    ["sales_revenue"]
    .sum()
    .reindex(day_order, fill_value=0)
    .reset_index(name="revenue")
)

print("\n========== WEEKDAY SALES ==========")
print(weekday_sales.to_string(index=False))

weekday_sales.to_csv(
    summary_dir / "weekday_sales.csv",
    index=False
)

plt.figure(figsize=(11, 6))

sns.barplot(
    data=weekday_sales,
    x="day_name",
    y="revenue",
    color=primary_color
)

plt.title("Revenue by Day of the Week")
plt.xlabel("Day")
plt.ylabel("Revenue (£)")
plt.ticklabel_format(style="plain", axis="y")
plt.xticks(rotation=30)

save_chart("06_weekday_sales.png")

# ==========================================================
# 11. Hourly Purchasing Patterns
# ==========================================================

hourly_sales = (
    sales_df.groupby("hour")
    .agg(
        revenue=("sales_revenue", "sum"),
        orders=("invoice_no", "nunique")
    )
    .reindex(range(24), fill_value=0)
    .reset_index()
)

hourly_sales.to_csv(
    summary_dir / "hourly_sales.csv",
    index=False
)

plt.figure(figsize=(12, 6))

sns.barplot(
    data=hourly_sales,
    x="hour",
    y="orders",
    color=secondary_color
)

plt.title("Order Activity by Hour")
plt.xlabel("Hour of the Day")
plt.ylabel("Number of Orders")

save_chart("07_hourly_order_activity.png")

# ==========================================================
# 12. Purchasing Pattern Heatmap
# ==========================================================

sales_heatmap = pd.pivot_table(
    sales_df,
    values="sales_revenue",
    index="day_name",
    columns="hour",
    aggfunc="sum",
    fill_value=0
)

sales_heatmap = sales_heatmap.reindex(
    index=day_order,
    columns=range(24),
    fill_value=0
)

plt.figure(figsize=(15, 6))

sns.heatmap(
    sales_heatmap,
    cmap="YlGnBu",
    linewidths=0.4,
    cbar_kws={"label": "Revenue (£)"}
)

plt.title("Retail Sales Heatmap: Day and Hour")
plt.xlabel("Hour of the Day")
plt.ylabel("Day of the Week")

save_chart("08_purchasing_pattern_heatmap.png")

sales_heatmap.to_csv(
    summary_dir / "sales_heatmap.csv"
)

# ==========================================================
# 13. Customer Purchase Behaviour
# ==========================================================

customer_summary = (
    customer_df.groupby("customer_id")
    .agg(
        total_orders=("invoice_no", "nunique"),
        total_spent=("sales_revenue", "sum"),
        total_units=("quantity", "sum")
    )
    .reset_index()
)

customer_summary["customer_type"] = np.where(
    customer_summary["total_orders"] > 1,
    "Repeat Customer",
    "One-Time Customer"
)

repeat_customers = (
    customer_summary["total_orders"] > 1
).sum()

one_time_customers = (
    customer_summary["total_orders"] == 1
).sum()

repeat_rate = (
    repeat_customers / total_customers * 100
)

print("\n========== CUSTOMER BEHAVIOUR ==========")

print(f"Identified Customers: {total_customers:,}")
print(f"Repeat Customers: {repeat_customers:,}")
print(f"One-Time Customers: {one_time_customers:,}")
print(f"Repeat Customer Rate: {repeat_rate:.2f}%")

customer_summary.to_csv(
    summary_dir / "customer_purchase_summary.csv",
    index=False
)

plt.figure(figsize=(8, 7))

plt.pie(
    [repeat_customers, one_time_customers],
    labels=["Repeat Customers", "One-Time Customers"],
    colors=[primary_color, accent_color],
    autopct="%1.1f%%",
    startangle=90,
    wedgeprops={"width": 0.4, "edgecolor": "white"}
)

plt.title("Customer Purchase Behaviour")

save_chart("09_customer_purchase_behaviour.png")

# ==========================================================
# 14. Top 10 Customers by Spending
# ==========================================================

top_customers = customer_summary.nlargest(
    10, "total_spent"
).copy()

print("\n========== TOP 10 CUSTOMERS ==========")
print(top_customers.to_string(index=False))

top_customers["customer_id"] = (
    top_customers["customer_id"]
    .astype("Int64")
    .astype(str)
)

plt.figure(figsize=(11, 6))

sns.barplot(
    data=top_customers,
    x="total_spent",
    y="customer_id",
    color=primary_color
)

plt.title("Top 10 Customers by Spending")
plt.xlabel("Total Spending (£)")
plt.ylabel("Customer ID")

save_chart("10_top_customers.png")

# ==========================================================
# 15. Returns and Cancellations Analysis
# ==========================================================

returns_df = df[
    df["is_cancelled"] | df["is_return"]
].copy()

monthly_returns = (
    returns_df.groupby("year_month")
    .agg(
        return_amount=("return_amount", "sum"),
        transaction_lines=("invoice_no", "size")
    )
    .reset_index()
    .sort_values("year_month")
)

print("\n========== RETURNS ANALYSIS ==========")
print(monthly_returns.to_string(index=False))

monthly_returns.to_csv(
    summary_dir / "monthly_returns.csv",
    index=False
)

plt.figure(figsize=(13, 6))

sns.barplot(
    data=monthly_returns,
    x="year_month",
    y="return_amount",
    color="#D96570"
)

plt.title("Monthly Return Amount")
plt.xlabel("Month")
plt.ylabel("Return Amount (£)")
plt.xticks(rotation=45)

save_chart("11_monthly_return_amount.png")

# ==========================================================
# 16. Export KPI Summary
# ==========================================================

kpi_summary = pd.DataFrame({
    "metric": [
        "Gross Sales Revenue",
        "Total Sales Orders",
        "Identified Customers",
        "Unique Stock Codes",
        "Total Units Sold",
        "Total Countries",
        "Average Order Value",
        "Return Amount",
        "Repeat Customers",
        "One-Time Customers",
        "Repeat Customer Rate (%)"
    ],
    "value": [
        round(total_revenue, 2),
        total_orders,
        total_customers,
        total_products,
        total_units,
        total_countries,
        round(average_order_value, 2),
        round(total_returns, 2),
        repeat_customers,
        one_time_customers,
        round(repeat_rate, 2)
    ]
})

kpi_summary.to_csv(
    summary_dir / "kpi_summary.csv",
    index=False
)

# ==========================================================
# 17. Analysis Completion
# ==========================================================

print("\n========== EDA SUMMARY ==========")

print("Business KPI summary exported.")
print("Business analysis reports exported.")
print("11 visualization charts generated.")

print("\nReports saved in:")
print(summary_dir)

print("\nCharts saved in:")
print(vis_dir)

print("\n========== EXPLORATORY DATA ANALYSIS COMPLETED ==========")
