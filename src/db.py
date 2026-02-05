"""Database utilities for ETL pipeline."""

import psycopg2
from psycopg2.extras import execute_batch
from pathlib import Path
from typing import List, Tuple, Optional
from src.config import DB_CONFIG


def get_conn():
    """
    Create and return a PostgreSQL database connection.
    
    Returns:
        psycopg2.connection: Active database connection
    """
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        print(f"❌ Database connection failed: {e}")
        raise


def run_sql_file(file_path: Path) -> None:
    """
    Read and execute a SQL file.
    
    Args:
        file_path: Path to SQL file
    """
    if not file_path.exists():
        raise FileNotFoundError(f"SQL file not found: {file_path}")
    
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            sql_content = file_path.read_text()
            cur.execute(sql_content)
            conn.commit()
        print(f"✓ Executed SQL file: {file_path.name}")
    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ SQL execution failed for {file_path.name}: {e}")
        raise
    finally:
        conn.close()


def batch_upsert(
    table: str,
    columns: List[str],
    rows: List[Tuple],
    conflict_column: str
) -> int:
    """
    Perform batch UPSERT (INSERT ... ON CONFLICT DO UPDATE) operation.
    
    Args:
        table: Fully qualified table name (e.g., 'stg.customers')
        columns: List of column names
        rows: List of tuples containing row data
        conflict_column: Column name for conflict resolution (usually PK)
    
    Returns:
        Number of rows processed
    """
    if not rows:
        print(f"⚠ No rows to insert into {table}")
        return 0
    
    conn = get_conn()
    try:
        # Build SQL statement
        cols_str = ', '.join(columns)
        placeholders = ', '.join(['%s'] * len(columns))
        
        # Build UPDATE clause for non-conflict columns
        update_cols = [col for col in columns if col != conflict_column]
        update_clause = ', '.join([f"{col} = EXCLUDED.{col}" for col in update_cols])
        
        sql = f"""
            INSERT INTO {table} ({cols_str})
            VALUES ({placeholders})
            ON CONFLICT ({conflict_column})
            DO UPDATE SET {update_clause}
        """
        
        with conn.cursor() as cur:
            execute_batch(cur, sql, rows, page_size=1000)
            conn.commit()
            row_count = len(rows)
        
        print(f"✓ Upserted {row_count:,} rows into {table}")
        return row_count
    
    except psycopg2.Error as e:
        conn.rollback()
        print(f"❌ Batch upsert failed for {table}: {e}")
        raise
    finally:
        conn.close()


def execute_query(query: str) -> List[Tuple]:
    """
    Execute a SELECT query and return results.
    
    Args:
        query: SQL SELECT statement
    
    Returns:
        List of result tuples
    """
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(query)
            results = cur.fetchall()
        return results
    except psycopg2.Error as e:
        print(f"❌ Query execution failed: {e}")
        raise
    finally:
        conn.close()
