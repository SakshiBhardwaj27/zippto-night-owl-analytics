-- Q04: Average order value uses gross GMV, not net GMV.
SELECT
    order_period,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(gmv), 2) AS average_order_value_inr
FROM orders_clean
WHERE since_launch
GROUP BY order_period
ORDER BY order_period DESC;
