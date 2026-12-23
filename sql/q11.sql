-- Q11: UTC-stamped raw rows; count before deduplication or conversion.
SELECT COUNT(*) AS raw_utc_rows
FROM orders_raw
WHERE ends_with(created_at, 'Z');
