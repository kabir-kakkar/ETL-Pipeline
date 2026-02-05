"""Data loading - loads raw data into staging tables."""

from pathlib import Path
from typing import List, Tuple
import pandas as pd
from src.db import batch_upsert
from src.config import RAW_DATA_DIR


def load_customers(csv_path: Path = None) -> int:
    """
    Load customers from CSV into staging table.
    Handles duplicates by keeping the latest record per customer_id.
    
    Args:
        csv_path: Path to customers CSV file
    
    Returns:
        Number of rows loaded
    """
    if csv_path is None:
        csv_path = RAW_DATA_DIR / 'customers.csv'
    
    print(f"📥 Loading customers from {csv_path.name}...")
    
    # Read CSV
    df = pd.read_csv(csv_path)
    
    # Parse timestamps
    df['created_at'] = pd.to_datetime(df['created_at'])
    
    # Deduplicate by customer_id, keeping the latest created_at
    df_sorted = df.sort_values('created_at', ascending=False)
    df_dedup = df_sorted.drop_duplicates(subset=['customer_id'], keep='first')
    
    print(f"  ℹ Deduplicated {len(df)} → {len(df_dedup)} records")
    
    # Prepare rows for upsert
    columns = ['customer_id', 'first_name', 'last_name', 'email', 'city', 'state', 'created_at']
    rows = [tuple(row) for row in df_dedup[columns].values]
    
    # Batch upsert
    return batch_upsert('stg.customers', columns, rows, 'customer_id')


def load_products(csv_path: Path = None) -> int:
    """
    Load products from CSV into staging table.
    
    Args:
        csv_path: Path to products CSV file
    
    Returns:
        Number of rows loaded
    """
    if csv_path is None:
        csv_path = RAW_DATA_DIR / 'products.csv'
    
    print(f"📥 Loading products from {csv_path.name}...")
    
    # Read CSV
    df = pd.read_csv(csv_path)
    
    # Prepare rows for upsert
    columns = ['product_id', 'product_name', 'category', 'price']
    rows = [tuple(row) for row in df[columns].values]
    
    # Batch upsert
    return batch_upsert('stg.products', columns, rows, 'product_id')


def load_orders(csv_path: Path = None) -> int:
    """
    Load orders from CSV into staging table.
    
    Args:
        csv_path: Path to orders CSV file
    
    Returns:
        Number of rows loaded
    """
    if csv_path is None:
        csv_path = RAW_DATA_DIR / 'orders.csv'
    
    print(f"📥 Loading orders from {csv_path.name}...")
    
    # Read CSV
    df = pd.read_csv(csv_path)
    
    # Parse timestamps
    df['order_date'] = pd.to_datetime(df['order_date'])
    
    # Prepare rows for upsert
    columns = ['order_id', 'customer_id', 'order_date', 'status']
    rows = [tuple(row) for row in df[columns].values]
    
    # Batch upsert
    return batch_upsert('stg.orders', columns, rows, 'order_id')


def load_order_items(csv_path: Path = None) -> int:
    """
    Load order items from CSV into staging table.
    Handles null quantities by filling with 1.
    
    Args:
        csv_path: Path to order_items CSV file
    
    Returns:
        Number of rows loaded
    """
    if csv_path is None:
        csv_path = RAW_DATA_DIR / 'order_items.csv'
    
    print(f"📥 Loading order items from {csv_path.name}...")
    
    # Read CSV
    df = pd.read_csv(csv_path)
    
    # Coerce quantity to numeric, fill nulls with 1
    df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
    null_count = df['quantity'].isna().sum()
    if null_count > 0:
        print(f"  ℹ Found {null_count} null quantities, filling with 1")
        df['quantity'] = df['quantity'].fillna(1)
    
    # Convert to int
    df['quantity'] = df['quantity'].astype(int)
    
    # Prepare rows for upsert
    columns = ['order_item_id', 'order_id', 'product_id', 'quantity', 'unit_price']
    rows = [tuple(row) for row in df[columns].values]
    
    # Batch upsert
    return batch_upsert('stg.order_items', columns, rows, 'order_item_id')


def load_payments_json(json_path: Path = None) -> int:
    """
    Load payments from JSON into staging table.
    
    Args:
        json_path: Path to payments JSON file
    
    Returns:
        Number of rows loaded
    """
    if json_path is None:
        json_path = RAW_DATA_DIR / 'payments.json'
    
    print(f"📥 Loading payments from {json_path.name}...")
    
    # Read JSON
    df = pd.read_json(json_path, orient='records')
    
    # Parse timestamps
    df['payment_date'] = pd.to_datetime(df['payment_date'])
    
    # Prepare rows for upsert
    columns = ['payment_id', 'order_id', 'payment_date', 'amount', 'payment_method', 'payment_status']
    rows = [tuple(row) for row in df[columns].values]
    
    # Batch upsert
    return batch_upsert('stg.payments', columns, rows, 'payment_id')


def load_all_staging() -> None:
    """
    Load all raw data files into staging tables.
    """
    print("=" * 60)
    print("STEP 2: LOAD RAW DATA INTO STAGING")
    print("=" * 60)
    
    load_customers()
    load_products()
    load_orders()
    load_order_items()
    load_payments_json()
    
    print("\n✅ All staging tables loaded\n")


if __name__ == '__main__':
    # Test loading
    load_all_staging()
