-- E-commerce Business Analytics: SQLite-compatible SQL
-- Run after creating reports/ecommerce_analytics.db with: python src/analysis.py

-- 1. Monthly revenue and order volume (delivered orders only)
SELECT strftime('%Y-%m', order_date) AS month,
       ROUND(SUM(order_value), 2) AS revenue,
       COUNT(DISTINCT order_id) AS delivered_orders,
       ROUND(SUM(order_value) / COUNT(DISTINCT order_id), 2) AS aov
FROM orders
WHERE order_status = 'Delivered'
GROUP BY month
ORDER BY month;

-- 2. Revenue by region
SELECT region, ROUND(SUM(order_value), 2) AS revenue,
       COUNT(DISTINCT order_id) AS orders
FROM orders
WHERE order_status = 'Delivered'
GROUP BY region
ORDER BY revenue DESC;

-- 3. Acquisition channel performance
SELECT acquisition_channel,
       ROUND(SUM(order_value), 2) AS revenue,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(AVG(order_value), 2) AS average_order_value
FROM orders
WHERE order_status = 'Delivered'
GROUP BY acquisition_channel
ORDER BY revenue DESC;

-- 4. Product/category sales and estimated gross profit
WITH item_sales AS (
    SELECT oi.category,
           SUM(oi.quantity * oi.unit_price) AS gross_sales,
           SUM(oi.quantity * oi.unit_cost) AS estimated_cost,
           SUM(oi.quantity) AS units_sold
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'Delivered'
    GROUP BY oi.category
)
SELECT category, units_sold, ROUND(gross_sales,2) AS gross_sales,
       ROUND(gross_sales-estimated_cost,2) AS estimated_gross_profit,
       ROUND(100.0*(gross_sales-estimated_cost)/NULLIF(gross_sales,0),2) AS gross_margin_pct
FROM item_sales
ORDER BY gross_sales DESC;

-- 5. Repeat customer rate
WITH customer_frequency AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS delivered_orders
    FROM orders
    WHERE order_status = 'Delivered'
    GROUP BY customer_id
)
SELECT COUNT(*) AS active_customers,
       SUM(CASE WHEN delivered_orders > 1 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(100.0*SUM(CASE WHEN delivered_orders > 1 THEN 1 ELSE 0 END)/COUNT(*),2) AS repeat_customer_pct
FROM customer_frequency;

-- 6. Cancellation and return rates
SELECT
  ROUND(100.0*SUM(CASE WHEN order_status='Cancelled' THEN 1 ELSE 0 END)/COUNT(*),2) AS cancellation_pct,
  ROUND(100.0*SUM(CASE WHEN order_status='Returned' THEN 1 ELSE 0 END)/COUNT(*),2) AS return_pct
FROM orders;
