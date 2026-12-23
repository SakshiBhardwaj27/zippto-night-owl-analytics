# Zippto Night Owl — Business question answer table

## Analytical basis

All monetary values are INR. All order-level questions use cleaned delivered orders. Post-launch means at or after 28 September 2026, 00:00 IST through the study end on 22 November. Night is 00:00 inclusive to 04:00 exclusive. Q1 uses all 16 weeks; Q10 and Q11 use raw transactions. Linked refund amounts are attributed to the original delivered order.

The revenue definition follows the supplied cost sheet (22% × (GMV − discount) + delivery fee); refunds are not separately subtracted in that specific revenue formula. Complete store-night costs are included independently of order volume. This is contribution margin on supplied costs, not full accounting profit.

## Answers

| Q | Question | Answer | Query |
|---|---|---|---|
| 1 | How many delivered orders are there after cleaning (all 16 weeks)? | 316,981 delivered orders. | [q01.sql](../sql/q01.sql) |
| 2 | What is the net GMV by city since launch, ranked? | Bengaluru ₹32,123,771.74; Mumbai ₹29,164,027.49; Gurugram ₹17,017,372.66; Hyderabad ₹16,815,852.52, ranked in that order. | [q02.sql](../sql/q02.sql) |
| 3 | What share of orders since launch are night orders (%)? | 29,343 of 173,726 orders (16.89%). | [q03.sql](../sql/q03.sql) |
| 4 | What is average order value (GMV) for night and day since launch? | Night ₹475.08; day ₹575.30. | [q04.sql](../sql/q04.sql) |
| 5 | What is on-time percentage for night and day since launch? | Night 80.31%; day 66.58%. | [q05.sql](../sql/q05.sql) |
| 6 | What is contribution margin per order for night and day since launch? | Night −₹21.52; day +₹97.17 per order. | [q06.sql](../sql/q06.sql) |
| 7 | Which city has the most negative contribution margin per night order? | Hyderabad: −₹52.14 per night order. | [q07.sql](../sql/q07.sql) |
| 8 | Of customers with at least one night order since launch, what percentage placed two or more? | 7,687 of 8,968 night customers (85.72%). | [q08.sql](../sql/q08.sql) |
| 9 | What is refunded GMV as a percentage of GMV for night and day since launch? | Night 2.72%; day 1.81%. | [q09.sql](../sql/q09.sql) |
| 10 | How many duplicate order rows were removed? | 3,702 redundant transaction rows. | [q10.sql](../sql/q10.sql) |
| 11 | How many raw rows have timestamps stamped in UTC? | 102,224 raw UTC-stamped rows. | [q11.sql](../sql/q11.sql) |
| 12 | How many night orders per assigned user were placed by the free-delivery and control groups, and what is the percentage lift? | Free delivery 0.746706 orders/user (15,754 orders / 21,098 users); control 0.650129 (13,589 / 20,902); lift +14.85%. | [q12.sql](../sql/q12.sql) |

## Reproducible queries and result tables

### Q01. How many delivered orders are there after cleaning (all 16 weeks)?

Counts all eligible delivered orders in the cleaned order-level table. No launch filter applies.

| delivered_orders |
| --- |
| 316,981 |

```sql
-- Q01: Cleaned delivered orders across all 16 weeks.
SELECT COUNT(*) AS delivered_orders
FROM orders_clean;
```

### Q02. What is the net GMV by city since launch, ranked?

Gross merchandise value and linked refund amounts are aggregated by canonical city after launch. Net GMV is ranked using DENSE_RANK on unrounded values.

| city_rank | city | gross_gmv_inr | refunded_gmv_inr | net_gmv_inr |
| --- | --- | --- | --- | --- |
| 1 | Bengaluru | 32,768,928.70 | 645,156.96 | 32,123,771.74 |
| 2 | Mumbai | 29,750,190.00 | 586,162.51 | 29,164,027.49 |
| 3 | Gurugram | 17,351,666.92 | 334,294.26 | 17,017,372.66 |
| 4 | Hyderabad | 17,133,019.82 | 317,167.30 | 16,815,852.52 |

```sql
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
```

### Q03. What share of orders since launch are night orders (%)?

The numerator is the post-launch delivered night order count; the denominator is all post-launch delivered orders.

| total_orders | night_orders | night_order_share_pct |
| --- | --- | --- |
| 173,726 | 29,343 | 16.89% |

```sql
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
```

### Q04. What is average order value (GMV) for night and day since launch?

Average gross GMV is calculated for each period. Refunds and discounts are not deducted because the requested definition is gross GMV.

| order_period | delivered_orders | average_order_value_inr |
| --- | --- | --- |
| night | 29,343 | 475.08 |
| day | 144,383 | 575.30 |

```sql
-- Q04: Average order value uses gross GMV, not net GMV.
SELECT
    order_period,
    COUNT(*) AS delivered_orders,
    ROUND(AVG(gmv), 2) AS average_order_value_inr
FROM orders_clean
WHERE since_launch
GROUP BY order_period
ORDER BY order_period DESC;
```

### Q05. What is on-time percentage for night and day since launch?

