-- Q06: Contribution margin per order by day/night.
-- Revenue follows cost_sheet.json: 22% of (GMV - discount) + delivery fee.
-- Fixed operating cost is aggregated from the complete store-night calendar.
WITH period_costs AS (
    SELECT
        o.order_period,
        COUNT(*) AS delivered_orders,
        SUM((o.gmv - o.discount) * p.gross_margin_on_goods
            + o.delivery_fee) AS net_revenue,
        SUM(o.rider_cost_per_order) AS rider_cost,
        SUM(o.packaging_cost) AS packaging_cost
    FROM orders_clean AS o
    CROSS JOIN cost_parameters AS p
    WHERE o.since_launch
    GROUP BY o.order_period
),
fixed_cost AS (
    SELECT SUM(night_store_cost) AS total_fixed_night_cost
    FROM store_nights
),
period_margin AS (
    SELECT
        pc.*,
        CASE WHEN pc.order_period = 'night'
             THEN COALESCE(fc.total_fixed_night_cost, 0)
             ELSE 0 END AS night_store_cost
    FROM period_costs AS pc
    CROSS JOIN fixed_cost AS fc
)
SELECT
    order_period,
    delivered_orders,
    ROUND(net_revenue, 2) AS net_revenue_inr,
    ROUND(rider_cost, 2) AS rider_cost_inr,
    ROUND(packaging_cost, 2) AS packaging_cost_inr,
    ROUND(night_store_cost, 2) AS night_store_cost_inr,
    ROUND(net_revenue - rider_cost - packaging_cost - night_store_cost, 2)
        AS total_contribution_margin_inr,
    ROUND((net_revenue - rider_cost - packaging_cost - night_store_cost)
          / NULLIF(delivered_orders, 0), 2) AS contribution_margin_per_order_inr
FROM period_margin
ORDER BY order_period DESC;
