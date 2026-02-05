-- E-commerce ETL Pipeline - Table Creation
-- Creates staging and data warehouse schemas and tables

-- Create schemas
CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA IF NOT EXISTS dw;

-- ============================
-- STAGING TABLES
-- ============================

-- Staging: Customers
CREATE TABLE IF NOT EXISTS stg.customers (
    customer_id TEXT PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    city TEXT,
    state TEXT,
    created_at TIMESTAMP
);

-- Staging: Products
CREATE TABLE IF NOT EXISTS stg.products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    price NUMERIC(10, 2)
);

-- Staging: Orders
CREATE TABLE IF NOT EXISTS stg.orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT,
    order_date TIMESTAMP,
    status TEXT
);

-- Staging: Order Items
CREATE TABLE IF NOT EXISTS stg.order_items (
    order_item_id TEXT PRIMARY KEY,
    order_id TEXT,
    product_id TEXT,
    quantity INTEGER,
    unit_price NUMERIC(10, 2)
);

-- Staging: Payments
CREATE TABLE IF NOT EXISTS stg.payments (
    payment_id TEXT PRIMARY KEY,
    order_id TEXT,
    payment_date TIMESTAMP,
    amount NUMERIC(10, 2),
    payment_method TEXT,
    payment_status TEXT
);

-- ============================
-- DATA WAREHOUSE TABLES
-- ============================

-- Dimension: Customer
CREATE TABLE IF NOT EXISTS dw.dim_customer (
    customer_key SERIAL PRIMARY KEY,
    customer_id TEXT UNIQUE NOT NULL,
    full_name TEXT,
    email TEXT,
    city TEXT,
    state TEXT,
    created_at TIMESTAMP
);

-- Index for faster lookups
CREATE INDEX IF NOT EXISTS idx_dim_customer_id ON dw.dim_customer(customer_id);

-- Dimension: Product
CREATE TABLE IF NOT EXISTS dw.dim_product (
    product_key SERIAL PRIMARY KEY,
    product_id TEXT UNIQUE NOT NULL,
    product_name TEXT,
    category TEXT,
    price NUMERIC(10, 2)
);

-- Index for faster lookups
CREATE INDEX IF NOT EXISTS idx_dim_product_id ON dw.dim_product(product_id);

-- Dimension: Date
CREATE TABLE IF NOT EXISTS dw.dim_date (
    date_key INTEGER PRIMARY KEY,  -- Format: YYYYMMDD
    date DATE NOT NULL,
    year INTEGER,
    month INTEGER,
    day INTEGER,
    day_of_week INTEGER
);

-- Index for faster date lookups
CREATE INDEX IF NOT EXISTS idx_dim_date_date ON dw.dim_date(date);

-- Fact: Orders
CREATE TABLE IF NOT EXISTS dw.fact_orders (
    order_id TEXT PRIMARY KEY,
    customer_key INTEGER REFERENCES dw.dim_customer(customer_key),
    order_date_key INTEGER REFERENCES dw.dim_date(date_key),
    status TEXT,
    gross_revenue NUMERIC(12, 2),
    total_items INTEGER,
    payment_status TEXT,
    payment_method TEXT
);

-- Indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_fact_orders_customer ON dw.fact_orders(customer_key);
CREATE INDEX IF NOT EXISTS idx_fact_orders_date ON dw.fact_orders(order_date_key);
CREATE INDEX IF NOT EXISTS idx_fact_orders_status ON dw.fact_orders(payment_status);
