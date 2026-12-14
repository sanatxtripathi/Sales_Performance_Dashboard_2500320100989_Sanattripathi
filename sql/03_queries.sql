-- =====================================================================
-- Analytical queries: joins, GROUP BY / HAVING, window functions
-- =====================================================================

-- Q1. Headline KPIs
SELECT COUNT(*)                                   AS total_orders,
       SUM(quantity)                              AS units_sold,
       ROUND(SUM(sales_amount),2)                 AS total_sales,
       ROUND(AVG(sales_amount),2)                 AS avg_order_value,
       COUNT(DISTINCT customer_id)                AS active_customers
FROM   fact_sales;

-- Q2. Monthly sales trend (join + GROUP BY)
SELECT d.year_num, d.month_num, TO_CHAR(d.full_date,'YYYY-MM') AS year_month,
       COUNT(*) AS orders, ROUND(SUM(f.sales_amount),2) AS sales
FROM   fact_sales f JOIN dim_date d ON d.date_key = f.date_key
GROUP  BY d.year_num, d.month_num, TO_CHAR(d.full_date,'YYYY-MM')
ORDER  BY d.year_num, d.month_num;

-- Q3. Regional performance with % share (RATIO_TO_REPORT window function)
SELECT c.region,
       COUNT(*)                                   AS orders,
       ROUND(SUM(f.sales_amount),2)               AS sales,
       ROUND(100*RATIO_TO_REPORT(SUM(f.sales_amount)) OVER (),2) AS pct_of_total
FROM   fact_sales f JOIN dim_customer c ON c.customer_id = f.customer_id
GROUP  BY c.region
ORDER  BY sales DESC;

-- Q4. Category performance
SELECT p.category, SUM(f.quantity) AS units, ROUND(SUM(f.sales_amount),2) AS sales,
       ROUND(100*RATIO_TO_REPORT(SUM(f.sales_amount)) OVER (),2) AS pct_of_total
FROM   fact_sales f JOIN dim_product p ON p.product_id = f.product_id
GROUP  BY p.category
ORDER  BY sales DESC;

-- Q5. TOP 10 products by sales (RANK window function)
SELECT * FROM (
  SELECT p.product_name, p.category,
         ROUND(SUM(f.sales_amount),2) AS sales,
         SUM(f.quantity)              AS units,
         RANK() OVER (ORDER BY SUM(f.sales_amount) DESC) AS sales_rank
  FROM   fact_sales f JOIN dim_product p ON p.product_id = f.product_id
  GROUP  BY p.product_name, p.category
) WHERE sales_rank <= 10
ORDER BY sales_rank;

-- Q6. Month-over-month growth % (LAG)
WITH m AS (
  SELECT TO_CHAR(d.full_date,'YYYY-MM') AS year_month, SUM(f.sales_amount) AS sales
  FROM   fact_sales f JOIN dim_date d ON d.date_key = f.date_key
  GROUP  BY TO_CHAR(d.full_date,'YYYY-MM')
)
SELECT year_month, ROUND(sales,2) AS sales,
       ROUND(LAG(sales) OVER (ORDER BY year_month),2) AS prev_month_sales,
       ROUND(100*(sales - LAG(sales) OVER (ORDER BY year_month))
                 / NULLIF(LAG(sales) OVER (ORDER BY year_month),0),2) AS mom_growth_pct
FROM   m ORDER BY year_month;

-- Q7. Year-to-date running total (SUM OVER PARTITION)
WITH m AS (
  SELECT d.year_num, d.month_num, SUM(f.sales_amount) AS sales
  FROM   fact_sales f JOIN dim_date d ON d.date_key = f.date_key
  GROUP  BY d.year_num, d.month_num
)
SELECT year_num, month_num, ROUND(sales,2) AS sales,
       ROUND(SUM(sales) OVER (PARTITION BY year_num ORDER BY month_num),2) AS ytd_sales
FROM   m ORDER BY year_num, month_num;

-- Q8. Best-selling product in EACH region (ROW_NUMBER + PARTITION BY)
SELECT region, product_name, sales FROM (
  SELECT c.region, p.product_name, ROUND(SUM(f.sales_amount),2) AS sales,
         ROW_NUMBER() OVER (PARTITION BY c.region ORDER BY SUM(f.sales_amount) DESC) AS rn
  FROM   fact_sales f
         JOIN dim_customer c ON c.customer_id = f.customer_id
         JOIN dim_product  p ON p.product_id  = f.product_id
  GROUP  BY c.region, p.product_name
) WHERE rn = 1 ORDER BY region;

-- Q9. 3-month moving average (window frame)
WITH m AS (
  SELECT TO_CHAR(d.full_date,'YYYY-MM') AS year_month, SUM(f.sales_amount) AS sales
  FROM   fact_sales f JOIN dim_date d ON d.date_key = f.date_key
  GROUP  BY TO_CHAR(d.full_date,'YYYY-MM')
)
SELECT year_month, ROUND(sales,2) AS sales,
       ROUND(AVG(sales) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),2) AS moving_avg_3m
FROM   m ORDER BY year_month;

-- Q10. High-value customers (GROUP BY ... HAVING + DENSE_RANK)
SELECT * FROM (
  SELECT c.customer_id, c.customer_name, c.region,
         COUNT(*) AS orders, ROUND(SUM(f.sales_amount),2) AS lifetime_value,
         DENSE_RANK() OVER (ORDER BY SUM(f.sales_amount) DESC) AS value_rank
  FROM   fact_sales f JOIN dim_customer c ON c.customer_id = f.customer_id
  GROUP  BY c.customer_id, c.customer_name, c.region
  HAVING SUM(f.sales_amount) > 50000
) WHERE value_rank <= 20 ORDER BY value_rank;

-- Q11. Payment-method mix
SELECT payment_method, COUNT(*) AS orders, ROUND(SUM(sales_amount),2) AS sales,
       ROUND(100*RATIO_TO_REPORT(SUM(sales_amount)) OVER (),2) AS pct_of_sales
FROM   fact_sales GROUP BY payment_method ORDER BY sales DESC;

-- Q12. Data-integrity check: orphan rows (should return 0)
SELECT COUNT(*) AS orphan_rows
FROM   fact_sales f
WHERE  NOT EXISTS (SELECT 1 FROM dim_date d     WHERE d.date_key = f.date_key)
   OR  NOT EXISTS (SELECT 1 FROM dim_product p  WHERE p.product_id = f.product_id)
   OR  NOT EXISTS (SELECT 1 FROM dim_customer c WHERE c.customer_id = f.customer_id);
