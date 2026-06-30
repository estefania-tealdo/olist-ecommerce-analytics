# Olist E-Commerce Analytics

End-to-end data engineering pipeline built on the Brazilian E-Commerce
Public Dataset (Olist) — from raw CSVs to an interactive dashboard.

## Stack

- **DuckDB** — local analytical warehouse
- **dbt Core** — SQL transformations, testing, documentation
- **Great Expectations** — data quality validation on raw sources
- **Python + pandas** — ingestion
- **Streamlit + Plotly** — interactive dashboard

## Architecture

```mermaid
flowchart LR
    A[("📄 CSVs<br/>Olist dataset")] --> B{"🛡️ Great Expectations<br/>raw validation"}
    B -->|pass| C["🐍 load_raw.py<br/>Python ingestion"]
    B -->|fail| X(["⛔ Pipeline stops"])
    C --> D[("🦆 DuckDB<br/>Bronze layer")]
    D --> E["dbt staging models<br/>Silver layer"]
    E --> F["dbt mart models<br/>Gold layer · star schema"]
    F --> G["📊 Streamlit + Plotly<br/>Interactive dashboard"]

    style A fill:#FAEEDA,stroke:#633806,color:#3d3d3a
    style B fill:#EEEDFE,stroke:#3C3489,color:#3d3d3a
    style X fill:#FAECE7,stroke:#712B13,color:#3d3d3a
    style C fill:#E6F1FB,stroke:#0C447C,color:#3d3d3a
    style D fill:#E6F1FB,stroke:#0C447C,color:#3d3d3a
    style E fill:#E1F5EE,stroke:#085041,color:#3d3d3a
    style F fill:#E1F5EE,stroke:#085041,color:#3d3d3a
    style G fill:#EAF3DE,stroke:#27500A,color:#3d3d3a
```

## Star schema

```mermaid
erDiagram
    fct_orders }o--|| dim_customers : customer_id
    fct_orders }o--|| dim_products : product_id
    fct_orders }o--|| dim_sellers : seller_id

    fct_orders {
        string order_id PK
        string customer_id FK
        float total_revenue
        int actual_delivery_days
        float avg_review_score
    }
    dim_customers {
        string customer_id PK
        string customer_city
        string customer_state
        int total_orders
    }
    dim_products {
        string product_id PK
        string product_category_name_english
        float product_weight_g
    }
    dim_sellers {
        string seller_id PK
        string seller_city
        string seller_state
    }
```

- `fct_orders` — fact table, one row per order
- `dim_customers`, `dim_products`, `dim_sellers` — dimension tables

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt

python3 scripts/validate_raw.py    # validate raw data with GX
python3 scripts/load_raw.py        # load CSVs into DuckDB

cd olist_dbt
dbt run
dbt test

cd ..
streamlit run app.py
```

## Data quality

- 24 dbt tests on staging models
- 35 dbt tests on mart models (including referential integrity checks)
- 9 Great Expectations validations on raw source data

## Dataset

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
~100k orders, 2016-2018