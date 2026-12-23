-- Q05: On-time delivery percentage by day/night.
SELECT
    order_period,
    COUNT(*) AS delivered_orders,
    COUNT(*) FILTER (WHERE on_time) AS on_time_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE on_time) / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_pct
FROM orders_clean
WHERE since_launch
GROUP BY order_period
ORDER BY order_period DESC;
