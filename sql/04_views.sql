-- =====================================================================
-- Reporting views (Power BI can connect to these directly)
-- =====================================================================
CREATE OR REPLACE VIEW vw_sales_detail AS
SELECT f.order_id, d.full_date AS order_date, d.year_num, d.quarter_num, d.month_num, d.month_name,
       c.customer_id, c.customer_name, c.region, c.state,
       p.product_name, p.category,
       f.quantity, f.unit_price, f.discount, f.sales_amount, f.payment_method
FROM   fact_sales f
       JOIN dim_date     d ON d.date_key    = f.date_key
       JOIN dim_customer c ON c.customer_id = f.customer_id
       JOIN dim_product  p ON p.product_id  = f.product_id;

CREATE OR REPLACE VIEW vw_monthly_sales AS
WITH m AS (
  SELECT year_num, month_num, TO_CHAR(order_date,'YYYY-MM') AS year_month,
         COUNT(*) AS orders, SUM(sales_amount) AS sales
  FROM   vw_sales_detail GROUP BY year_num, month_num, TO_CHAR(order_date,'YYYY-MM')
)
SELECT year_month, year_num, month_num, orders, ROUND(sales,2) AS sales,
       ROUND(100*(sales - LAG(sales) OVER (ORDER BY year_month))
                 / NULLIF(LAG(sales) OVER (ORDER BY year_month),0),2) AS mom_growth_pct
FROM   m;

CREATE OR REPLACE VIEW vw_top_products AS
SELECT * FROM (
  SELECT product_name, category, SUM(quantity) AS units, ROUND(SUM(sales_amount),2) AS sales,
         RANK() OVER (ORDER BY SUM(sales_amount) DESC) AS sales_rank
  FROM   vw_sales_detail GROUP BY product_name, category
) WHERE sales_rank <= 10;

CREATE OR REPLACE VIEW vw_region_summary AS
SELECT region, COUNT(*) AS orders, ROUND(SUM(sales_amount),2) AS sales,
       ROUND(AVG(sales_amount),2) AS avg_order_value,
       ROUND(100*RATIO_TO_REPORT(SUM(sales_amount)) OVER (),2) AS pct_of_total
FROM   vw_sales_detail GROUP BY region;

-- Test the views
SELECT * FROM vw_top_products ORDER BY sales_rank;
SELECT * FROM vw_region_summary ORDER BY sales DESC;
SELECT * FROM vw_monthly_sales ORDER BY year_month;
