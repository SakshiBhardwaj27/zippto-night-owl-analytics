-- Q10: Redundant rows removed across the full raw transaction population.
-- Full IDs distinguish refund events (-R) from original purchase events.
SELECT
    COUNT(*) AS raw_rows,
    COUNT(DISTINCT order_id) AS distinct_transaction_ids,
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM orders_raw;
