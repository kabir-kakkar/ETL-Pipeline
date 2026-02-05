# 🚀 Complete Setup & Run Guide

## Quick Start (Automated)

The easiest way to run the entire pipeline:

```bash
cd "/Users/mukulkakkar/Desktop/Personal Project/ETL_Pipeline"
./run.sh
```

This script will:
1. Start PostgreSQL via Docker
2. Create Python virtual environment
3. Install all dependencies
4. Configure environment variables
5. Run the complete ETL pipeline

---

## Manual Setup (Step by Step)

If you prefer to run each step manually:

### 1️⃣ Start PostgreSQL Database

```bash
cd "/Users/mukulkakkar/Desktop/Personal Project/ETL_Pipeline"
docker compose up -d
```

Verify it's running:
```bash
docker ps
```

You should see `etl_postgres` container running.

### 2️⃣ Create Python Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4️⃣ Configure Environment Variables

```bash
cp .env.example .env
```

The default values in `.env` should work with the Docker setup. Edit if needed:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=etl_dw
DB_USER=etl_user
DB_PASSWORD=etl_pass
```

### 5️⃣ Run the ETL Pipeline

```bash
python -m src.run_pipeline
```

---

## 📊 Viewing Results

### Option 1: Run KPI Query (Recommended)

```bash
psql -h localhost -U etl_user -d etl_dw -f sql/03_kpis.sql
```

When prompted for password, enter: `etl_pass`

This will show:
- Date
- Number of orders
- Total revenue
- Average Order Value (AOV)

### Option 2: Interactive Database Connection

```bash
psql -h localhost -U etl_user -d etl_dw
# Password: etl_pass
```

Then run queries like:

```sql
-- View fact table
SELECT * FROM dw.fact_orders LIMIT 10;

-- View dimensions
SELECT * FROM dw.dim_customer LIMIT 10;
SELECT * FROM dw.dim_product LIMIT 10;
SELECT * FROM dw.dim_date ORDER BY date LIMIT 10;

-- Business query: Top customers by revenue
SELECT 
    c.full_name,
    c.city,
    COUNT(f.order_id) AS total_orders,
    SUM(f.gross_revenue) AS total_revenue
FROM dw.fact_orders f
JOIN dw.dim_customer c ON f.customer_key = c.customer_key
WHERE f.payment_status = 'paid'
GROUP BY c.customer_key, c.full_name, c.city
ORDER BY total_revenue DESC
LIMIT 10;

-- Revenue by category
SELECT 
    p.category,
    COUNT(DISTINCT f.order_id) AS orders,
    SUM(f.gross_revenue) AS revenue
FROM dw.fact_orders f
JOIN stg.order_items oi ON f.order_id = oi.order_id
JOIN dw.dim_product p ON oi.product_id = p.product_id
WHERE f.payment_status = 'paid'
GROUP BY p.category
ORDER BY revenue DESC;
```

---

## 🔍 Verifying the Pipeline

### Check Row Counts

```sql
-- Staging tables
SELECT 'stg.customers' AS table_name, COUNT(*) FROM stg.customers
UNION ALL
SELECT 'stg.products', COUNT(*) FROM stg.products
UNION ALL
SELECT 'stg.orders', COUNT(*) FROM stg.orders
UNION ALL
SELECT 'stg.order_items', COUNT(*) FROM stg.order_items
UNION ALL
SELECT 'stg.payments', COUNT(*) FROM stg.payments
UNION ALL
SELECT 'dw.dim_customer', COUNT(*) FROM dw.dim_customer
UNION ALL
SELECT 'dw.dim_product', COUNT(*) FROM dw.dim_product
UNION ALL
SELECT 'dw.dim_date', COUNT(*) FROM dw.dim_date
UNION ALL
SELECT 'dw.fact_orders', COUNT(*) FROM dw.fact_orders;
```

### Expected Counts (approximately)
- Customers: ~300
- Products: ~80
- Orders: ~1,200
- Order Items: ~2,000-5,000
- Payments: ~1,300-1,400
- Dim Customer: ~300
- Dim Product: ~80
- Dim Date: ~700 (depends on date range)
- Fact Orders: ~1,200

---

## 🔄 Re-running the Pipeline

The pipeline is idempotent (can be run multiple times safely) thanks to UPSERT operations.

```bash
# With virtual environment activated
python -m src.run_pipeline
```

To start fresh:

```bash
# Stop and remove database (WARNING: deletes all data)
docker compose down -v

