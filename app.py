
import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="SalesPulse | Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================
# CUSTOM CSS
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #0B1120;
    color: #F8FAFC;
}
[data-testid="stSidebar"] {
    background-color: #111C30;
}
[data-testid="stMetric"] {
    background: #17243A;
    border: 1px solid #263B59;
    padding: 20px;
    border-radius: 14px;
}
[data-testid="stMetricLabel"] {
    color: #94A3B8;
}
[data-testid="stMetricValue"] {
    color: #38BDF8;
}
h1, h2, h3 {
    color: #F8FAFC !important;
}
.stTabs [data-baseweb="tab"] {
    color: #CBD5E1;
}
div[data-testid="stPlotlyChart"] {
    background: #111C30;
    border-radius: 12px;
    padding: 8px;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# LOAD DATA
# =====================================

@st.cache_data
def load_data():

    df = pd.read_csv("Sales Data.csv")
    original_rows = len(df)

    df = df.drop(columns=["Unnamed: 0"], errors="ignore")

    df["Quantity Ordered"] = pd.to_numeric(
        df["Quantity Ordered"], errors="coerce"
    )

    df["Price Each"] = pd.to_numeric(
        df["Price Each"], errors="coerce"
    )

    df["Order Date"] = pd.to_datetime(
        df["Order Date"], errors="coerce"
    )

    before_missing = len(df)
    df = df.dropna().copy()
    missing_removed = before_missing - len(df)

    before_duplicates = len(df)
    df = df.drop_duplicates().copy()
    duplicates_removed = before_duplicates - len(df)

    before_year = len(df)
    df = df[df["Order Date"].dt.year == 2019].copy()
    non_2019_removed = before_year - len(df)

    df["Sales"] = (
        df["Quantity Ordered"] * df["Price Each"]
    )

    df["Month"] = df["Order Date"].dt.month_name()
    df["Month Number"] = df["Order Date"].dt.month
    df["Hour"] = df["Order Date"].dt.hour
    df["Day"] = df["Order Date"].dt.day_name()

    city_state = df["Purchase Address"].str.extract(
        r",\s*([^,]+),\s*([A-Z]{2})\s+\d{5}$"
    )

    df["City"] = city_state[0] + " (" + city_state[1] + ")"

    df = df.dropna(subset=["City"]).copy()

    cleaning = pd.DataFrame({
        "Cleaning Step": [
            "Original Rows",
            "Missing Rows Removed",
            "Duplicate Rows Removed",
            "Non-2019 Rows Removed",
            "Final Cleaned Rows"
        ],
        "Rows": [
            original_rows,
            missing_removed,
            duplicates_removed,
            non_2019_removed,
            len(df)
        ]
    })

    return df, cleaning


try:
    df, cleaning = load_data()

except FileNotFoundError:
    st.error("Sales Data.csv not found. Keep it beside app.py.")
    st.stop()

except Exception as e:
    st.error(f"Data loading error: {e}")
    st.stop()

if df.empty:
    st.error("No valid 2019 records found.")
    st.stop()

# =====================================
# CHART THEME
# =====================================

chart_layout = {
    "template": "plotly_dark",
    "paper_bgcolor": "#111C30",
    "plot_bgcolor": "#111C30",
    "font": {"color": "#F8FAFC"},
    "margin": {"l": 35, "r": 25, "t": 65, "b": 45}
}

# =====================================
# HEADER
# =====================================

st.title("📊 SalesPulse")
st.markdown(
    "### Electronics Sales Intelligence Dashboard"
)
st.caption(
    "DATA ANALYTICS • EXPLORATORY DATA ANALYSIS • 2019"
)

st.divider()

# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("⚙️ Dashboard Controls")
st.sidebar.caption("Customize your analysis")

month_order = [
    "January", "February", "March", "April",
    "May", "June", "July", "August",
    "September", "October", "November", "December"
]

available_months = [
    m for m in month_order if m in df["Month"].unique()
]

months = st.sidebar.multiselect(
    "📅 Select Months",
    available_months,
    default=available_months
)

cities = st.sidebar.multiselect(
    "🏙️ Select Cities",
    sorted(df["City"].unique()),
    default=sorted(df["City"].unique())
)

products = st.sidebar.multiselect(
    "📦 Select Products",
    sorted(df["Product"].unique()),
    default=sorted(df["Product"].unique())
)

filtered = df[
    df["Month"].isin(months)
    & df["City"].isin(cities)
    & df["Product"].isin(products)
].copy()

if filtered.empty:
    st.warning("No records found. Change your filters.")
    st.stop()

# =====================================
# KPI CARDS
# =====================================

total_sales = filtered["Sales"].sum()
total_orders = filtered["Order ID"].nunique()
total_items = filtered["Quantity Ordered"].sum()

average_order = (
    total_sales / total_orders if total_orders else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("💰 Total Revenue", f"${total_sales:,.2f}")
c2.metric("🛒 Total Orders", f"{total_orders:,}")
c3.metric("📦 Items Sold", f"{total_items:,.0f}")
c4.metric("📈 Average Order Value", f"${average_order:,.2f}")

st.divider()

# =====================================
# TABS
# =====================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview",
    "📈 Univariate Analysis",
    "🔍 Bivariate Analysis",
    "🧹 Data Cleaning"
])

