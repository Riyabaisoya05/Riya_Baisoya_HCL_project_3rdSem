
import streamlit as st
import pandas as pd
from pathlib import Path

# Locate project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset path
DATA_FILE = BASE_DIR / "data" / "clean" / "credit_card_transactions.csv"

st.set_page_config(
    page_title="Fraud Analysis Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(ellipse at 82% 0%, rgba(47, 91, 145, .16), transparent 34%),
            #0b1020;
        color: #e8eef8;
    }
    [data-testid="stHeader"] { background: rgba(11, 16, 32, .75); }
    .block-container { max-width: 1480px; padding: 2rem 2.4rem 3rem; }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #121b2c 0%, #101522 100%);
        border-right: 1px solid rgba(148, 163, 184, .12);
    }
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
        color: #f1f5f9;
        font-size: 1.05rem;
    }
    .hero {
        padding: 1.65rem 1.8rem;
        margin: 0 0 1.5rem;
        border: 1px solid rgba(103, 232, 219, .2);
        border-radius: 20px;
        background: linear-gradient(115deg, rgba(20, 45, 67, .98), rgba(24, 31, 56, .96));
        box-shadow: 0 18px 50px rgba(0, 0, 0, .18);
    }
    .hero-eyebrow {
        color: #67e8d5;
        font-size: .75rem;
        font-weight: 700;
        letter-spacing: .14em;
        text-transform: uppercase;
        margin-bottom: .6rem;
    }
    .hero h1 {
        color: #f8fafc;
        font-size: clamp(1.7rem, 3vw, 2.5rem);
        letter-spacing: -.04em;
        line-height: 1.15;
        margin: 0 0 .55rem;
    }
    .hero p { color: #b7c5d8; margin: 0; font-size: 1rem; }
    .section-heading {
        color: #f1f5f9;
        font-size: 1.22rem;
        font-weight: 700;
        letter-spacing: -.02em;
        margin: 1.55rem 0 .75rem;
    }
    .section-note { color: #94a3b8; font-size: .88rem; margin: -.4rem 0 1rem; }
    [data-testid="stMetric"] {
        padding: 1.05rem 1.15rem;
        border: 1px solid rgba(148, 163, 184, .14);
        border-radius: 16px;
        background: linear-gradient(145deg, rgba(24, 34, 54, .96), rgba(18, 25, 41, .96));
        box-shadow: 0 10px 24px rgba(0, 0, 0, .12);
    }
    [data-testid="stMetricLabel"] { color: #a9b8cb; }
    [data-testid="stMetricValue"] { color: #f8fafc; }
    [data-testid="stMetricDelta"] { color: #67e8d5; }
    div[data-testid="stAlert"] { border-radius: 12px; }
    div[data-testid="stDataFrame"] {
        border: 1px solid rgba(148, 163, 184, .14);
        border-radius: 14px;
        overflow: hidden;
    }
    hr { border-color: rgba(148, 163, 184, .14); }
    </style>
    """,
    unsafe_allow_html=True,
)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)
    df["transaction_timestamp"] = pd.to_datetime(
        df["transaction_timestamp"], errors="coerce"
    )
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["is_fraud"] = pd.to_numeric(df["is_fraud"], errors="coerce")
    df = df.dropna(
        subset=["transaction_timestamp", "amount", "is_fraud"]
    )
    return df

df = load_data()

st.markdown(
    """
    <div class="hero">
        <div class="hero-eyebrow">Transaction intelligence · Risk overview</div>
        <h1>Credit Card Fraud Dashboard</h1>
        <p>Explore transaction activity, monitor fraud patterns, and compare trends across your selected filters.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar filters
st.sidebar.markdown("## Dashboard Filters")
st.sidebar.caption("Refine the data shown across the dashboard.")

countries = ["All"] + sorted(df["country"].dropna().unique().tolist())
channels = ["All"] + sorted(df["channel"].dropna().unique().tolist())

selected_country = st.sidebar.selectbox("Country", countries)
selected_channel = st.sidebar.selectbox("Transaction channel", channels)

fraud_status = st.sidebar.selectbox(
    "Transaction status",
    ["All", "Fraud", "Legitimate"]
)

min_date = df["transaction_timestamp"].min().date()
max_date = df["transaction_timestamp"].max().date()

date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Apply filters
filtered_df = df.copy()

if selected_country != "All":
    filtered_df = filtered_df[
        filtered_df["country"] == selected_country
    ]

if selected_channel != "All":
    filtered_df = filtered_df[
        filtered_df["channel"] == selected_channel
    ]

if fraud_status == "Fraud":
    filtered_df = filtered_df[filtered_df["is_fraud"] == 1]
elif fraud_status == "Legitimate":
    filtered_df = filtered_df[filtered_df["is_fraud"] == 0]

# Handle date selection
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["transaction_timestamp"].dt.date >= start_date) &
        (filtered_df["transaction_timestamp"].dt.date <= end_date)
    ]

# Calculate KPIs
total = len(filtered_df)
fraud = filtered_df[filtered_df["is_fraud"] == 1]
fraud_count = len(fraud)

legitimate_count = len(
    filtered_df[filtered_df["is_fraud"] == 0]
)

fraud_percentage = (
    fraud_count / total * 100 if total else 0
)

total_amount = filtered_df["amount"].sum()

st.markdown('<div class="section-heading">At a glance</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="section-note">Showing results for <b>{selected_country}</b> · '
    f'<b>{selected_channel}</b> · <b>{fraud_status}</b></div>',
    unsafe_allow_html=True,
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Transactions", f"{total:,}", help="Transactions matching the selected filters")
col2.metric("Fraud transactions", f"{fraud_count:,}", help="Transactions labelled as fraud")
col3.metric("Fraud prevalence", f"{fraud_percentage:.2f}%", help="Fraud transactions as a share of filtered transactions")
col4.metric("Total amount", f"{total_amount:,.2f}", help="Sum of transaction amounts after filtering")

st.divider()

st.markdown('<div class="section-heading">Transaction activity</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-note">Monthly transaction volume, split by transaction status.</div>',
    unsafe_allow_html=True,
)

monthly = filtered_df.copy()
monthly["Month"] = (
    monthly["transaction_timestamp"].dt.to_period("M").astype(str)
)

monthly_trend = (
    monthly.groupby(["Month", "is_fraud"])
    .size()
    .unstack(fill_value=0)
)

monthly_trend = monthly_trend.rename(
    columns={0: "Legitimate", 1: "Fraud"}
)

if monthly_trend.empty:
    st.info("No transactions match the selected filters.")
else:
    st.line_chart(monthly_trend, use_container_width=True)

country_col, channel_col = st.columns(2)

country_data = (
    fraud.groupby("country")
    .size()
    .sort_values(ascending=False)
)

with country_col:
    st.markdown('<div class="section-heading">Fraud by country</div>', unsafe_allow_html=True)
    if country_data.empty:
        st.info("No fraud transactions match the selected filters. Choose Fraud or All under Transaction status to view this chart.")
    else:
        st.bar_chart(country_data, use_container_width=True)

channel_data = (
    fraud.groupby("channel")
    .size()
    .sort_values(ascending=False)
)

with channel_col:
    st.markdown('<div class="section-heading">Fraud by channel</div>', unsafe_allow_html=True)
    if channel_data.empty:
        st.info("No fraud transactions match the selected filters. Choose Fraud or All under Transaction status to view this chart.")
    else:
        st.bar_chart(channel_data, use_container_width=True)

st.divider()

with st.expander("Explore filtered transactions", expanded=False):
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

st.caption("Data source: data/clean/credit_card_transactions.csv")
