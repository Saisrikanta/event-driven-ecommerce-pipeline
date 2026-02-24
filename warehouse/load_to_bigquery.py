import os
import time
import pandas as pd
from google.cloud import bigquery
from sqlalchemy import create_engine

# --- 1. CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.join(BASE_DIR, "config", "gcp-key.json")

PROJECT_ID = "ecommerce-pipeline-488011"
DATASET_ID = f"{PROJECT_ID}.ecommerce_analytics"
MYSQL_URL = "mysql+pymysql://root:root@localhost:3306/ecommerce_events"

client = bigquery.Client()

# The 7 Datasets for your Multi-Fact Architecture
DIM_TABLES = {
    "dim_customers": "data/olist_customers_dataset.csv",
    "dim_geolocation": "data/olist_geolocation_dataset.csv",
    "dim_products": "data/olist_products_dataset.csv",
    "dim_category_translation": "data/product_category_name_translation.csv",
    "fact_order_reviews": "data/olist_order_reviews_dataset.csv",
    "fact_order_payments": "data/olist_order_payments_dataset.csv",
    "fact_order_items": "data/olist_order_items_dataset.csv"
}

def clean_and_transform(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans live events before sending to BigQuery."""
    df['event_timestamp'] = pd.to_datetime(df['event_timestamp'])
    
    # Ensure all IDs are strings to prevent BigQuery schema errors
    id_cols = ['event_id', 'order_id', 'customer_id', 'product_id', 'session_id']
    for col in id_cols:
        if col in df.columns:
            df[col] = df[col].astype(str)
    return df

def sync_csv_data():
    """Uploads the 7 CSV files to BigQuery."""
    for table_name, rel_path in DIM_TABLES.items():
        file_path = os.path.join(BASE_DIR, rel_path)
        if os.path.exists(file_path):
            print(f"📂 Uploading {table_name}...")
            df = pd.read_csv(file_path, low_memory=False).drop_duplicates()
            job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
            client.load_table_from_dataframe(df, f"{DATASET_ID}.{table_name}", job_config=job_config).result()
            print(f"✅ {table_name} created.")

def run_live_pipeline():
    """Pulls from MySQL and pushes to BigQuery in a loop."""
    engine = create_engine(MYSQL_URL)
    print("\n🚀 Live Pipeline Started. Press Ctrl+C to stop.")
    
    while True:
        try:
            df = pd.read_sql("SELECT * FROM raw_events", engine)
            if not df.empty:
                df = clean_and_transform(df)
                job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
                client.load_table_from_dataframe(df, f"{DATASET_ID}.stg_events", job_config=job_config).result()
                print(f"✨ Synced {len(df)} live events to stg_events.")
            else:
                print("😴 No live events in MySQL. Waiting...")
            time.sleep(15)
        except Exception as e:
            print(f"❌ Pipeline Error: {e}")
            time.sleep(10)

if __name__ == "__main__":
    # This automatically recreates the dataset you just deleted!
    dataset = bigquery.Dataset(DATASET_ID)
    dataset.location = "US"
    client.create_dataset(dataset, exists_ok=True)
    print("🏗️ Dataset recreated successfully.")
    
    sync_csv_data()
    run_live_pipeline()