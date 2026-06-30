import duckdb
import pandas as pd
from pathlib import Path

# Paths
DATA_DIR = Path("data")
DB_PATH = Path("data/olist.duckdb")

# Mapeo de archivos CSV a nombres de tablas
CSV_TABLES = {
    "olist_orders_dataset.csv": "raw_orders",
    "olist_order_items_dataset.csv": "raw_order_items",
    "olist_order_payments_dataset.csv": "raw_order_payments",
    "olist_order_reviews_dataset.csv": "raw_order_reviews",
    "olist_customers_dataset.csv": "raw_customers",
    "olist_products_dataset.csv": "raw_products",
    "olist_sellers_dataset.csv": "raw_sellers",
    "olist_geolocation_dataset.csv": "raw_geolocation",
    "product_category_name_translation.csv": "raw_product_category_translation",
}

def load_csv_to_duckdb():
    con = duckdb.connect(str(DB_PATH))

    for csv_file, table_name in CSV_TABLES.items():
        csv_path = DATA_DIR / csv_file

        if not csv_path.exists():
            print(f"SKIP — no encontrado: {csv_file}")
            continue

        con.execute(f"DROP TABLE IF EXISTS {table_name}")
        con.execute(f"""
            CREATE TABLE {table_name} AS
            SELECT * FROM read_csv_auto('{csv_path}')
        """)

        count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        print(f"OK  {table_name:40s} {count:>7,} filas")

    con.close()
    print("\nDuckDB listo en:", DB_PATH)

if __name__ == "__main__":
    load_csv_to_duckdb()