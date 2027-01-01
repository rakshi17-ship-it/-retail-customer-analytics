
-- =====================================================
-- Project: Retail Analytics & Customer Segmentation
-- File: 01_Data_Validation.sql
-- Database: retail_customer_analytics
-- =====================================================

-- 1. Retail Transactions Table

CREATE TABLE cleaned_retail (
    invoice_no TEXT,
    stock_code TEXT,
    description TEXT,
    quantity INTEGER,
    invoice_date TIMESTAMP,
    unit_price NUMERIC,
    customer_id INTEGER,
    country TEXT,
    is_cancelled BOOLEAN,
    is_return BOOLEAN,
    transaction_type TEXT,
    customer_status TEXT,
    total_amount NUMERIC,
    sales_revenue NUMERIC,
    return_amount NUMERIC,
    year INTEGER,
    month INTEGER,
    month_name TEXT,
    year_month VARCHAR(7),
    quarter INTEGER,
    day INTEGER,
    day_name TEXT,
    hour INTEGER,
    weekend_status TEXT,
    time_of_day TEXT
);

-- 2. Customer Segmentation Table

CREATE TABLE customer_segments (
    customer_id INTEGER PRIMARY KEY,
    last_purchase TIMESTAMP,
    frequency INTEGER,
    gross_monetary NUMERIC,
    recency INTEGER,
    return_amount NUMERIC,
    monetary NUMERIC,
    r_score NUMERIC,
    f_score NUMERIC,
    m_score NUMERIC,
    rfm_score VARCHAR(3),
    rfm_total_score NUMERIC,
    segment TEXT,
    recommendation TEXT
);

-- 3. Cohort Retention Table

CREATE TABLE cohort_retention (
    cohort_month DATE,
    cohort_size INTEGER,
    purchase_month DATE,
    active_customers INTEGER,
    cohort_index INTEGER,
    retention_rate NUMERIC,
    retention_pct NUMERIC,
    is_partial_month BOOLEAN,
    is_partial_cohort BOOLEAN,
    PRIMARY KEY (cohort_month, cohort_index)
);

SELECT current_database();

SELECT 'cleaned_retail' AS table_name,
       COUNT(*) AS total_records
FROM public.cleaned_retail

UNION ALL

SELECT 'customer_segments',
       COUNT(*)
FROM public.customer_segments

UNION ALL

SELECT 'cohort_retention',
       COUNT(*)
FROM public.cohort_retention;





-- ==========================================================
-- Project: Retail Analytics & Customer Segmentation
-- Database: retail_customer_analytics
-- File: 02_Business_Analysis.sql
-- Purpose: Business Analysis
-- ==========================================================


-- ==========================================================
-- SECTION 1: SALES AND REVENUE PERFORMANCE
-- ==========================================================

-- Q1. What are the overall business KPIs?

SELECT
    ROUND(SUM(sales_revenue), 2) AS gross_revenue,
    COUNT(DISTINCT invoice_no)
        FILTER (WHERE transaction_type = 'Sale') AS total_orders,
    COUNT(DISTINCT customer_id)
        FILTER (WHERE transaction_type = 'Sale') AS total_customers,
    COUNT(DISTINCT stock_code)
        FILTER (WHERE transaction_type = 'Sale') AS total_stock_codes,
    SUM(quantity)
        FILTER (WHERE transaction_type = 'Sale') AS total_units_sold,
    COUNT(DISTINCT country)
        FILTER (WHERE transaction_type = 'Sale') AS total_countries,
    ROUND(
        SUM(sales_revenue) /
        NULLIF(
            COUNT(DISTINCT invoice_no)
                FILTER (WHERE transaction_type = 'Sale'), 0
        ), 2
    ) AS average_order_value,
    ROUND(SUM(return_amount), 2) AS total_returns
FROM cleaned_retail;


-- Q2. What is the monthly sales performance?

SELECT
    DATE_TRUNC('month', invoice_date)::DATE AS sales_month,
    ROUND(SUM(sales_revenue), 2) AS revenue,
    COUNT(DISTINCT invoice_no) AS total_orders,
    SUM(quantity) AS units_sold
FROM cleaned_retail
WHERE transaction_type = 'Sale'
GROUP BY 1
ORDER BY 1;


-- Q3. What is the month-over-month revenue growth?

WITH monthly_sales AS (
    SELECT
        DATE_TRUNC('month', invoice_date)::DATE AS sales_month,
        SUM(sales_revenue) AS revenue
    FROM cleaned_retail
    WHERE transaction_type = 'Sale'
    GROUP BY 1
),
previous_month AS (
    SELECT
        sales_month,
        revenue,
        LAG(revenue) OVER (
            ORDER BY sales_month
        ) AS previous_revenue
    FROM monthly_sales
)
SELECT
    sales_month,
    ROUND(revenue, 2) AS revenue,
    ROUND(previous_revenue, 2) AS previous_revenue,
    CASE
        WHEN sales_month = DATE '2011-12-01' THEN NULL
        ELSE ROUND(
            (revenue - previous_revenue) * 100.0 /
            NULLIF(previous_revenue, 0), 2
        )
    END AS revenue_growth_pct
