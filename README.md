# -retail-customer-analytics
End-to-end retail analytics project using Python, SQLite and Power BI to analyse sales performance, RFM customer segmentation, purchasing behaviour and cohort retention.


# 🛒 Retail Customer Analytics

### End-to-End Data Analytics Project | Python • SQL • Power BI

## 📌 Project Overview

This project analyses retail transaction data to understand sales performance, customer purchasing behaviour, customer segmentation and retention patterns.

The analysis combines Python, SQL and Power BI to transform raw transactional data into actionable business insights. It incorporates RFM (Recency, Frequency, Monetary) segmentation and cohort analysis to identify valuable customers, understand purchasing behaviour and support data-driven business decisions.

---

## 🎯 Business Objectives

- Analyse overall sales performance and revenue trends.
- Identify top-performing products and geographical markets.
- Understand customer purchasing behaviour.
- Segment customers based on RFM analysis.
- Identify high-value and at-risk customers.
- Evaluate customer retention and repeat purchasing patterns.
- Provide actionable business recommendations.

---

![Sales Overview Dashboard](dashboard/1-Sales%20overview.webp)
## 🛠️ Tools and Technologies

| Tool | Purpose |
|------|---------|
| Python | Data cleaning, transformation and analysis |
| Pandas | Data manipulation and aggregation |
| NumPy | Numerical computations |
| Matplotlib & Seaborn | Exploratory data visualisation |
| SQLite | Database management |
| SQL | Data validation and business analysis |
| Power BI | Interactive dashboard development |
| DAX | KPI calculations and analytical measures |
| VS Code | Development environment |
| GitHub | Version control and project documentation |

---

## 📂 Dataset Information

**Dataset:** Online Retail Dataset

**Source:** [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail)

**Analysis Period:** December 2010 – December 2011

The dataset contains transactional records from a UK-based online retailer selling products to customers across multiple countries.

| Dataset Information | Details |
|--------------------|---------|
| Original Records | 541,909 |
| Cleaned Records | 536,639 |
| Original Columns | 8 |
| Identified Customers | 4,338 |
| Sales Orders | 19,960 |
| Countries | 38 |
| Unique Stock Codes | 3,812 |
| Currency | GBP (£) |

### Original Dataset Columns

| Column | Description |
|--------|-------------|
| InvoiceNo | Unique transaction identifier |
| StockCode | Product identification code |
| Description | Product description |
| Quantity | Number of units |
| InvoiceDate | Transaction date and time |
| UnitPrice | Price per unit |
| CustomerID | Unique customer identifier |
| Country | Customer country |

---

## 🔄 Project Workflow

### 1. Data Cleaning and Preparation

- Standardised column names.
- Identified and handled duplicate records.
- Analysed missing values.
- Converted columns into appropriate data types.
- Identified cancelled transactions and product returns.
- Classified transaction types.
- Handled unidentified customers appropriately.
- Created additional analytical features.
- Calculated sales revenue and return amounts.
- Extracted date and time components.

### 2. Exploratory Data Analysis (EDA)

- Monthly sales trend analysis.
- Product performance analysis.
- Country-wise revenue analysis.
- Customer purchasing patterns.
- Order frequency analysis.
- Hourly and weekday sales analysis.
- Return and cancellation analysis.

### 3. RFM Customer Segmentation

- Calculated customer recency, frequency and monetary value.
- Assigned RFM scores.
- Classified customers into eight behavioural segments.
- Analysed customer distribution and spending contribution.
- Developed segment-specific business recommendations.

### 4. Cohort Retention Analysis

- Identified each customer's first observed purchase month.
- Created monthly customer cohorts.
- Calculated cohort size and active customers.
- Calculated monthly retention rates.
- Identified incomplete observation periods.
- Performed weighted retention analysis.

### 5. SQL Analysis

- Created and managed a SQLite database.
- Validated cleaned datasets.
- Performed business analysis using SQL.
- Analysed customer segments and purchasing behaviour.
- Cross-checked analytical results.

### 6. Power BI Dashboard Development

- Developed a three-page interactive dashboard.
- Created DAX measures and calculated columns.
- Implemented KPI cards and dynamic slicers.
- Configured visual interactions.
- Applied conditional formatting.
- Designed interactive page navigation.

---

## 📊 Key Performance Indicators

| KPI | Result |
|-----|-------:|
| Total Sales Revenue | £10,642,110.80 |
| Total Sales Orders | 19,960 |
| Total Identified Customers | 4,338 |
| Total Units Sold | 5,572,420 |
| Average Order Value | £533.17 |
| Average Units per Order | 279.18 |
| Total Net Customer Spending | £8,288,930.66 |
| Average Net Spend per Customer | £1,910.77 |
| Repeat Customers | 2,845 |
| One-Time Customers | 1,493 |
| Repeat Purchase Rate | 65.58% |
| First-Month Retention Rate | 23.65% |
| Average Days Between Purchases | 72.65 Days |

