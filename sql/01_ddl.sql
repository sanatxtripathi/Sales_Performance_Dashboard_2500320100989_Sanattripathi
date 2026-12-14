-- =====================================================================
-- Sales Performance Dashboard - Oracle DDL (star schema)
-- Run as your own schema user in SQL Developer / SQL*Plus
-- =====================================================================
-- To rebuild from scratch, first run (child table first):
-- DROP TABLE fact_sales PURGE;  DROP TABLE dim_date PURGE;
-- DROP TABLE dim_product PURGE; DROP TABLE dim_customer PURGE;

CREATE TABLE dim_date (
  date_key      NUMBER(8)    CONSTRAINT pk_dim_date PRIMARY KEY,
  full_date     DATE         NOT NULL,
  day_of_month  NUMBER(2),
  month_num     NUMBER(2),
  month_name    VARCHAR2(3),
  quarter_num   NUMBER(1),
  year_num      NUMBER(4),
  day_name      VARCHAR2(3),
  is_weekend    CHAR(1)      CHECK (is_weekend IN ('Y','N'))
);

CREATE TABLE dim_product (
  product_id    NUMBER(5)     CONSTRAINT pk_dim_product PRIMARY KEY,
  product_name  VARCHAR2(100) NOT NULL,
  category      VARCHAR2(50)  NOT NULL,
  list_price    NUMBER(10,2)
);

CREATE TABLE dim_customer (
  customer_id   VARCHAR2(10)  CONSTRAINT pk_dim_customer PRIMARY KEY,
  customer_name VARCHAR2(100),
  region        VARCHAR2(20)  NOT NULL,
  state         VARCHAR2(50)
);

CREATE TABLE fact_sales (
  order_id       VARCHAR2(15)  CONSTRAINT pk_fact_sales PRIMARY KEY,
  date_key       NUMBER(8)     NOT NULL CONSTRAINT fk_fs_date     REFERENCES dim_date(date_key),
  customer_id    VARCHAR2(10)  NOT NULL CONSTRAINT fk_fs_customer REFERENCES dim_customer(customer_id),
  product_id     NUMBER(5)     NOT NULL CONSTRAINT fk_fs_product  REFERENCES dim_product(product_id),
  quantity       NUMBER(4)     NOT NULL CHECK (quantity > 0),
  unit_price     NUMBER(10,2)  NOT NULL,
  discount       NUMBER(4,2)   DEFAULT 0,
  sales_amount   NUMBER(12,2)  NOT NULL CHECK (sales_amount >= 0),
  payment_method VARCHAR2(30)
);

CREATE INDEX ix_fs_date     ON fact_sales(date_key);
CREATE INDEX ix_fs_customer ON fact_sales(customer_id);
CREATE INDEX ix_fs_product  ON fact_sales(product_id);
