-- Q03: Share of delivered orders placed at night since launch.
SELECT
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (WHERE order_period = 'night') AS night_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE order_period = 'night')
        / NULLIF(COUNT(*), 0), 2
    ) AS night_order_share_pct
FROM orders_clean
WHERE since_launch;
