"""Main ETL pipeline orchestrator."""

import sys
import time
from src.db import run_sql_file
from src.config import SQL_DIR
from src.extract import generate_raw_data
from src.load import load_all_staging
from src.transform import run_transforms
from src.quality import run_quality_checks, get_row_counts


def print_banner(text: str, char: str = "=") -> None:
    """Print a formatted banner."""
    print("\n" + char * 60)
    print(text)
    print(char * 60)


def main() -> int:
    """
    Main ETL pipeline orchestrator.
    
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    start_time = time.time()
    
    print_banner("🚀 E-COMMERCE ETL PIPELINE", "=")
    print("Starting pipeline execution...\n")
    
    try:
        # ===== STEP 0: CREATE TABLES =====
        print_banner("STEP 0: CREATE DATABASE SCHEMAS & TABLES", "=")
        create_tables_sql = SQL_DIR / '01_create_tables.sql'
        print("📋 Creating schemas: stg, dw")
        print("📋 Creating staging tables...")
        print("📋 Creating data warehouse tables...")
        run_sql_file(create_tables_sql)
        print("\n✅ Database setup complete\n")
        
        # ===== STEP 1: EXTRACT =====
        print_banner("STEP 1: EXTRACT - GENERATE RAW DATA", "=")
        file_paths = generate_raw_data(
            n_customers=300,
            n_products=80,
            n_orders=1200,
            seed=7
        )
        
        # ===== STEP 2: LOAD =====
        load_all_staging()
        
        # ===== STEP 3: TRANSFORM =====
        run_transforms()
        
        # ===== STEP 4: QUALITY CHECKS =====
        results, failures = run_quality_checks()
        
        # ===== STEP 5: ROW COUNTS =====
        print_banner("STEP 5: VALIDATION - ROW COUNTS", "=")
        get_row_counts()
        
        # ===== FINAL SUMMARY =====
        elapsed_time = time.time() - start_time
        
        print_banner("🎉 PIPELINE EXECUTION COMPLETE", "=")
        print(f"⏱️  Total execution time: {elapsed_time:.2f} seconds")
        print(f"📁 Raw data files: {len(file_paths)}")
        print(f"✅ Quality checks passed: {len(results) - len(failures)}/{len(results)}")
        
        if failures:
            print(f"⚠️  Quality checks failed: {len(failures)}")
            print("\n⚠️  PIPELINE COMPLETED WITH WARNINGS")
            print("\nTo view KPIs, run:")
            print("  psql -h localhost -U etl_user -d etl_dw -f sql/03_kpis.sql")
            return 1
        else:
            print("\n✅ PIPELINE COMPLETED SUCCESSFULLY")
            print("\nNext steps:")
            print("  1. View KPIs: psql -h localhost -U etl_user -d etl_dw -f sql/03_kpis.sql")
            print("  2. Connect to DB: psql -h localhost -U etl_user -d etl_dw")
            print("  3. Explore data warehouse tables in the 'dw' schema")
            return 0
    
    except Exception as e:
        print(f"\n❌ PIPELINE FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
