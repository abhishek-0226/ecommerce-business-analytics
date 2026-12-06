from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
orders = pd.read_csv(ROOT / "data" / "orders.csv", parse_dates=["order_date"])
items = pd.read_csv(ROOT / "data" / "order_items.csv")

st.set_page_config(page_title="E-commerce Business Analytics", layout="wide")
st.title("E-commerce Business Analytics Dashboard")
st.caption("Synthetic portfolio dataset | INR | Delivered orders used for realized sales")

min_date, max_date = orders.order_date.min().date(), orders.order_date.max().date()
with st.sidebar:
    st.header("Filters")
    date_range = st.date_input("Order date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    regions = ["All"] + sorted(orders.region.unique().tolist())
    selected_region = st.selectbox("Region", regions)
    categories = ["All"] + sorted(items.category.unique().tolist())
    selected_category = st.selectbox("Category", categories)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start, end = pd.Timestamp(min_date), pd.Timestamp(max_date)

filtered = orders[(orders.order_date >= start) & (orders.order_date <= end)]
if selected_region != "All":
    filtered = filtered[filtered.region == selected_region]
delivered = filtered[filtered.order_status == "Delivered"]
filtered_items = items[items.order_id.isin(delivered.order_id)]
if selected_category != "All":
    filtered_items = filtered_items[filtered_items.category == selected_category]
    valid_ids = filtered_items.order_id.unique()
    delivered = delivered[delivered.order_id.isin(valid_ids)]

revenue = delivered.order_value.sum()
count = delivered.order_id.nunique()
aov = revenue / count if count else 0
item_cost = (filtered_items.quantity * filtered_items.unit_cost).sum()
# This simplified dashboard gross profit subtracts item costs; discount is reflected in order_value.
profit = revenue - item_cost

c1,c2,c3,c4 = st.columns(4)
c1.metric("Net revenue", f"₹{revenue:,.0f}")
c2.metric("Delivered orders", f"{count:,}")
c3.metric("Average order value", f"₹{aov:,.0f}")
c4.metric("Estimated gross profit", f"₹{profit:,.0f}")

left,right = st.columns(2)
with left:
    st.subheader("Revenue by acquisition channel")
    if not delivered.empty:
        ch = delivered.groupby("acquisition_channel").order_value.sum().sort_values(ascending=False)
        st.bar_chart(ch)
with right:
    st.subheader("Order status mix")
    status_counts = filtered.order_status.value_counts()
    st.bar_chart(status_counts)

st.subheader("Category performance")
if not filtered_items.empty:
    cat = filtered_items.assign(sales=filtered_items.quantity*filtered_items.unit_price).groupby("category").agg(
        gross_sales=("sales","sum"), units=("quantity","sum")
    ).sort_values("gross_sales",ascending=False)
    st.dataframe(cat, use_container_width=True)

st.subheader("Regional performance")
st.dataframe(delivered.groupby("region").agg(revenue=("order_value","sum"),orders=("order_id","nunique")).sort_values("revenue",ascending=False), use_container_width=True)

st.info("Interpretation note: when a category filter is selected, the order-level revenue KPI includes only orders containing that category. The dashboard's category table shows item gross sales before discount allocation.")
