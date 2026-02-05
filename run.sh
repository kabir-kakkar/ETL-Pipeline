#!/bin/bash
# Quick start script for E-commerce ETL Pipeline

set -e

echo "🚀 E-commerce ETL Pipeline - Quick Start"
echo "========================================"
echo ""

# Step 1: Start PostgreSQL
echo "📦 Step 1: Starting PostgreSQL container..."
docker compose up -d
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 5
echo "✅ PostgreSQL is running"
echo ""

# Step 2: Setup Python environment
echo "🐍 Step 2: Setting up Python environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Step 3: Install dependencies
echo "📦 Step 3: Installing Python dependencies..."
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "✅ Dependencies installed"
echo ""

# Step 4: Setup .env file
echo "⚙️  Step 4: Setting up environment configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ .env file created"
else
    echo "✅ .env file already exists"
fi
echo ""

# Step 5: Run the pipeline
echo "🔄 Step 5: Running ETL pipeline..."
echo "========================================"
python -m src.run_pipeline

# Check exit code
if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 SUCCESS! Pipeline completed successfully"
    echo ""
    echo "📊 Next steps:"
    echo "  1. View KPIs:"
    echo "     psql -h localhost -U etl_user -d etl_dw -f sql/03_kpis.sql"
    echo ""
    echo "  2. Connect to database interactively:"
    echo "     psql -h localhost -U etl_user -d etl_dw"
    echo "     Password: etl_pass"
    echo ""
    echo "  3. Query example:"
    echo "     SELECT * FROM dw.fact_orders LIMIT 10;"
else
    echo ""
    echo "⚠️  Pipeline completed with warnings. Check logs above."
fi
