"""Data transformation - transforms staging into data warehouse."""

from src.db import run_sql_file
from src.config import SQL_DIR


def run_transforms() -> None:
    """
    Execute transformation SQL to populate data warehouse tables.
    Transforms staging data into star schema with dimensions and facts.
    """
    print("=" * 60)
    print("STEP 3: TRANSFORM STAGING TO DATA WAREHOUSE")
    print("=" * 60)
    
    transforms_sql = SQL_DIR / '02_transforms.sql'
    
    print("🔄 Running transformations...")
    print("  • Populating dim_customer...")
    print("  • Populating dim_product...")
    print("  • Populating dim_date...")
    print("  • Building fact_orders...")
    
    run_sql_file(transforms_sql)
    
    print("\n✅ Data warehouse transformation complete\n")


if __name__ == '__main__':
    # Test transformations
    run_transforms()
