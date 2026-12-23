-- Q07: City with lowest contribution margin per night order.
-- Aggregate orders and fixed costs separately by city before joining.
WITH city_variable AS (
    SELECT
        o.city,
        COUNT(*) AS night_orders,
        SUM((o.gmv - o.discount) * p.gross_margin_on_goods
            + o.delivery_fee - o.rider_cost_per_order
            - o.packaging_cost) AS margin_before_store_cost
    FROM orders_clean AS o
    CROSS JOIN cost_parameters AS p
    WHERE o.since_launch AND o.order_period = 'night'
    GROUP BY o.city
),
city_fixed AS (
    SELECT city, SUM(night_store_cost) AS night_store_cost
    FROM store_nights
    GROUP BY city
),
city_margin AS (
    SELECT
        f.city,
        COALESCE(v.night_orders, 0) AS night_orders,
        f.night_store_cost,
        COALESCE(v.margin_before_store_cost, 0) - f.night_store_cost
            AS total_contribution_margin
    FROM city_fixed AS f
    LEFT JOIN city_variable AS v ON f.city = v.city
)
SELECT
    city,
    night_orders,
    ROUND(night_store_cost, 2) AS night_store_cost_inr,
    ROUND(total_contribution_margin, 2) AS total_contribution_margin_inr,
    ROUND(total_contribution_margin / NULLIF(night_orders, 0), 2)
        AS contribution_margin_per_night_order_inr
FROM city_margin
ORDER BY total_contribution_margin / NULLIF(night_orders, 0) ASC NULLS LAST,
         city;
