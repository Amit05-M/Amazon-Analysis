import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="Amazon Review Dashboard",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM DARK UI (CSS)
# --------------------------------------------------
st.markdown("""
<style>
.stApp {
    background-color: #0E1117;
    color: white;
}

section[data-testid="stSidebar"] {
    background-color: #161A23;
}

div[data-testid="metric-container"] {
    background-color: #161A23;
    border: 1px solid #2A2F3A;
    padding: 16px;
    border-radius: 14px;
    text-align: center;
}

div[data-testid="metric-container"] label {
    font-size: 14px;
    color: #9CA3AF;
}

div[data-testid="metric-container"] div {
    font-size: 28px;
    font-weight: bold;
}

footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# LOAD & CLEAN DATA
# --------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("F:\Project\Amazon\cleaned_reviews.csv")

    df = df.rename(columns={
        'reviews.date': 'review_date',
        'reviews.rating': 'rating',
        'reviews.text': 'review_text',
        'reviews.doRecommend': 'recommend'
    })

    df['review_date'] = pd.to_datetime(df['review_date'], errors='coerce')
    df = df.dropna(subset=['review_date'])

    df['year'] = df['review_date'].dt.year
    df['month'] = df['review_date'].dt.month
    df['month_name'] = df['review_date'].dt.month_name()

    # FIX CATEGORY (MAIN CATEGORY ONLY)
    df['category'] = (
        df['category']
        .astype(str)
        .str.split(',')
        .str[0]
        .str.strip()
    )

    return df


df = load_data()

# --------------------------------------------------
# TITLE
# --------------------------------------------------
st.title("📊 Amazon Product Review Dashboard")
st.markdown("Interactive analysis of Amazon product reviews")

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------
st.sidebar.markdown("## 🎛 Filters")

categories = sorted(df['category'].dropna().unique())
selected_category = st.sidebar.selectbox("📦 Select Category", categories)

years = sorted(df['year'].unique())
selected_year = st.sidebar.selectbox("📅 Select Year", years)

# --------------------------------------------------
# FILTER DATA
# --------------------------------------------------
filtered_df = df[
    (df['category'] == selected_category) &
    (df['year'] == selected_year)
]

if filtered_df.empty:
    st.warning("No data available for the selected category and year.")
    st.stop()

# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------
st.markdown("## 🔍 Overview")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Total Reviews", f"{len(filtered_df):,}")

with c2:
    st.metric("Average Rating", f"{filtered_df['rating'].mean():.2f}")

with c3:
    st.metric(
        "Recommend %",
        f"{(filtered_df['recommend'] == True).mean() * 100:.2f}%"
    )

st.markdown("---")

# --------------------------------------------------
# YEARLY REVIEW TREND
# --------------------------------------------------
st.markdown("## 📈 Yearly Review Trend")

all_years = range(df['year'].min(), df['year'].max() + 1)

yearly_reviews = (
    df[df['category'] == selected_category]
    .groupby('year')
    .size()
    .reindex(all_years, fill_value=0)
    .reset_index()
)

yearly_reviews.columns = ['year', 'review_count']

fig_year = px.line(
    yearly_reviews,
    x="year",
    y="review_count",
    markers=True,
    template="plotly_dark",
    title=f"Yearly Review Trend - {selected_category}"
)

fig_year.update_layout(
    xaxis_title="Year",
    yaxis_title="Number of Reviews",
    height=420
)

st.plotly_chart(fig_year, use_container_width=True)

st.markdown("---")

# --------------------------------------------------
# MONTHLY REVIEW TREND
# --------------------------------------------------
st.markdown("## 📅 Monthly Review Trend")

monthly_reviews = (
    filtered_df
    .groupby(['month', 'month_name'])
    .size()
    .reset_index(name='review_count')
    .sort_values('month')
)

fig_month = px.bar(
    monthly_reviews,
    x="month_name",
    y="review_count",
    template="plotly_dark",
    title=f"Monthly Review Trend - {selected_category} ({selected_year})"
)

fig_month.update_layout(
    xaxis_title="Month",
    yaxis_title="Number of Reviews",
    height=420
)

st.plotly_chart(fig_month, use_container_width=True)
