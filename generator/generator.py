import time
import random
from datetime import datetime, timezone
import pandas as pd
import os
import requests
from faker import Faker

# 1. Config & Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API_URL = "http://localhost:8000/events"

print("📂 Loading Core Datasets to anchor Faker data...")

try:
    customers_df = pd.read_csv(os.path.join(BASE_DIR, "data", "olist_customers_dataset.csv"))
    items_df = pd.read_csv(os.path.join(BASE_DIR, "data", "olist_order_items_dataset.csv")).dropna(subset=['order_id', 'product_id'])
    payments_df = pd.read_csv(os.path.join(BASE_DIR, "data", "olist_order_payments_dataset.csv"))
except FileNotFoundError as e:
    print(f"❌ Error loading CSVs: {e}. Check your data folder!")
    exit(1)

# Initialize Faker
fake = Faker()

def create_base_order():
    """Anchors the fake data to real IDs so BigQuery JOINs succeed."""
    real_item = items_df.sample(1).iloc[0]
    real_customer = customers_df.sample(1).iloc[0]
    
    return {
        "order_id": real_item["order_id"],                  # REAL: So reviews join properly
        "customer_id": real_customer["customer_id"],        # REAL: So geography joins properly
        "product_id": real_item["product_id"],              # REAL: So categories join properly
        
        # FAKER: Everything else is dynamically generated!
        "session_id": f"sess_{fake.uuid4()[:8]}", 
        "price": round(fake.pyfloat(min_value=5.0, max_value=800.0), 2),
        "quantity": fake.random_int(min=1, max=4),
        "payment_type": fake.random_element(elements=payments_df['payment_type'].dropna().unique().tolist())
    }

def create_event(event_type, base_order):
    """Wraps the base order into our specific FastAPI payload schema."""
    return {
        "event_id": fake.uuid4(),                           # FAKER: Guarantee unique event ID
        "session_id": base_order["session_id"],
        "event_type": event_type,
        "event_timestamp": datetime.now(timezone.utc).isoformat(),
        "customer_id": base_order["customer_id"],
        "product_id": base_order["product_id"],
        "order_id": base_order["order_id"],
        "payment_type": base_order["payment_type"],
        "price": base_order["price"],
        "quantity": base_order["quantity"]
    }

def simulate_order_lifecycle():
    """Generates a realistic sequence of events for a single order."""
    base_order = create_base_order()
    events = []

    # 1. Order Created
    events.append(create_event("order_created", base_order))
    time.sleep(fake.pyfloat(min_value=0.1, max_value=0.5)) 

    if fake.boolean(chance_of_getting_true=80): # 80% Success Rate using Faker
        # 2. Payment Processed
        events.append(create_event("payment_processed", base_order))
        time.sleep(fake.pyfloat(min_value=0.5, max_value=1.5)) 
        
        # 3. Order Shipped
        events.append(create_event("order_shipped", base_order))
        time.sleep(fake.pyfloat(min_value=0.5, max_value=2.0)) 
        
        # 4. Order Delivered
        events.append(create_event("order_delivered", base_order))
    else: 
        # 2. Payment Failed
        events.append(create_event("payment_failed", base_order))
        time.sleep(fake.pyfloat(min_value=0.1, max_value=0.3))
        
        # 3. Order Cancelled
        events.append(create_event("order_cancelled", base_order))

    return events

if __name__ == "__main__":
    print("🚀 Starting Faker-Powered Event Stream... (Press Ctrl+C to stop)")
    
    while True:
        lifecycle = simulate_order_lifecycle()
        
        for event in lifecycle:
            try:
                response = requests.post(API_URL, json=event)
                
                if response.status_code == 201:
                    print(f"✅ Sent: {event['event_type']} | Order: {event['order_id'][:8]}... | Price: ${event['price']}")
                else:
                    print(f"❌ API Error {response.status_code}: {response.text}")
                    
            except requests.exceptions.ConnectionError:
                print("⚠️ Cannot connect to API. Is FastAPI running on port 8000?")
                time.sleep(5)
                
        print("-" * 50)
        time.sleep(2)