An order is on time when delivered_minutes is less than or equal to promised_minutes. The rate uses all eligible delivered orders in each period.

| order_period | delivered_orders | on_time_orders | on_time_pct |
| --- | --- | --- | --- |
| night | 29,343 | 23,566 | 80.31% |
| day | 144,383 | 96,136 | 66.58% |

```sql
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
```

### Q06. What is contribution margin per order for night and day since launch?

Net revenue follows the supplied cost sheet: gross margin rate × (GMV − discount) + delivery fee. Rider and packaging costs are deducted per order; fixed night store costs are aggregated independently from the full calendar. Only the night period bears these store costs. Refunds are reported separately and are not additionally deducted from the explicit cost-sheet revenue formula. This measures the specified contribution margin, not full accounting profit.

| order_period | delivered_orders | net_revenue_inr | rider_cost_inr | packaging_cost_inr | night_store_cost_inr | total_contribution_margin_inr | contribution_margin_per_order_inr |
| --- | --- | --- | --- | --- | --- | --- | --- |
| night | 29,343 | 3,336,581.57 | 1,701,894.00 | 205,401.00 | 2,060,800.00 | -631,513.43 | -21.52 |
| day | 144,383 | 20,067,264.76 | 5,026,270.00 | 1,010,681.00 | 0.00 | 14,030,313.76 | 97.17 |

```sql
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
```

### Q07. Which city has the most negative contribution margin per night order?

Night variable contribution and fixed operating cost are aggregated independently by city. The fixed-cost calendar remains the base, so costs are retained even in a city with no night orders; the per-order metric is undefined if its denominator is zero. The table is ranked from lowest to highest margin per night order.

| city | night_orders | night_store_cost_inr | total_contribution_margin_inr | contribution_margin_per_night_order_inr |
| --- | --- | --- | --- | --- |
| Hyderabad | 5,061 | 515,200.00 | -263,896.17 | -52.14 |
| Gurugram | 5,239 | 515,200.00 | -265,379.95 | -50.65 |
| Mumbai | 8,973 | 515,200.00 | -84,421.58 | -9.41 |
| Bengaluru | 10,070 | 515,200.00 | -17,815.72 | -1.77 |

```sql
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
```

### Q08. Of customers with at least one night order since launch, what percentage placed two or more?

Customer-level night order counts are grouped first. The repeat rate counts customers with at least two night orders divided by customers with at least one. This is a repeat-purchase measure, not proof of durable habit formation.

| night_customers | repeat_night_customers | night_repeat_rate_pct |
| --- | --- | --- |
| 8,968 | 7,687 | 85.72% |

```sql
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
```

### Q09. What is refunded GMV as a percentage of GMV for night and day since launch?

Refund amounts are attributed to the original delivered order. The numerator is total refunded GMV, not the number of orders with refunds; the denominator is total gross GMV.

| order_period | gross_gmv_inr | refunded_gmv_inr | refund_rate_pct |
| --- | --- | --- | --- |
| night | 13,940,154.26 | 378,998.28 | 2.72% |
| day | 83,063,651.18 | 1,503,782.75 | 1.81% |

```sql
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
```

### Q10. How many duplicate order rows were removed?

The raw event count minus distinct full transaction IDs gives the number of redundant rows. Phase 1 validated normalized business values before deduplication. The -R refund suffix preserves a separate transaction event.

| raw_rows | distinct_transaction_ids | duplicate_rows_removed |
| --- | --- | --- |
| 340,249 | 336,547 | 3,702 |

```sql
-- Q10: Redundant rows removed across the full raw transaction population.
-- Full IDs distinguish refund events (-R) from original purchase events.
SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS distinct_transaction_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM orders_raw;
```

### Q11. How many raw rows have timestamps stamped in UTC?

The original Z suffix denotes UTC. Counts are taken from the untouched source table before timestamp conversion and deduplication.

| raw_utc_rows |
| --- |
| 102,224 |

```sql
-- Q11: UTC-stamped raw rows; count before deduplication or conversion.
SELECT COUNT(*) AS raw_utc_rows
FROM orders_raw
WHERE ends_with(created_at, 'Z');
```

### Q12. How many night orders per assigned user were placed by the free-delivery and control groups, and what is the percentage lift?

The pre-aggregated night order count is left-joined to all 42,000 assigned users. Users with no night orders contribute zero. The treatment and control rates are calculated using their own assigned-user denominators. Lift is computed from unrounded rates; statistical significance is not inferred from the lift alone.

| free_delivery_users | free_delivery_night_orders | free_delivery_night_orders_per_user | control_users | control_night_orders | control_night_orders_per_user | lift_pct |
| --- | --- | --- | --- | --- | --- | --- |
| 21,098 | 15,754 | 0.746706 | 20,902 | 13,589 | 0.650129 | 14.85% |

```sql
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
```

## Reconciliation

All 12 queries were executed on the Phase 1 database. Post-launch volume, city-level night margin, fixed cost, raw data-quality counts and experiment totals reconcile across queries. Independent Pandas checks also reproduced all 12 outputs.