FROM previous_month
ORDER BY sales_month;


-- Q4. What is the cumulative revenue over time?

WITH monthly_sales AS (
    SELECT
        DATE_TRUNC('month', invoice_date)::DATE AS sales_month,
        SUM(sales_revenue) AS monthly_revenue
    FROM cleaned_retail
    WHERE transaction_type = 'Sale'
    GROUP BY 1
)
SELECT
    sales_month,
    ROUND(monthly_revenue, 2) AS monthly_revenue,
    ROUND(
        SUM(monthly_revenue) OVER (
            ORDER BY sales_month
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ), 2
    ) AS cumulative_revenue
FROM monthly_sales
ORDER BY sales_month;


-- ==========================================================
-- SECTION 2: COUNTRY AND PRODUCT PERFORMANCE
-- ==========================================================

-- Q5. Which countries contribute the most revenue?

WITH country_sales AS (
    SELECT
        country,
        SUM(sales_revenue) AS revenue
    FROM cleaned_retail
    WHERE transaction_type = 'Sale'
    GROUP BY country
)
SELECT
    country,
    ROUND(revenue, 2) AS revenue,
    ROUND(
        revenue * 100.0 /
        NULLIF(SUM(revenue) OVER (), 0), 2
    ) AS revenue_share_pct,
    DENSE_RANK() OVER (
        ORDER BY revenue DESC
    ) AS country_rank
FROM country_sales
ORDER BY country_rank
LIMIT 10;


-- Q6. Which countries have the highest average order value?
-- Minimum 30 orders to reduce small-sample effects.

SELECT
    country,
    COUNT(DISTINCT invoice_no) AS total_orders,
    ROUND(SUM(sales_revenue), 2) AS revenue,
    ROUND(
        SUM(sales_revenue) /
        NULLIF(COUNT(DISTINCT invoice_no), 0), 2
    ) AS average_order_value
FROM cleaned_retail
WHERE transaction_type = 'Sale'
GROUP BY country
HAVING COUNT(DISTINCT invoice_no) >= 30
ORDER BY average_order_value DESC
LIMIT 10;


-- Q7. Which are the top 10 likely merchandise
-- stock codes by revenue?
-- The regular expression excludes obvious non-product codes.

SELECT
    stock_code,
    MIN(description) AS product_description,
    ROUND(SUM(sales_revenue), 2) AS revenue,
    SUM(quantity) AS units_sold,
    COUNT(DISTINCT invoice_no) AS total_orders
FROM cleaned_retail
WHERE transaction_type = 'Sale'
AND stock_code ~ '^[0-9]{5}[A-Z]*$'
GROUP BY stock_code
ORDER BY revenue DESC
LIMIT 10;


-- Q8. Which merchandise stock codes have
-- the highest purchasing frequency?

WITH product_orders AS (
    SELECT
        stock_code,
        MIN(description) AS product_description,
        COUNT(DISTINCT invoice_no) AS total_orders,
        SUM(quantity) AS total_units
    FROM cleaned_retail
    WHERE transaction_type = 'Sale'
    AND stock_code ~ '^[0-9]{5}[A-Z]*$'
    GROUP BY stock_code
)
SELECT
    *,
    DENSE_RANK() OVER (
        ORDER BY total_orders DESC
    ) AS product_rank
FROM product_orders
ORDER BY product_rank, stock_code
LIMIT 10;


-- ==========================================================
-- SECTION 3: PURCHASING BEHAVIOUR
-- ==========================================================

-- Q9. Which days of the week generate the most revenue?

SELECT
    day_name,
    ROUND(SUM(sales_revenue), 2) AS revenue,
    COUNT(DISTINCT invoice_no) AS total_orders
FROM cleaned_retail
WHERE transaction_type = 'Sale'
GROUP BY day_name
ORDER BY revenue DESC;


-- Q10. Which hours have the highest purchasing activity?

SELECT
    hour,
    COUNT(DISTINCT invoice_no) AS total_orders,
    ROUND(SUM(sales_revenue), 2) AS revenue
FROM cleaned_retail
WHERE transaction_type = 'Sale'
GROUP BY hour
ORDER BY total_orders DESC;


-- Q11. What is the repeat customer rate?

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT invoice_no) AS total_orders
    FROM cleaned_retail
    WHERE transaction_type = 'Sale'
    AND customer_id IS NOT NULL
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers,
    COUNT(*) FILTER (
        WHERE total_orders > 1
    ) AS repeat_customers,
    COUNT(*) FILTER (
        WHERE total_orders = 1
    ) AS one_time_customers,
    ROUND(
        COUNT(*) FILTER (WHERE total_orders > 1)
        * 100.0 / NULLIF(COUNT(*), 0), 2
    ) AS repeat_customer_rate
FROM customer_orders;


-- ==========================================================
-- SECTION 4: RFM CUSTOMER SEGMENTATION
-- ==========================================================

-- Q12. Who are the top 10 customers
-- based on return-adjusted spending?