> Total sales include valid transactions from unidentified customers. Customer-level spending analysis includes identified customers and accounts for returns.

---

# 📈 Power BI Dashboard

The dashboard consists of three interactive pages, each designed to answer specific business questions.

## Page 1 — Sales Overview

This page provides an overview of business performance and helps identify major revenue drivers.

### Key Metrics

- Total Sales
- Identified Customers
- Sales Orders
- Average Order Value

### Visualisations

- Monthly Sales Trend
- Top 10 Products by Sales
- Orders by Weekday
- Sales by Country

### Interactive Filters

- Year & Month
- Country

### Key Insights

- Total sales revenue reached approximately £10.64 million.
- November 2011 recorded the highest complete-month sales revenue.
- Sales increased by 30.63% in November compared with October 2011.
- The United Kingdom contributed 84.59% of total sales revenue.
- Thursday recorded the highest order volume with 4,246 orders.
- Regency Cakestand 3 Tier was the highest-revenue merchandise product.

---

## Page 2 — Customer Segmentation

![Customer Segmentation Dashboard](dashboard/2-Customer%20segmentation.webp)

This page focuses on customer value, purchasing behaviour and RFM-based customer segmentation.

### Key Metrics

- Average Net Spend
- Champions
- At-Risk Customers
- Total Net Spending

### Visualisations

- Customer Mix — Donut Chart
- Customer Share vs Spending Share — Dumbbell Chart
- Purchase Frequency vs Net Spending — Scatter Chart
- Customer Inactivity — Column Chart

### Interactive Filters

- Customer Segment
- Customer Type

### Key Insights

- Champions represent 20.61% of customers but contribute 65.90% of total net customer spending.
- Needs Attention is the largest customer segment by customer count.
- At-Risk customers represent 18.76% of identified customers.
- 861 customers have been inactive for more than 180 days.
- Higher purchase frequency does not always correspond to higher customer spending.

---

## Page 3 — Customer Behaviour & Retention

This page examines customer loyalty, retention and purchasing patterns over time.

### Key Metrics

- Repeat Customers
- One-Time Customers
- First-Month Retention
- Average Days Between Purchases

### Visualisations

- Customer Retention by Cohort — Matrix Heatmap
- Monthly Customer Retention — Line Chart
- Peak Shopping Hours — Area Chart
- Weekday vs Weekend Spending — Column Chart

### Interactive Filters

- Cohort Month
- Country

### Key Insights

- 65.58% of identified customers made multiple purchases.
- 34.42% of customers purchased only once.
- First-month customer retention was 23.65%.
- Customers averaged 72.65 days between purchases.
- The median customer purchase interval was 53.5 days.
- Shopping activity peaked around 12 PM.
- Average weekday order value exceeded Sunday order value.

---

# 👥 RFM Customer Segmentation

RFM analysis is a customer segmentation technique that evaluates purchasing behaviour using three dimensions.

| Metric | Meaning |
|--------|---------|
| Recency (R) | How recently a customer purchased |
| Frequency (F) | How frequently a customer purchased |
| Monetary (M) | How much a customer spent after returns |

### Customer Segment Distribution

| Customer Segment | Customers | Customer Share | Net Spending Share |
|------------------|----------:|---------------:|-------------------:|
| Champions | 894 | 20.61% | 65.90% |
| Loyal Customers | 398 | 9.17% | 9.76% |
| Potential Loyalists | 474 | 10.93% | 4.79% |
| New Customers | 228 | 5.26% | 0.89% |
| Needs Attention | 915 | 21.09% | 5.75% |
| At-Risk Customers | 814 | 18.76% | 11.10% |
| Hibernating Customers | 594 | 13.69% | 1.85% |
| Non-Positive Net Spend | 21 | 0.48% | -0.03% |
| **Total** | **4,338** | **100%** | **100%** |

### Business Recommendations by Segment

| Customer Segment | Recommended Strategy |
|------------------|----------------------|
| Champions | VIP rewards and exclusive offers |
| Loyal Customers | Loyalty and referral programmes |
| Potential Loyalists | Encourage repeat purchases |
| New Customers | Welcome and second-purchase offers |
| Needs Attention | Personalised product recommendations |
| At-Risk Customers | Targeted re-engagement campaigns |
| Hibernating Customers | Win-back promotions |
| Non-Positive Net Spend | Review returns and transaction adjustments |

---

# 🔁 Cohort Retention Analysis
![Customer Behaviour and Retention Dashboard](dashboard/3-Cohort%20rentention.webp)

Cohort analysis groups customers according to their first observed purchase month and tracks how many return in subsequent months.

### Retention Rate Formula

```text
Retention Rate = (Active Customers / Original Cohort Size) × 100
```

