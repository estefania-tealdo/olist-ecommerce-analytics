import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

# --- Page config ---
st.set_page_config(
    page_title="Olist E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)

# --- DB connection ---
@st.cache_resource
def get_connection():
    return duckdb.connect("data/olist.duckdb", read_only=True)

con = get_connection()

# --- Helper to run queries ---
@st.cache_data
def run_query(query: str) -> pd.DataFrame:
    return con.execute(query).fetchdf()

# --- Sidebar filter ---
st.sidebar.header("Filters")

states_df = run_query("""
    SELECT DISTINCT customer_state
    FROM main.fct_orders
    WHERE customer_state IS NOT NULL
    ORDER BY customer_state
""")

selected_states = st.sidebar.multiselect(
    "Customer State",
    options=states_df["customer_state"].tolist(),
    default=states_df["customer_state"].tolist()
)

state_filter = "'" + "','".join(selected_states) + "'" if selected_states else "''"

# --- Header ---
st.title("🛒 Olist E-Commerce Analytics")
st.caption("Brazilian e-commerce data — 2016 to 2018")

st.divider()

# --- KPI cards ---
st.subheader("Key Metrics")

kpis = run_query(f"""
    SELECT
        COUNT(order_id)                         AS total_orders,
        ROUND(SUM(total_revenue), 2)            AS total_revenue,
        ROUND(AVG(total_revenue), 2)            AS avg_order_value,
        ROUND(AVG(actual_delivery_days), 1)     AS avg_delivery_days,
        ROUND(AVG(avg_review_score), 2)         AS avg_review_score
    FROM main.fct_orders
    WHERE order_status = 'delivered'
    AND total_revenue IS NOT NULL
    AND customer_state IN ({state_filter})
""")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Orders", f"{int(kpis['total_orders'][0]):,}")
col2.metric("Total Revenue", f"R$ {kpis['total_revenue'][0]:,.0f}")
col3.metric("Avg Order Value", f"R$ {kpis['avg_order_value'][0]:,.2f}")
col4.metric("Avg Delivery Days", f"{kpis['avg_delivery_days'][0]} days")
col5.metric("Avg Review Score", f"{kpis['avg_review_score'][0]} / 5")

st.divider()

# --- Revenue over time ---
st.subheader("Revenue Over Time")

revenue_by_month = run_query(f"""
    SELECT
        strftime(purchased_at, '%Y-%m') AS month,
        SUM(total_revenue)              AS revenue
    FROM main.fct_orders
    WHERE order_status = 'delivered'
    AND total_revenue IS NOT NULL
    AND customer_state IN ({state_filter})
    GROUP BY month
    ORDER BY month
""")

fig_revenue = px.line(
    revenue_by_month,
    x="month",
    y="revenue",
    markers=True,
    labels={"month": "Month", "revenue": "Revenue (R$)"}
)
fig_revenue.update_layout(height=400)

st.plotly_chart(fig_revenue, use_container_width=True)

st.divider()

# --- Top sellers & Revenue by state ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Top 10 Sellers")

    top_sellers = run_query(f"""
        SELECT
            seller_id,
            SUM(total_revenue) AS revenue
        FROM main.fct_orders fo
        JOIN main.stg_order_items oi USING (order_id)
        WHERE fo.order_status = 'delivered'
        AND fo.total_revenue IS NOT NULL
        AND fo.customer_state IN ({state_filter})
        GROUP BY seller_id
        ORDER BY revenue DESC
        LIMIT 10
    """)

    fig_sellers = px.bar(
        top_sellers,
        x="revenue",
        y="seller_id",
        orientation="h",
        labels={"revenue": "Revenue (R$)", "seller_id": "Seller"}
    )
    fig_sellers.update_layout(height=400, yaxis={'categoryorder': 'total ascending'})

    st.plotly_chart(fig_sellers, use_container_width=True)

with col_right:
    st.subheader("Revenue by State")

    # NOTE: this chart intentionally ignores the state filter —
    # it needs to show all states for context, regardless of selection
    revenue_by_state = run_query("""
        SELECT
            customer_state,
            SUM(total_revenue) AS revenue
        FROM main.fct_orders
        WHERE order_status = 'delivered'
        AND total_revenue IS NOT NULL
        GROUP BY customer_state
        ORDER BY revenue DESC
    """)

    fig_state = px.bar(
        revenue_by_state,
        x="customer_state",
        y="revenue",
        labels={"customer_state": "State", "revenue": "Revenue (R$)"}
    )
    fig_state.update_layout(height=400)

    st.plotly_chart(fig_state, use_container_width=True)

st.divider()

# --- Review score distribution ---
st.subheader("Review Score Distribution")

review_dist = run_query(f"""
    SELECT
        avg_review_score AS review_score,
        COUNT(*)         AS order_count
    FROM main.fct_orders
    WHERE order_status = 'delivered'
    AND avg_review_score IS NOT NULL
    AND customer_state IN ({state_filter})
    GROUP BY avg_review_score
    ORDER BY avg_review_score
""")

fig_reviews = px.bar(
    review_dist,
    x="review_score",
    y="order_count",
    labels={"review_score": "Review Score", "order_count": "Number of Orders"}
)
fig_reviews.update_layout(height=400)

st.plotly_chart(fig_reviews, use_container_width=True)