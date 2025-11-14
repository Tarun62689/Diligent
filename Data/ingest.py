# ingest.py
import sqlite3
from pathlib import Path
import pandas as pd

DATA_DIR = Path("data")
DB_PATH = Path("ecommerce.db")

def create_tables(conn):
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS customers (
      customer_id INTEGER PRIMARY KEY,
      name TEXT,
      email TEXT,
      phone TEXT,
      city TEXT,
      created_at TEXT
    );""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
      product_id INTEGER PRIMARY KEY,
      product_name TEXT,
      category TEXT,
      price REAL,
      stock_qty INTEGER
    );""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
      order_id INTEGER PRIMARY KEY,
      customer_id INTEGER,
      order_date TEXT,
      total_amount REAL
    );""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
      order_item_id INTEGER PRIMARY KEY,
      order_id INTEGER,
      product_id INTEGER,
      quantity INTEGER,
      price REAL
    );""")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS payments (
      payment_id INTEGER PRIMARY KEY,
      order_id INTEGER,
      payment_method TEXT,
      amount REAL,
      status TEXT,
      paid_at TEXT
    );""")
    conn.commit()

def ingest_csv_to_table(conn, csv_path: Path, table_name: str):
    # Read CSV with pandas and write to SQL
    df = pd.read_csv(csv_path)
    # handle empty frames safely
    if df.empty:
        print(f"[WARN] {csv_path} is empty. Skipping insert to {table_name}.")
        return
    df.to_sql(table_name, conn, if_exists="append", index=False)
    print(f"[OK] Inserted {len(df)} rows into {table_name} from {csv_path.name}")

def main():
    if not DATA_DIR.exists():
        raise SystemExit(f"Data folder not found: {DATA_DIR.resolve()}")

    # Connect to sqlite (creates file if not exists)
    conn = sqlite3.connect(str(DB_PATH))
    create_tables(conn)

    # Mapping CSV -> table name
    mapping = {
        "customers.csv": "customers",
        "products.csv": "products",
        "orders.csv": "orders",
        "order_items.csv": "order_items",
        "payments.csv": "payments"
    }

    for fname, table in mapping.items():
        csv_path = DATA_DIR / fname
        if not csv_path.exists():
            print(f"[WARN] {csv_path} does not exist, skipping.")
            continue
        ingest_csv_to_table(conn, csv_path, table)

    # Quick integrity checks
    cur = conn.cursor()
    for table in mapping.values():
        cur.execute(f"SELECT COUNT(1) FROM {table}")
        count = cur.fetchone()[0]
        print(f"Table {table}: {count} rows")

    conn.close()
    print(f"\nIngestion finished. SQLite DB created at: {DB_PATH.resolve()}")

if __name__ == "__main__":
    main()
