-- Revenue by region for the dashboard
SELECT c.region, SUM(o.total_cents) / 100.0 AS revenue
FROM orders o
JOIN order_lines l ON l.order_id = o.order_id
JOIN customers c ON c.customer_id = o.customer_id
GROUP BY c.region;
