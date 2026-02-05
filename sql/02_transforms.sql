-- E-commerce ETL Pipeline - Transformations
-- Transforms staging data into star-schema data warehouse

-- ============================
-- DIMENSION: CUSTOMER
-- ============================

INSERT INTO dw.dim_customer (customer_id, full_name, email, city, state, created_at)
SELECT 
    customer_id,
    TRIM(first_name || ' ' || last_name) AS full_name,
    email,
    city,
    state,
    created_at
FROM stg.customers
ON CONFLICT (customer_id) 
DO UPDATE SET
    full_name = EXCLUDED.full_name,
    email = EXCLUDED.email,
    city = EXCLUDED.city,
    state = EXCLUDED.state,
    created_at = EXCLUDED.created_at;

-- ============================
-- DIMENSION: PRODUCT
-- ============================

INSERT INTO dw.dim_product (product_id, product_name, category, price)
SELECT 
    product_id,
    product_name,
    category,
    price
FROM stg.products
ON CONFLICT (product_id) 
DO UPDATE SET
    product_name = EXCLUDED.product_name,
    category = EXCLUDED.category,
    price = EXCLUDED.price;

-- ============================
-- DIMENSION: DATE
-- ============================

INSERT INTO dw.dim_date (date_key, date, year, month, day, day_of_week)
SELECT DISTINCT
    TO_CHAR(order_date, 'YYYYMMDD')::INTEGER AS date_key,
    order_date::DATE AS date,
    EXTRACT(YEAR FROM order_date)::INTEGER AS year,
    EXTRACT(MONTH FROM order_date)::INTEGER AS month,
    EXTRACT(DAY FROM order_date)::INTEGER AS day,
    EXTRACT(DOW FROM order_date)::INTEGER AS day_of_week
FROM stg.orders
WHERE order_date IS NOT NULL
ON CONFLICT (date_key) DO NOTHING;

-- ============================
-- FACT: ORDERS
-- ============================

-- First, create a CTE to aggregate order items
WITH order_aggregates AS (
    SELECT 
        order_id,
        SUM(quantity * unit_price) AS gross_revenue,
        SUM(quantity) AS total_items
    FROM stg.order_items
    WHERE quantity IS NOT NULL 
      AND unit_price IS NOT NULL
    GROUP BY order_id
),
-- Get the latest payment per order
latest_payments AS (
    SELECT DISTINCT ON (order_id)
        order_id,
        payment_status,
        payment_method,
        payment_date
    FROM stg.payments
    ORDER BY order_id, payment_date DESC
)
-- Build fact table
INSERT INTO dw.fact_orders (
    order_id,
    customer_key,
    order_date_key,
    status,
    gross_revenue,
    total_items,
    payment_status,
    payment_method
)
SELECT 
    o.order_id,
    dc.customer_key,
    TO_CHAR(o.order_date, 'YYYYMMDD')::INTEGER AS order_date_key,
    o.status,
    COALESCE(oa.gross_revenue, 0) AS gross_revenue,
    COALESCE(oa.total_items, 0) AS total_items,
    lp.payment_status,
    lp.payment_method
FROM stg.orders o
LEFT JOIN dw.dim_customer dc ON o.customer_id = dc.customer_id
LEFT JOIN order_aggregates oa ON o.order_id = oa.order_id
LEFT JOIN latest_payments lp ON o.order_id = lp.order_id
WHERE o.order_date IS NOT NULL
ON CONFLICT (order_id)
DO UPDATE SET
    customer_key = EXCLUDED.customer_key,
    order_date_key = EXCLUDED.order_date_key,
    status = EXCLUDED.status,
    gross_revenue = EXCLUDED.gross_revenue,
    total_items = EXCLUDED.total_items,
    payment_status = EXCLUDED.payment_status,
    payment_method = EXCLUDED.payment_method;
