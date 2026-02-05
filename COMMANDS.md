# 🎯 EXACT TERMINAL COMMANDS TO RUN

Copy and paste these commands in order:

## Option 1: Automated (Recommended) ⚡

```bash
cd "/Users/mukulkakkar/Desktop/Personal Project/ETL_Pipeline"
./run.sh
```

---

## Option 2: Manual Step-by-Step 📋

### Step 1: Start Database
```bash
cd "/Users/mukulkakkar/Desktop/Personal Project/ETL_Pipeline"
docker compose up -d
sleep 5  # Wait for PostgreSQL to start
```

### Step 2: Setup Python Environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Configure Environment
```bash
cp .env.example .env
```

### Step 4: Run ETL Pipeline
```bash
python -m src.run_pipeline
```

### Step 5: View KPIs
```bash
psql -h localhost -U etl_user -d etl_dw -f sql/03_kpis.sql
# Password: etl_pass
```

---

## Quick Commands Reference 📌

### View Database Interactively
```bash
psql -h localhost -U etl_user -d etl_dw
# Password: etl_pass
```

### Check Container Status
```bash
docker ps
```

### View Container Logs
```bash
docker logs etl_postgres
```

### Stop Database
```bash
docker compose stop
```

### Stop and Delete All Data
```bash
docker compose down -v
```

### Re-run Pipeline
```bash
source venv/bin/activate  # If not already activated
python -m src.run_pipeline
```

### Deactivate Virtual Environment
```bash
deactivate
```

---

## Sample SQL Queries to Run 🔍

After connecting with `psql`:

```sql
-- View first 10 orders with customer names
SELECT 
    f.order_id,
    c.full_name,
    dd.date,
    f.gross_revenue,
    f.payment_status
FROM dw.fact_orders f
JOIN dw.dim_customer c ON f.customer_key = c.customer_key
JOIN dw.dim_date dd ON f.order_date_key = dd.date_key
LIMIT 10;

-- Top 5 customers by revenue
SELECT 
    c.full_name,
    c.city,
    c.state,
    COUNT(f.order_id) AS orders,
    ROUND(SUM(f.gross_revenue), 2) AS total_revenue
FROM dw.fact_orders f
JOIN dw.dim_customer c ON f.customer_key = c.customer_key
WHERE f.payment_status = 'paid'
GROUP BY c.customer_key, c.full_name, c.city, c.state
ORDER BY total_revenue DESC
LIMIT 5;

-- Revenue by product category
SELECT 
    p.category,
    COUNT(DISTINCT oi.order_id) AS orders,
    SUM(oi.quantity) AS units_sold,
    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM stg.order_items oi
JOIN dw.dim_product p ON oi.product_id = p.product_id
JOIN dw.fact_orders f ON oi.order_id = f.order_id
WHERE f.payment_status = 'paid'
GROUP BY p.category
ORDER BY revenue DESC;

-- Daily trends (last 30 days of data)
SELECT 
    dd.date,
    COUNT(DISTINCT f.order_id) AS orders,
    ROUND(SUM(f.gross_revenue), 2) AS revenue,
    ROUND(AVG(f.gross_revenue), 2) AS aov
FROM dw.fact_orders f
JOIN dw.dim_date dd ON f.order_date_key = dd.date_key
WHERE f.payment_status = 'paid'
GROUP BY dd.date
ORDER BY dd.date DESC
LIMIT 30;
```

---

## 🎉 Success Indicators

After running the pipeline, you should see:

✅ PostgreSQL container running (`docker ps`)  
✅ 5 files in `data/raw/` directory  
✅ All quality checks passed  
✅ Row counts: ~300 customers, ~80 products, ~1200 orders  
✅ No errors in pipeline output  

---

## 📞 Quick Troubleshooting

**Problem**: "Connection refused"  
**Solution**: Wait 10 seconds after `docker compose up -d`

**Problem**: "Module not found"  
**Solution**: Make sure virtual environment is activated: `source venv/bin/activate`

**Problem**: "Port already in use"  
**Solution**: Stop other PostgreSQL instances: `brew services stop postgresql`

**Problem**: "psql: command not found"  
**Solution**: Install PostgreSQL client: `brew install postgresql`

---

**That's it! You now have a production-ready ETL pipeline running locally. 🚀**
