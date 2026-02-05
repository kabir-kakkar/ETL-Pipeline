"""Data quality checks for the ETL pipeline."""

from typing import Dict, Tuple
from src.db import execute_query


def run_quality_checks() -> Tuple[Dict[str, int], Dict[str, int]]:
    """
    Run data quality checks on the data warehouse.
    
    Returns:
        Tuple of (all_results, failures) where:
        - all_results: Dict mapping check name to count
        - failures: Dict mapping failed check name to count (non-zero values)
    """
    print("=" * 60)
    print("STEP 4: DATA QUALITY CHECKS")
    print("=" * 60)
    
    checks = {
        'null_order_id_in_fact': """
            SELECT COUNT(*) 
            FROM dw.fact_orders 
            WHERE order_id IS NULL
        """,
        'negative_gross_revenue': """
            SELECT COUNT(*) 
            FROM dw.fact_orders 
            WHERE gross_revenue < 0
        """,
        'broken_customer_fk': """
            SELECT COUNT(*) 
            FROM dw.fact_orders f
            LEFT JOIN dw.dim_customer c ON f.customer_key = c.customer_key
            WHERE f.customer_key IS NOT NULL 
              AND c.customer_key IS NULL
        """,
        'broken_date_fk': """
            SELECT COUNT(*) 
            FROM dw.fact_orders f
            LEFT JOIN dw.dim_date d ON f.order_date_key = d.date_key
            WHERE f.order_date_key IS NOT NULL 
              AND d.date_key IS NULL
        """,
        'null_customer_key_in_fact': """
            SELECT COUNT(*) 
            FROM dw.fact_orders 
            WHERE customer_key IS NULL
        """,
        'zero_revenue_paid_orders': """
            SELECT COUNT(*) 
            FROM dw.fact_orders 
            WHERE payment_status = 'paid' 
              AND (gross_revenue = 0 OR gross_revenue IS NULL)
        """
    }
    
    results = {}
    failures = {}
    
    print("🔍 Running quality checks...\n")
    
    for check_name, query in checks.items():
        try:
            result = execute_query(query)
            count = result[0][0] if result else 0
            results[check_name] = count
            
            # Check if this is a failure (non-zero count is bad)
            if count > 0:
                failures[check_name] = count
                print(f"  ❌ {check_name}: {count} issues found")
            else:
                print(f"  ✅ {check_name}: passed")
        
        except Exception as e:
            print(f"  ⚠️  {check_name}: check failed to execute - {e}")
            results[check_name] = -1
            failures[check_name] = -1
    
    # Summary
    print("\n" + "=" * 60)
    if failures:
        print(f"⚠️  QUALITY CHECK SUMMARY: {len(failures)} checks failed")
        print("=" * 60)
        for check, count in failures.items():
            print(f"  • {check}: {count}")
    else:
        print("✅ QUALITY CHECK SUMMARY: All checks passed!")
        print("=" * 60)
    
    print()
    
    return results, failures


def get_row_counts() -> Dict[str, int]:
    """
    Get row counts for all tables in the data warehouse.
    
    Returns:
        Dictionary mapping table name to row count
    """
    tables = {
        'stg.customers': 'SELECT COUNT(*) FROM stg.customers',
        'stg.products': 'SELECT COUNT(*) FROM stg.products',
        'stg.orders': 'SELECT COUNT(*) FROM stg.orders',
        'stg.order_items': 'SELECT COUNT(*) FROM stg.order_items',
        'stg.payments': 'SELECT COUNT(*) FROM stg.payments',
        'dw.dim_customer': 'SELECT COUNT(*) FROM dw.dim_customer',
        'dw.dim_product': 'SELECT COUNT(*) FROM dw.dim_product',
        'dw.dim_date': 'SELECT COUNT(*) FROM dw.dim_date',
        'dw.fact_orders': 'SELECT COUNT(*) FROM dw.fact_orders'
    }
    
    counts = {}
    
    print("📊 Row counts by table:")
    print("-" * 40)
    
    for table_name, query in tables.items():
        try:
            result = execute_query(query)
            count = result[0][0] if result else 0
            counts[table_name] = count
            print(f"  {table_name:25} {count:>8,}")
        except Exception as e:
            print(f"  {table_name:25} ERROR")
            counts[table_name] = -1
    
    print()
    
    return counts


if __name__ == '__main__':
    # Test quality checks
    results, failures = run_quality_checks()
    print("\nRow counts:")
    get_row_counts()
