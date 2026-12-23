-- Q08: Repeat rate among customers with at least one post-launch night order.
WITH night_customers AS (
    SELECT customer_id, COUNT(*) AS night_order_count
    FROM orders_clean
    WHERE since_launch AND order_period = 'night'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    COUNT(*) FILTER (WHERE night_order_count >= 2) AS repeat_night_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE night_order_count >= 2)
        / NULLIF(COUNT(*), 0), 2
    ) AS night_repeat_rate_pct
FROM night_customers;
