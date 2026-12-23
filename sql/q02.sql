-- Q02: Rank cities by post-launch net GMV.
WITH city_gmv AS (
    SELECT
        city,
        SUM(gmv) AS gross_gmv,
        SUM(refund_amount) AS refunded_gmv,
        SUM(gmv) - SUM(refund_amount) AS net_gmv
    FROM orders_clean
    WHERE since_launch
    GROUP BY city
)
SELECT
    DENSE_RANK() OVER (ORDER BY net_gmv DESC) AS city_rank,
    city,
    ROUND(gross_gmv, 2) AS gross_gmv_inr,
    ROUND(refunded_gmv, 2) AS refunded_gmv_inr,
    ROUND(net_gmv, 2) AS net_gmv_inr
FROM city_gmv
ORDER BY city_rank, city;
