import streamlit as st
import pandas as pd
from google.cloud import bigquery
import plotly.express as px
import plotly.graph_objects as go
import os
from streamlit_autorefresh import st_autorefresh

# =====================================================
# 1. PAGE CONFIG & HIGH-CONTRAST SIDEBAR CSS
# =====================================================
st.set_page_config(page_title="Event Driven Pipeline", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    /* HIDE DEFAULT HEADER */
    /* This makes the top bar transparent so the 'Open' button stays visible */
header[data-testid="stHeader"] {
    background-color: rgba(0,0,0,0) !important;
    color: #0f0c29 !important; /* Adjust icon color to be visible on white */
}
    
    /* THE FIX: Floating Neon Toggle Button for the Sidebar */
    button[data-testid="stSidebarCollapseButton"] {
        background-color: #00d4ff !important;
        color: #0f0c29 !important;
        border: 2px solid #ffffff !important;
        border-radius: 8px !important;
        box-shadow: 0 0 15px #00d4ff !important;
        position: fixed !important;
        top: 12px !important;
        left: 12px !important;
        z-index: 10001 !important;
    }

    /* MASTER HEADER */
    .fixed-header {
        position: fixed; top: 0; left: 0; width: 100%;
        background-color: #0f0c29; color: #00d4ff;
        text-align: center; padding: 12px 0;
        font-size: 26px; font-weight: bold; z-index: 999;
        border-bottom: 2px solid #00d4ff;
    }
    
    .stApp { background: linear-gradient(135deg, #0f0c29, #302b63, #24243e); color: white; overflow: hidden; }
    .block-container { padding-top: 4.8rem !important; height: 100vh; }
    
    /* SIDEBAR: PURE WHITE BACKGROUND FOR MAX CONTRAST */
    section[data-testid="stSidebar"] { 
        background-color: #ffffff !important; 
        border-right: 2px solid #00d4ff;
    }
    
    /* FORCE ALL SIDEBAR TEXT TO BLACK */
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span { 
        color: #000000 !important; 
        font-weight: 800 !important; 
        opacity: 1 !important;
    }

    /* Fix dropdown selection text visibility */
    div[data-baseweb="select"] > div { 
        color: #000000 !important; 
        background-color: #f0f2f6 !important;
        font-weight: bold !important; 
    }

    /* KPI Cards & Chart Alignment */
    div[data-testid="stMetric"] { background-color: rgba(255, 255, 255, 0.08); border: 1px solid rgba(0, 212, 255, 0.4); border-radius: 14px; padding: 10px; }
    [data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color: #ffffff !important; }
</style>
<div class="fixed-header">🚀 E-commerce Event Driven Pipeline</div>
""", unsafe_allow_html=True)

# =====================================================
# 2. SIDEBAR FILTERS (Functional Requirements)
# =====================================================
st.sidebar.title("🎨 Control Panel")

# Filter 1: Auto-Refresh
refresh_rate = st.sidebar.selectbox("⏲️ Auto-Refresh", ["Off", "10s", "30s", "1m"], index=2)
if refresh_rate != "Off":
    interval_map = {"10s": 10000, "30s": 30000, "1m": 60000}
    st_autorefresh(interval=interval_map[refresh_rate], key="data_refresh")

# Filter 2: Category
selected_cat = st.sidebar.selectbox("🏷️ Select Category", ["electronics", "health_beauty"])

# Filter 3: Event Status
selected_event_type = st.sidebar.radio("⚡ Event Filter", ["All Events", "Successful Only", "Unsuccessful Only"])

# Filter 4: Geo Toggle
region_level = st.sidebar.selectbox("🌎 Geographic Level", ["State", "City"])

# =====================================================
# 3. DATA LOGIC & FILTERING
# =====================================================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.join(BASE_DIR, "config", "gcp-key.json")
client = bigquery.Client()

@st.cache_data(ttl=5)
def get_master_data():
    query = "SELECT * FROM `ecommerce-pipeline-488011.ecommerce_analytics.mart_master_bridge`"
    return client.query(query).to_dataframe()

df = get_master_data()

# Logic for dynamic filtering
mask = (df['category_english'] == selected_cat)
if selected_event_type == "Successful Only":
    mask = mask & df['event_type'].isin(["order_created", "payment_processed", "order_delivered"])
elif selected_event_type == "Unsuccessful Only":
    mask = mask & df['event_type'].isin(["payment_failed", "order_cancelled"])

df_f = df[mask].copy()
df_f["customer_city"] = df_f["customer_city"].str.title()
geo_col = "customer_state" if region_level == "State" else "customer_city"

# =====================================================
# 4. CONTENT GRID
# =====================================================
display_name = selected_cat.replace('_', ' ').title()
st.markdown(f"## 📊 {display_name} Performance")

k1, k2, k3, k4, k5 = st.columns(5)
rev = df_f['total_event_value'].sum()
orders = df_f['order_id'].nunique()
k1.metric("Total Revenue", f"${rev:,.0f}")
k2.metric("Total Events", f"{len(df_f):,}")
k3.metric("Avg Order", f"${(rev/orders):,.0f}" if orders else "$0")
k4.metric("Satisfaction", f"{df_f['review_score'].mean():.1f} ⭐" if not df_f.empty else "N/A")
k5.metric("Units Sold", f"{df_f['quantity'].sum():,.0f}")

st.markdown("<br>", unsafe_allow_html=True)

# Row 1 - Charts
c1, c2, c3 = st.columns([1.8, 1.2, 1.2])
with c1:
    st.markdown(f"### 🏆 Top {region_level}s")
    if not df_f.empty:
        geo_sales = df_f.groupby(geo_col)['total_event_value'].sum().nlargest(8).reset_index().sort_values(by='total_event_value', ascending=True)
        fig = px.bar(geo_sales, x='total_event_value', y=geo_col, orientation='h', template="plotly_dark", color='total_event_value', color_continuous_scale='GnBu')
        fig.update_layout(height=260, margin=dict(l=0, r=0, t=0, b=0), showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

with c2:
    st.markdown("### 💳 Payment Methods")
    if not df_f.empty:
        pay_data = df_f.groupby([geo_col, 'live_payment_type'])['total_event_value'].sum().reset_index()
        fig = px.bar(pay_data, x='live_payment_type', y='total_event_value', color=geo_col, template="plotly_dark")
        fig.update_layout(height=260, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

with c3:
    st.markdown("### 📡 Event Distribution")
    if not df_f.empty:
        event_counts = df_f['event_type'].value_counts().reset_index().sort_values(by='count', ascending=False)
        event_counts.columns = ['event_type', 'count']
        fig = px.bar(event_counts, x='event_type', y='count', template="plotly_dark", color='count', color_continuous_scale='Teal')
        fig.update_layout(height=260, margin=dict(l=0, r=0, t=0, b=0), showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

# Row 2
c4, c5, c6 = st.columns(3)
with c4:
    st.markdown("### ⭐ Sentiment")
    if not df_f.empty:
        fig = px.histogram(df_f, x="review_score", color=geo_col, template="plotly_dark", barmode="group")
        fig.update_layout(height=220, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

with c5:
    st.markdown("### 🔻 Funnel")
    if not df_f.empty:
        counts = df_f['event_type'].value_counts()
        stages = ["order_created", "payment_processed", "order_delivered"]
        fig = go.Figure(go.Funnel(y=stages, x=[counts.get(s, 0) for s in stages]))
        fig.update_layout(height=220, template="plotly_dark", margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

with c6:
    st.markdown(f"### 🌎 Orders by {region_level}")
    if not df_f.empty:
        region_data = df_f.groupby(geo_col)['order_id'].nunique().reset_index().sort_values(by='order_id', ascending=False).head(6)
        fig = px.pie(region_data, names=geo_col, values='order_id', hole=0.5, template="plotly_dark")
        fig.update_traces(textinfo="percent+label")
        fig.update_layout(height=220, showlegend=False, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)