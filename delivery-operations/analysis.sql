-- One row per order month and region. Keep additive measures so the
-- dashboard can recompute weighted rates after filtering.
SELECT
    substr(order_date, 1, 7) AS month,
    region AS segment,
    COUNT(*) AS orders,
    SUM(CASE WHEN status = 'On time' THEN 1 ELSE 0 END) AS on_time,
    SUM(CASE WHEN status = 'Late' THEN 1 ELSE 0 END) AS late,
    SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled,
    COALESCE(SUM(transit_days), 0) AS transit_days
FROM deliveries
GROUP BY month, region
ORDER BY month, region;