# =====================================
# TAB 1: OVERVIEW
# =====================================

with tab1:

    st.header("Sales Performance Overview")

    monthly = filtered.groupby(
        ["Month Number", "Month"], as_index=False
    )["Sales"].sum().sort_values("Month Number")

    st.subheader("Monthly Revenue")

    fig = px.bar(
        monthly,
        x="Month",
        y="Sales",
        text_auto=".2s",
        title="Revenue Generated Each Month"
    )
    fig.update_layout(**chart_layout)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        city_sales = filtered.groupby(
            "City", as_index=False
        )["Sales"].sum().sort_values(
            "Sales", ascending=False
        )

        fig = px.bar(
            city_sales,
            x="City",
            y="Sales",
            title="Revenue by City"
        )
        fig.update_layout(**chart_layout)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        product_sales = filtered.groupby(
            "Product", as_index=False
        )["Quantity Ordered"].sum().sort_values(
            "Quantity Ordered", ascending=False
        )

        fig = px.bar(
            product_sales,
            x="Product",
            y="Quantity Ordered",
            title="Products Sold"
        )
        fig.update_layout(**chart_layout)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Orders by Hour")

    hourly = filtered.groupby("Hour")[
        "Order ID"
    ].nunique().reset_index(name="Orders")

    fig = px.line(
        hourly,
        x="Hour",
        y="Orders",
        markers=True,
        title="Customer Ordering Patterns"
    )
    fig.update_layout(**chart_layout)
    st.plotly_chart(fig, use_container_width=True)

# =====================================
# TAB 2: UNIVARIATE
# =====================================

with tab2:

    st.header("Univariate Analysis")

    st.write(
        "Explore individual variables and understand "
        "their distributions."
    )

    for column in [
        "Quantity Ordered",
        "Price Each",
        "Sales",
        "Product",
        "City",
        "Month",
        "Hour"
    ]:

        st.subheader(f"Distribution of {column}")

        if column in ["Product", "City", "Month", "Hour"]:

            counts = filtered[column].value_counts().reset_index()
            counts.columns = [column, "Count"]

            if column == "Month":
                counts["Month"] = pd.Categorical(
                    counts["Month"],
                    categories=month_order,
                    ordered=True
                )
                counts = counts.sort_values("Month")

            fig = px.bar(
                counts,
                x=column,
                y="Count",
                title=f"Count by {column}"
            )

        else:

            fig = px.histogram(
                filtered,
                x=column,
                nbins=30,
                title=f"Distribution of {column}"
            )

        fig.update_layout(**chart_layout)
        st.plotly_chart(fig, use_container_width=True)

# =====================================
# TAB 3: BIVARIATE
# =====================================

