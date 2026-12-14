-- =====================================================================
-- LOADING DATA INTO ORACLE  (pick ONE option)
-- =====================================================================
-- OPTION A (easiest, recommended for beginners) - SQL Developer Import Wizard
--   1. Connections panel -> expand Tables -> right-click the table -> Import Data
--   2. Choose data/clean/<table>.csv ; tick "Header" ; Next -> Next
--   3. For DIM_DATE: set FULL_DATE format to  yyyy-MM-dd
--   4. Finish.  LOAD ORDER:  DIM_DATE, DIM_PRODUCT, DIM_CUSTOMER, then FACT_SALES
--
-- OPTION B - SQL*Loader (command line). Put the .ctl text below into files
--   dim_date.ctl, dim_product.ctl, dim_customer.ctl, fact_sales.ctl then run e.g.:
--   sqlldr userid=USER/PASSWORD@XE control=dim_date.ctl skip=1 log=dim_date.log
--
-- ---- dim_date.ctl ----
-- LOAD DATA INFILE 'dim_date.csv' APPEND INTO TABLE dim_date
-- FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
-- (date_key, full_date DATE "YYYY-MM-DD", day_of_month, month_num, month_name,
--  quarter_num, year_num, day_name, is_weekend)
--
-- ---- dim_product.ctl ----
-- LOAD DATA INFILE 'dim_product.csv' APPEND INTO TABLE dim_product
-- FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
-- (product_id, product_name, category, list_price)
--
-- ---- dim_customer.ctl ----
-- LOAD DATA INFILE 'dim_customer.csv' APPEND INTO TABLE dim_customer
-- FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
-- (customer_id, customer_name, region, state)
--
-- ---- fact_sales.ctl ----
-- LOAD DATA INFILE 'fact_sales.csv' APPEND INTO TABLE fact_sales
-- FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' TRAILING NULLCOLS
-- (order_id, date_key, customer_id, product_id, quantity, unit_price,
--  discount, sales_amount, payment_method)

-- ---------------------------------------------------------------------
-- VERIFY THE LOAD (expected values are in reports/reconciliation_checklist.md)
-- ---------------------------------------------------------------------
SELECT 'DIM_DATE' tbl, COUNT(*) row_count FROM dim_date
UNION ALL SELECT 'DIM_PRODUCT',  COUNT(*) FROM dim_product
UNION ALL SELECT 'DIM_CUSTOMER', COUNT(*) FROM dim_customer
UNION ALL SELECT 'FACT_SALES',   COUNT(*) FROM fact_sales;

SELECT COUNT(*) AS fact_rows, ROUND(SUM(sales_amount),2) AS total_sales FROM fact_sales;
