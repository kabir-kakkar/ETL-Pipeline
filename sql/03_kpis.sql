-- E-commerce ETL Pipeline - KPI Queries
-- Business metrics for daily reporting

-- Daily Revenue, Orders, and Average Order Value (AOV)
SELECT 
    dd.date,
    COUNT(DISTINCT fo.order_id) AS orders,
    ROUND(SUM(fo.gross_revenue), 2) AS revenue,
    ROUND(AVG(fo.gross_revenue), 2) AS aov
FROM dw.fact_orders fo
INNER JOIN dw.dim_date dd ON fo.order_date_key = dd.date_key
WHERE fo.payment_status = 'paid'
GROUP BY dd.date
ORDER BY dd.date;