# Start again
docker compose up -d

# Wait a few seconds, then run pipeline
python -m src.run_pipeline
```

---

## 🛑 Cleanup & Shutdown

### Stop PostgreSQL (keep data)
```bash
docker compose stop
```

### Stop and remove PostgreSQL (delete data)
```bash
docker compose down -v
```

### Deactivate Python environment
```bash
deactivate
```

---

## 📁 Generated Files

After running the pipeline, you'll find:

```
data/
  raw/
    customers.csv          # 300+ customer records
    products.csv           # 80 product records
    orders.csv             # 1,200 order records
    order_items.csv        # 2,000-5,000 line items
    payments.json          # 1,300+ payment transactions
  processed/               # Reserved for future use
```

---

## 🧪 Testing Individual Components

You can test each module separately:

```bash
# Test data generation only
python -m src.extract

# Test loading only (requires data files)
python -m src.load

# Test transformations only (requires loaded staging data)
python -m src.transform

# Test quality checks only (requires warehouse data)
python -m src.quality
```

---

## 🐛 Troubleshooting

### PostgreSQL won't start
```bash
# Check if port 5432 is already in use
lsof -i :5432

# If another postgres is running, stop it or change the port in docker-compose.yml
```

### Connection refused
```bash
# Check if container is running
docker ps

# Check container logs
docker logs etl_postgres

# Wait a bit longer for PostgreSQL to fully start
sleep 10
```

### Module not found errors
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### psql command not found
```bash
# Install PostgreSQL client on macOS
brew install postgresql
```

---

## 📈 Project Statistics

- **Lines of Code**: ~1,200+ Python lines
- **SQL Scripts**: 3 files
- **Tables Created**: 9 (5 staging + 4 warehouse)
- **Data Generation**: Realistic e-commerce dataset
- **Quality Checks**: 6 automated checks
- **Execution Time**: ~5-15 seconds (depending on hardware)

---

## 💡 Resume Talking Points

When discussing this project:

1. **Architecture**: "Built a 3-layer ETL pipeline with staging, transformation, and data warehouse layers"

2. **Data Modeling**: "Designed star-schema warehouse with 3 dimensions (customer, product, date) and 1 fact table (orders)"

3. **Idempotency**: "Implemented UPSERT operations for idempotent pipeline execution"

4. **Data Quality**: "Created automated quality framework checking null keys, negative revenue, and referential integrity"

5. **Performance**: "Optimized batch loading with psycopg2 execute_batch, processing 1000+ records per batch"

6. **DevOps**: "Containerized database with Docker Compose for reproducible local development"

7. **Best Practices**: "Used configuration management, environment variables, and modular code structure"

8. **Testing**: "Handled real-world data issues like duplicates, nulls, and multiple payment attempts"

---

## 🎯 Next Steps & Extensions

Ideas to enhance this project:

1. **Scheduling**: Add Apache Airflow for scheduling
2. **Monitoring**: Integrate with logging/monitoring (e.g., Prometheus)
3. **Testing**: Add pytest unit tests
4. **CI/CD**: Add GitHub Actions for automated testing
5. **Documentation**: Add data dictionary and ERD diagrams
6. **Analytics**: Create more complex KPI queries
7. **Visualization**: Connect to Tableau/PowerBI
8. **Incremental Loads**: Implement CDC (Change Data Capture)
9. **SCD Type 2**: Add slowly changing dimension support
10. **Data Lineage**: Track data transformations

---

**Happy Data Engineering! 🎉**