SELECT
    customer_id,
    recency,
    frequency,
    gross_monetary,
    return_amount,
    monetary AS adjusted_spending,
    segment
FROM customer_segments
ORDER BY monetary DESC
LIMIT 10;


-- Q13. What is the customer distribution by segment?

WITH segment_counts AS (
    SELECT
        segment,
        COUNT(*) AS customer_count,
        SUM(monetary) AS adjusted_revenue
    FROM customer_segments
    GROUP BY segment
)
SELECT
    segment,
    customer_count,
    ROUND(
        customer_count * 100.0 /
        NULLIF(SUM(customer_count) OVER (), 0), 2
    ) AS customer_share_pct,
    ROUND(adjusted_revenue, 2) AS adjusted_revenue,
    ROUND(
        adjusted_revenue * 100.0 /
        NULLIF(SUM(adjusted_revenue) OVER (), 0), 2
    ) AS revenue_share_pct
FROM segment_counts
ORDER BY customer_count DESC;


-- Q14. Which customer segments require
-- the highest marketing priority?

SELECT
    segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(recency), 2) AS average_recency,
    ROUND(AVG(frequency), 2) AS average_frequency,
    ROUND(AVG(monetary), 2) AS average_spending,
    ROUND(SUM(monetary), 2) AS historical_adjusted_revenue,
    recommendation
FROM customer_segments
WHERE segment IN (
    'Champions',
    'At-Risk Customers',
    'Hibernating Customers'
)
GROUP BY segment, recommendation
ORDER BY historical_adjusted_revenue DESC;


-- Q15. Which countries generate the most gross sales
-- within each customer segment?
-- JOIN between transactions and customer segments.

WITH segment_country_sales AS (
    SELECT
        cs.segment,
        cr.country,
        COUNT(DISTINCT cr.customer_id) AS customer_count,
        SUM(cr.sales_revenue) AS revenue
    FROM cleaned_retail AS cr
    INNER JOIN customer_segments AS cs
        ON cr.customer_id = cs.customer_id
    WHERE cr.transaction_type = 'Sale'
    GROUP BY cs.segment, cr.country
),
ranked_countries AS (
    SELECT
        *,
        DENSE_RANK() OVER (
            PARTITION BY segment
            ORDER BY revenue DESC
        ) AS country_rank
    FROM segment_country_sales
)
SELECT
    segment,
    country,
    customer_count,
    ROUND(revenue, 2) AS gross_revenue,
    country_rank
FROM ranked_countries
WHERE country_rank <= 3
ORDER BY segment, country_rank;


-- ==========================================================
-- SECTION 5: RETURNS AND CANCELLATIONS
-- ==========================================================

-- Q16. What is the value of recorded returns by month?

SELECT
    DATE_TRUNC('month', invoice_date)::DATE AS return_month,
    COUNT(*) AS return_transaction_lines,
    ROUND(SUM(return_amount), 2) AS return_value
FROM cleaned_retail
WHERE is_return = TRUE
OR is_cancelled = TRUE
GROUP BY 1
ORDER BY 1;


-- Q17. Which customers have non-positive
-- return-adjusted spending?

SELECT
    customer_id,
    frequency,
    gross_monetary,
    return_amount,
    monetary AS adjusted_spending,
    segment
FROM customer_segments
WHERE monetary <= 0
ORDER BY monetary;


-- ==========================================================
-- SECTION 6: COHORT AND RETENTION ANALYSIS
-- ==========================================================

-- Q18. How many customers belong to each monthly cohort?

SELECT
    cohort_month,
    cohort_size,
    is_partial_cohort,
    ROUND(retention_pct, 2) AS month_zero_retention
FROM cohort_retention
WHERE cohort_index = 0
ORDER BY cohort_month;


-- Q19. What is the weighted customer
-- retention rate by cohort age?

SELECT
    cohort_index,
    SUM(active_customers) AS active_customers,
    SUM(cohort_size) AS eligible_customers,
    COUNT(DISTINCT cohort_month) AS cohorts_observed,
    ROUND(
        SUM(active_customers) * 100.0 /
        NULLIF(SUM(cohort_size), 0), 2
    ) AS weighted_retention_pct
FROM cohort_retention
WHERE is_partial_month = FALSE
AND is_partial_cohort = FALSE
GROUP BY cohort_index
ORDER BY cohort_index;


-- Q20. How does monthly retention change
-- within each customer cohort?

WITH retention_trend AS (
    SELECT
        cohort_month,
        cohort_index,
        retention_pct,
        LEAD(retention_pct) OVER (
            PARTITION BY cohort_month
            ORDER BY cohort_index
        ) AS next_month_retention
    FROM cohort_retention
    WHERE is_partial_month = FALSE
    AND is_partial_cohort = FALSE
)
SELECT
    cohort_month,
    cohort_index,
    retention_pct,
    next_month_retention,
    ROUND(
        next_month_retention - retention_pct, 2
    ) AS retention_change_percentage_points
FROM retention_trend
ORDER BY cohort_month, cohort_index;


-- ==========================================================
-- END OF BUSINESS ANALYSIS
-- ==========================================================