with tab3:

    st.header("Bivariate Analysis")

    st.write(
        "Explore relationships between two different variables."
    )

    # Price vs Quantity
    st.subheader("1. Price vs Quantity")

    sample = filtered.sample(
        min(3000, len(filtered)),
        random_state=42
    )

    fig = px.scatter(
        sample,
        x="Price Each",
        y="Quantity Ordered",
        opacity=0.5,
        title="Price vs Quantity Ordered"
    )
    fig.update_layout(**chart_layout)
    st.plotly_chart(fig, use_container_width=True)

    # Product vs Sales
    st.subheader("2. Product vs Revenue")

    product_revenue = filtered.groupby(
        "Product", as_index=False
    )["Sales"].sum().sort_values(
        "Sales", ascending=False
    )

    fig = px.bar(
        product_revenue,
        x="Product",
        y="Sales",
        title="Revenue by Product"
    )
    fig.update_layout(**chart_layout)
    st.plotly_chart(fig, use_container_width=True)

    # City vs Sales
    st.subheader("3. City vs Revenue")

    city_sales = filtered.groupby(
        "City", as_index=False
    )["Sales"].sum().sort_values(
        "Sales", ascending=False
    )

    fig = px.bar(
        city_sales,
        x="City",
        y="Sales",
        title="Revenue Comparison by City"
    )
    fig.update_layout(**chart_layout)
    st.plotly_chart(fig, use_container_width=True)

    # Month vs Orders
    st.subheader("4. Month vs Orders")

    monthly_orders = filtered.groupby(
        ["Month Number", "Month"]
    )["Order ID"].nunique().reset_index(
        name="Orders"
    ).sort_values("Month Number")

    fig = px.line(
        monthly_orders,
        x="Month",
        y="Orders",
        markers=True,
        title="Monthly Order Trends"
    )
    fig.update_layout(**chart_layout)
    st.plotly_chart(fig, use_container_width=True)

    # Research questions
    st.divider()
    st.header("Research Questions and Findings")

    st.subheader(
        "Question 1: Which product generates the highest revenue?"
    )

    best_product = product_revenue.iloc[0]

    st.success(
        f"{best_product['Product']} generated the highest "
        f"revenue: ${best_product['Sales']:,.2f}."
    )

    st.subheader(
        "Question 2: Which city generates the highest revenue?"
    )

    best_city = city_sales.iloc[0]

    st.success(
        f"{best_city['City']} generated the highest "
        f"revenue: ${best_city['Sales']:,.2f}."
    )

    st.caption(
        "Findings reflect the currently selected dashboard filters."
    )

# =====================================
# TAB 4: CLEANING
# =====================================

with tab4:

    st.header("Data Cleaning and Quality Report")

    st.subheader("Cleaning Summary")

    st.dataframe(
        cleaning,
        use_container_width=True,
        hide_index=True
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Original Rows",
        f"{cleaning.iloc[0]['Rows']:,}"
    )

    col2.metric(
        "Final Cleaned Rows",
        f"{cleaning.iloc[-1]['Rows']:,}"
    )

    st.divider()

    st.subheader("Missing Values")

    missing = filtered.isnull().sum().reset_index()
    missing.columns = ["Column", "Missing Values"]

    st.dataframe(
        missing,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Quantity Distribution")

    fig = px.histogram(
        filtered,
        x="Quantity Ordered",
        nbins=20,
        title="Quantity Ordered Distribution"
    )
    fig.update_layout(**chart_layout)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Sales Outlier Analysis")

    fig = px.box(
        filtered,
        y="Sales",
        title="Sales Distribution and Outliers"
    )
    fig.update_layout(**chart_layout)
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "Outliers are not automatically errors. "
        "Investigate unusual observations before removing them."
    )

    st.subheader("Cleaned Dataset Preview")

    st.dataframe(
        filtered.head(100),
        use_container_width=True
    )

    st.download_button(
        "⬇️ Download Cleaned CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="SalesPulse_Cleaned_Data.csv",
        mime="text/csv"
    )

# =====================================
# FOOTER
# =====================================

st.divider()

st.markdown(
    "<center>SalesPulse | Electronics Sales Intelligence | 2019</center>",
    unsafe_allow_html=True
)