### Weighted Customer Retention

| Month Index | Active Customers | Eligible Customers | Retention Rate |
|------------|-----------------:|-------------------:|---------------:|
| Month 0 | 4,297 | 4,297 | 100.00% |
| Month 1 | 940 | 3,974 | 23.65% |
| Month 2 | 901 | 3,616 | 24.92% |
| Month 3 | 893 | 3,317 | 26.92% |
| Month 4 | 884 | 3,148 | 28.08% |
| Month 5 | 857 | 2,960 | 28.95% |
| Month 6 | 781 | 2,718 | 28.73% |
| Month 7 | 698 | 2,434 | 28.68% |
| Month 8 | 658 | 2,134 | 30.83% |
| Month 9 | 602 | 1,682 | 35.79% |
| Month 10 | 483 | 1,302 | 37.10% |
| Month 11 | 445 | 885 | 50.28% |

### Important Observations

- Month 0 represents the initial purchase month.
- First-month retention indicates an opportunity to improve early customer engagement.
- Later retention periods contain fewer eligible cohorts.
- Month 11 represents only the December 2010 cohort.
- Incomplete observation periods were excluded from retention calculations.

---

# 💡 Business Recommendations

### 1. Strengthen Customer Loyalty

Introduce exclusive benefits and personalised rewards for Champions and Loyal Customers to protect high-value customer relationships.

### 2. Reduce Customer Inactivity

Develop targeted re-engagement campaigns for At-Risk and Hibernating customers. Measure campaign effectiveness using repeat purchases and incremental net spending.

### 3. Improve First-Month Retention

Introduce post-purchase communication, personalised recommendations and second-purchase incentives.

### 4. Optimise Marketing Campaigns

Test promotional campaigns around peak shopping hours and high-order-volume weekdays.

### 5. Increase Average Order Value

Evaluate product bundling, cross-selling and relevant product recommendations to encourage larger purchases.

### 6. Reduce Market Concentration

Explore opportunities in international markets while evaluating customer demand, delivery costs and profitability.

---

## 🗄️ Database Structure

The analysis uses three primary tables.

| Table | Description |
|-------|-------------|
| cleaned_retail | Cleaned transactional records |
| customer_segments | Customer-level RFM metrics and segmentation |
| cohort_retention | Monthly cohort and retention metrics |

---

## 🧮 Key DAX Concepts Used

- CALCULATE
- FILTER
- DISTINCTCOUNT
- COUNTROWS
- DIVIDE
- AVERAGE
- AVERAGEX
- MEDIANX
- ALLSELECTED
- KEEPFILTERS
- SWITCH
- DATEDIFF
- SELECTEDVALUE
- FORMAT
- Variables and conditional logic

---

## 📁 Project Structure

| Folder | Description |
|--------|-------------|
| [dashboard](dashboard/) | Power BI dashboard |
| [data](data/) | Project datasets |
| [python](python/) | Python scripts for cleaning and analysis |
| [reports](reports/) | Analytical reports and documentation |
| [sql](sql/) | SQL queries and data validation |
| [visualizations](visualizations/) | Data visualisations and charts |
| README.md | Project documentation |

---

## ⚠️ Analysis Limitations

- December 2011 contains only nine days of transaction data and is excluded from complete-month trend comparisons.
- Transactions without customer identifiers are excluded from customer-level segmentation and retention analysis.
- The dataset contains no recorded Saturday sales, so weekend analysis represents Sunday transactions only.
- Later cohort periods contain fewer eligible customer groups.
- Revenue and spending analysis cannot establish profitability without product cost information.

---

## 🎯 Skills Demonstrated

- Data Cleaning and Preprocessing
- Exploratory Data Analysis
- SQL Querying and Database Management
- Customer Segmentation
- RFM Analysis
- Cohort Retention Analysis
- Customer Behaviour Analysis
- Data Modelling
- DAX Calculations
- Interactive Dashboard Development
- Business Intelligence
- Data Storytelling
- Business Recommendations

---

## 📝 Conclusion

This project demonstrates an end-to-end retail analytics workflow using Python, SQL and Power BI.

The analysis identified significant spending concentration among high-value customers, opportunities to improve early customer retention and meaningful differences in purchasing behaviour.

The findings provide a foundation for developing targeted marketing strategies, improving customer engagement and supporting data-driven business decisions.

---

## 📚 Data Source and Acknowledgement

Daqing Chen (2015). Online Retail Dataset. UCI Machine Learning Repository.

- [Original Dataset](https://doi.org/10.24432/C5BW33)
- [Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/)

The original dataset was cleaned, transformed and aggregated for this analysis.

---

## 👩‍💻 Author

**Rakshitha**

Data Analyst | Python | SQL | Power BI | Excel

[GitHub Profile](https://github.com/rakshi17-ship-it)
