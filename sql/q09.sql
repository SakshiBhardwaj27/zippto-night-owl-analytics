-- Q09: Refunded GMV as a percentage of gross GMV.
SELECT
    order_period,
    ROUND(SUM(gmv), 2) AS gross_gmv_inr,
    ROUND(SUM(refund_amount), 2) AS refunded_gmv_inr,
    ROUND(100.0 * SUM(refund_amount) / NULLIF(SUM(gmv), 0), 2)
        AS refund_rate_pct
FROM orders_clean
WHERE since_launch
GROUP BY order_period
ORDER BY order_period DESC;
