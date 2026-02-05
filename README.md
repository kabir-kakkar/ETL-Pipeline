# E-commerce ETL Pipeline

A production-ready end-to-end ETL pipeline that extracts raw e-commerce data, loads it into PostgreSQL staging tables, transforms it into a star-schema data warehouse, and performs data quality checks.

## 🎯 What This Project Does

1. **Extract**: Generates realistic e-commerce data (customers, products, orders, payments) as CSV and JSON files
2. **Load**: Ingests raw data into PostgreSQL staging schema using UPSERT operations
3. **Transform**: Builds a star-schema data warehouse with dimension and fact tables
4. **Quality**: Runs automated data quality checks (null keys, negative revenue, referential integrity)
5. **Analyze**: Provides KPI queries for business metrics (daily revenue, orders, AOV)

## 🛠 Tech Stack

- **Language**: Python 3.11+
- **Libraries**: pandas, numpy, psycopg2-binary, python-dotenv
- **Database**: PostgreSQL 15 (Docker)
- **Orchestration**: Python scripts with SQL transforms

## 📊 Data Warehouse Schema

### Staging Layer (`stg`)
- `stg.customers` - Raw customer data
- `stg.products` - Product catalog
- `stg.orders` - Order headers
- `stg.order_items` - Order line items
- `stg.payments` - Payment transactions

### Data Warehouse Layer (`dw`)
- `dw.dim_customer` - Customer dimension with surrogate keys
- `dw.dim_product` - Product dimension
- `dw.dim_date` - Date dimension
- `dw.fact_orders` - Order facts with metrics and foreign keys

## 🚀 How to Run

### 1. Start PostgreSQL Database
```bash
docker compose up -d
```

### 2. Set Up Python Environment
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env if you need different connection settings
```

### 4. Run the ETL Pipeline
```bash
python -m src.run_pipeline
```

The pipeline will:
- Create database schemas and tables
- Generate synthetic e-commerce data
- Load data into staging tables
- Transform into star schema
- Run quality checks
- Report results

### 5. Query KPIs
```bash
# Run KPI analysis
psql -h localhost -U etl_user -d etl_dw -f sql/03_kpis.sql

# Or connect interactively
psql -h localhost -U etl_user -d etl_dw
# Password: etl_pass
```

## 📁 Project Structure

```
ecommerce-etl-pipeline/
├── README.md
├── requirements.txt
├── .env.example
├── docker-compose.yml
├── data/
│   ├── raw/              # Generated source files
│   └── processed/        # For future use
├── sql/
│   ├── 01_create_tables.sql   # DDL for staging and warehouse
│   ├── 02_transforms.sql      # ETL transformations
│   └── 03_kpis.sql            # Business metrics queries
└── src/
    ├── __init__.py
    ├── config.py          # Configuration management
    ├── db.py              # Database utilities
    ├── extract.py         # Data generation
    ├── load.py            # Staging loaders
    ├── transform.py       # Transformation orchestration
    ├── quality.py         # Data quality checks
    └── run_pipeline.py    # Main pipeline orchestrator
```

## 🔍 Key Features

- **Idempotent Operations**: UPSERTs ensure pipeline can be re-run safely
- **Data Quality**: Automated checks for null keys, negative revenue, broken foreign keys
- **Realistic Data**: Generated data includes intentional "messiness" (duplicates, nulls)
- **Star Schema**: Optimized for analytical queries with proper dimension modeling
- **Type Safety**: Proper data type handling and validation
- **Logging**: Clear step-by-step execution logs

## 📈 Sample KPIs

The pipeline calculates:
- **Daily Orders**: Count of orders per day
- **Daily Revenue**: Total revenue (paid orders only)
- **Average Order Value (AOV)**: Revenue ÷ Orders

## 🧪 Data Quality Checks

1. Null primary keys in fact tables
2. Negative revenue values
3. Broken foreign key relationships
4. Referential integrity between fact and dimension tables

## 🛑 Cleanup

```bash
# Stop and remove PostgreSQL container
docker compose down

# Remove data volume (WARNING: deletes all data)
docker compose down -v
```

## 📝 Notes

- Default dataset: 300 customers, 80 products, 1200 orders
- Payment statuses: paid, pending, failed
- Includes 5 product categories and multiple payment methods
- Date dimension auto-generates from order dates

## 🎓 Resume Talking Points

- Built end-to-end ETL pipeline with Python and PostgreSQL
- Implemented star-schema data warehouse with dimension and fact tables
- Designed idempotent data loading using UPSERT operations
- Created automated data quality framework with validation checks
- Orchestrated multi-stage transformation pipeline (Extract → Load → Transform)
- Optimized batch operations using psycopg2 execute_batch
- Containerized database infrastructure with Docker Compose
