-- Q12: Night orders per assigned user and treatment lift.
-- The assignment table is the base; users with no night orders count as zero.
WITH customer_night_orders AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM orders_clean
    WHERE since_launch AND order_period = 'night'
    GROUP BY customer_id
),
group_rates AS (
    SELECT
        a.experiment_group,
        COUNT(*) AS assigned_users,
        CAST(SUM(COALESCE(n.night_orders, 0)) AS BIGINT) AS total_night_orders,
        SUM(COALESCE(n.night_orders, 0)) * 1.0 / NULLIF(COUNT(*), 0)
            AS night_orders_per_user
    FROM experiment_assignment AS a
    LEFT JOIN customer_night_orders AS n ON a.customer_id = n.customer_id
    GROUP BY a.experiment_group
),
experiment_summary AS (
    SELECT
        MAX(assigned_users) FILTER (WHERE experiment_group = 'free_delivery')
            AS free_delivery_users,
        MAX(total_night_orders) FILTER (WHERE experiment_group = 'free_delivery')
            AS free_delivery_night_orders,
        MAX(night_orders_per_user) FILTER (WHERE experiment_group = 'free_delivery')
            AS free_delivery_rate,
        MAX(assigned_users) FILTER (WHERE experiment_group = 'control')
            AS control_users,
        MAX(total_night_orders) FILTER (WHERE experiment_group = 'control')
            AS control_night_orders,
        MAX(night_orders_per_user) FILTER (WHERE experiment_group = 'control')
            AS control_rate
    FROM group_rates
)
SELECT
    free_delivery_users,
    free_delivery_night_orders,
    ROUND(free_delivery_rate, 6) AS free_delivery_night_orders_per_user,
    control_users,
    control_night_orders,
    ROUND(control_rate, 6) AS control_night_orders_per_user,
    ROUND(100.0 * (free_delivery_rate - control_rate) / NULLIF(control_rate, 0), 2)
        AS lift_pct
FROM experiment_summary;
