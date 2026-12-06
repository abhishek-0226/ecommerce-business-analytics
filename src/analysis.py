from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

orders = pd.read_csv(DATA / "orders.csv", parse_dates=["order_date"])
items = pd.read_csv(DATA / "order_items.csv")

# Build product-level realized sales and estimated gross profit.
delivered = orders.loc[orders.order_status.eq("Delivered")].copy()
delivered_items = items.merge(delivered[["order_id", "discount_amount", "subtotal"]], on="order_id", how="inner")
delivered_items["gross_sales"] = delivered_items.quantity * delivered_items.unit_price
delivered_items["allocated_discount"] = (
    delivered_items.discount_amount *
    delivered_items.gross_sales /
    delivered_items.groupby("order_id").gross_sales.transform("sum")
)
delivered_items["net_sales"] = delivered_items.gross_sales - delivered_items.allocated_discount
delivered_items["estimated_cost"] = delivered_items.quantity * delivered_items.unit_cost
delivered_items["gross_profit"] = delivered_items.net_sales - delivered_items.estimated_cost

net_revenue = delivered.order_value.sum()
order_count = delivered.order_id.nunique()
aov = net_revenue / order_count if order_count else 0
gross_profit = delivered_items.gross_profit.sum()
gross_margin = gross_profit / delivered_items.net_sales.sum() if delivered_items.net_sales.sum() else 0
customer_orders = delivered.groupby("customer_id").order_id.nunique()
repeat_rate = (customer_orders.gt(1).mean() if len(customer_orders) else 0)
cancellation_rate = orders.order_status.eq("Cancelled").mean()
return_rate = orders.order_status.eq("Returned").mean()

kpis = pd.DataFrame([
    ["Net revenue", net_revenue],
    ["Delivered orders", order_count],
    ["Average order value", aov],
    ["Estimated gross profit", gross_profit],
    ["Gross margin", gross_margin],
    ["Repeat customer rate", repeat_rate],
    ["Cancellation rate", cancellation_rate],
    ["Return rate", return_rate],
], columns=["KPI", "Value"])
kpis.to_csv(REPORTS / "kpi_summary.csv", index=False)

monthly = delivered.assign(month=delivered.order_date.dt.to_period("M").astype(str)).groupby("month").agg(
    revenue=("order_value","sum"), orders=("order_id","nunique")
).reset_index()
monthly["aov"] = monthly.revenue / monthly.orders
monthly.to_csv(REPORTS / "monthly_performance.csv", index=False)

category = delivered_items.groupby("category").agg(
    net_sales=("net_sales","sum"), gross_profit=("gross_profit","sum"), units=("quantity","sum")
).reset_index().sort_values("net_sales", ascending=False)
category["gross_margin"] = category.gross_profit / category.net_sales
category.to_csv(REPORTS / "category_performance.csv", index=False)

channel = delivered.groupby("acquisition_channel").agg(
    revenue=("order_value","sum"), orders=("order_id","nunique"), customers=("customer_id","nunique")
).reset_index()
channel["aov"] = channel.revenue / channel.orders
channel.to_csv(REPORTS / "channel_performance.csv", index=False)

region = delivered.groupby("region").agg(revenue=("order_value","sum"), orders=("order_id","nunique")).reset_index()
region.to_csv(REPORTS / "region_performance.csv", index=False)

# Persist source tables to SQLite for SQL exploration.
db_path = REPORTS / "ecommerce_analytics.db"
with sqlite3.connect(db_path) as conn:
    orders.to_sql("orders", conn, if_exists="replace", index=False)
    items.to_sql("order_items", conn, if_exists="replace", index=False)

# Save a monthly revenue chart.
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(monthly.month, monthly.revenue, marker="o")
ax.set_title("Monthly Net Revenue (Delivered Orders)")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (INR)")
ax.tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig(REPORTS / "monthly_revenue.png", dpi=150)
plt.close(fig)

print("Analysis complete. Outputs saved in reports/")
print(kpis.to_string(index=False))
