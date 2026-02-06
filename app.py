import streamlit as st
import pandas as pd
import altair as alt

COFFEE_COLORS = ["#4B2E2A", "#7B4B3A", "#C89F7B", "#F3D9B1", "#8B5A2B"]
PRIMARY_COFFEE_COLOR = COFFEE_COLORS[1]

st.set_page_config(
    page_title="Coffee Sales Analytics Dashboard",
    layout="wide"
)

st.title("☕ Coffee Sales Analytics")
st.caption("Understanding sales patterns by time, product, and payment method")

df = pd.read_csv("csv/Coffe_sales.csv")

# ======================
# DATA PREP
# ======================
df["Date"] = pd.to_datetime(df["Date"])

# ======================
# SIDEBAR FILTER
# ======================
st.sidebar.header("Filters")

coffee_filter = st.sidebar.multiselect(
    "Coffee",
    options=sorted(df["coffee_name"].unique()),
    default=sorted(df["coffee_name"].unique())
)

weekday_filter = st.sidebar.multiselect(
    "Weekday",
    options=df.sort_values("Weekdaysort")["Weekday"].unique(),
    default=df.sort_values("Weekdaysort")["Weekday"].unique()
)

filtered_df = df[
    (df["coffee_name"].isin(coffee_filter)) &
    (df["Weekday"].isin(weekday_filter))
]

# ======================
# METRICS
# ======================
col1, col2, col3 = st.columns(3)

col1.metric("Total Revenue", f"${filtered_df['money'].sum():,.0f}")
col2.metric("Total Transactions", f"{len(filtered_df):,}")
col3.metric("Avg Ticket Size", f"${filtered_df['money'].mean():.2f}")


st.subheader("Key Business Insights ☕")

peak_hour = (
    filtered_df
    .groupby("hour_of_day")["money"]
    .sum()
    .idxmax()
)

top_coffee_name = (
    filtered_df
    .groupby("coffee_name")["money"]
    .sum()
    .idxmax()
)

top_payment = (
    filtered_df
    .groupby("cash_type")["money"]
    .sum()
    .idxmax()
)

st.markdown(
    f"""
    - ⏰ **Peak revenue window:** Around **{peak_hour}:00**, informing staffing levels and targeted offers.
    - ☕ **Highest-grossing product:** **{top_coffee_name}**, a priority for feature placement, bundling, and margin optimization.
    - 💳 **Dominant payment channel:** **{top_payment}**, guiding checkout experience design and commercial negotiations.
    """
)

# ======================
# TIME ANALYTICS
# ======================
st.subheader("Sales by Time")

col1, col2 = st.columns(2)

with col1:
    st.caption("Revenue by Hour of Day")
    hour_sales = (
        filtered_df
        .groupby("hour_of_day")["money"]
        .sum()
        .reset_index()
    )
    hour_chart = (
        alt.Chart(hour_sales)
        .mark_line(point=True, color=PRIMARY_COFFEE_COLOR)
        .encode(
            x=alt.X("hour_of_day:O", title="Hour of Day"),
            y=alt.Y("money:Q", title="Revenue"),
            tooltip=["hour_of_day:O", "money:Q"],
        )
        .properties(height=300)
    )
    st.altair_chart(hour_chart, use_container_width=True)

with col2:
    st.caption("Revenue by Weekday")
    weekday_sales = (
        filtered_df
        .groupby(["Weekday", "Weekdaysort"])["money"]
        .sum()
        .reset_index()
        .sort_values("Weekdaysort")
    )
    weekday_chart = (
        alt.Chart(weekday_sales)
        .mark_bar(color=PRIMARY_COFFEE_COLOR)
        .encode(
            x=alt.X(
                "Weekday:N",
                sort=alt.SortField("Weekdaysort", order="ascending"),
                title="Weekday",
            ),
            y=alt.Y("money:Q", title="Revenue"),
            tooltip=["Weekday:N", "money:Q"],
        )
        .properties(height=300)
    )
    st.altair_chart(weekday_chart, use_container_width=True)

# ======================
# PRODUCT PERFORMANCE
# ======================
st.subheader("Product Performance")

top_coffee = (
    filtered_df
    .groupby("coffee_name")["money"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

top_coffee_chart = (
    alt.Chart(top_coffee)
    .mark_bar()
    .encode(
        x=alt.X("money:Q", title="Revenue"),
        y=alt.Y("coffee_name:N", sort="-x", title="Coffee"),
        color=alt.Color(
            "coffee_name:N",
            scale=alt.Scale(range=COFFEE_COLORS),
            legend=None,
        ),
        tooltip=["coffee_name:N", "money:Q"],
    )
    .properties(height=400)
)

st.altair_chart(top_coffee_chart, use_container_width=True)

# ======================
# PAYMENT METHOD
# ======================
st.subheader("Payment Method")

payment_sales = (
    filtered_df
    .groupby("cash_type")["money"]
    .sum()
    .reset_index()
)

payment_chart = (
    alt.Chart(payment_sales)
    .mark_bar()
    .encode(
        x=alt.X("cash_type:N", title="Payment Method"),
        y=alt.Y("money:Q", title="Revenue"),
        color=alt.Color(
            "cash_type:N",
            scale=alt.Scale(range=COFFEE_COLORS),
            legend=None,
        ),
        tooltip=["cash_type:N", "money:Q"],
    )
    .properties(height=300)
)

st.altair_chart(payment_chart, use_container_width=True)

# ======================
# RAW DATA
# ======================
with st.expander("View raw data"):
    st.dataframe(filtered_df.head(200))
