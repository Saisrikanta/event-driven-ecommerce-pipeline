# Event-Driven E-commerce Data Pipeline

This README is designed to showcase the professional architecture of your DataFoundation project. It highlights the transition from a "Raw Data" stream to a "Business Intelligence" suite.

🛡️ DataFoundation: End-to-End Event-Driven Analytics Pipeline
DataFoundation is a production-grade data engineering project that simulates a real-world e-commerce ecosystem. It moves data through a complete lifecycle: from a live synthetic event generator to a Google BigQuery cloud warehouse, culminating in an executive-level BI dashboard.

🏗️ Technical Architecture
The project follows a Medallion (Tiered) Architecture to ensure data reliability and scalability.

Operational Layer (Source):

Event Generator: A Python script using Faker to simulate real-time customer orders and lifecycles.

Ingestion API: A FastAPI application that validates incoming JSON events.

Operational DB: MySQL serves as the landing zone for raw, transactional data.

Analytical Layer (Warehouse):

ETL Pipeline: A Python/Pandas engine that extracts data from MySQL, performs silver-level cleaning (deduplication, standardization, null-handling), and loads it into Google BigQuery.

Data Modeling: Implements a Star Schema with a central Fact Table (stg_events) and multiple Dimension Tables (dim_customers, dim_products).

Gold Layer (Data Marts):

Specialized SQL Views created in BigQuery to provide high-performance slices of data for Sales, Operations, and Customer Geography.

Presentation Layer (BI):

Streamlit Dashboard: A real-time interface displaying 10+ visualizations, including revenue trends, geographic heatmaps, and operational KPIs.

🚀 Getting Started
1. Prerequisites
Python 3.10+

MySQL Server

Google Cloud Project with BigQuery enabled

GCP Service Account Key (stored in config/gcp-key.json)

2. Installation
Bash
# Clone the repository
git clone https://github.com/your-repo/DataFoundation.git

# Install dependencies
pip install -r requirements.txt
3. Running the Pipeline
To see the full flow, open four terminal windows and run:

Step	Component	Command
1	Ingestion API	uvicorn api.main:app --reload
2	Event Generator	python generator/generator.py
3	Warehouse Load	python warehouse/load_to_bigquery.py
4	BI Dashboard	streamlit run dashboard/app.py
📊 Key Features & Visualizations
Real-time KPIs: Total Revenue, Order Volume, Avg Order Value, and Delivery Success Rate.

Geospatial Insights: Treemaps and Heatmaps analyzing customer concentration by State and City.

Sales Trends: Cumulative growth area charts and category-wise performance distributions.

Operational Health: Funnel analysis of order statuses (Created vs. Delivered vs. Cancelled).

🛠️ Tech Stack
Language: Python (FastAPI, Pandas, SQLAlchemy, Plotly)

Databases: MySQL (OLTP), Google BigQuery (OLAP)

Infrastructure: Google Cloud Platform (GCP)

Visualization: Streamlit

Developed by: Sai SriKanta
