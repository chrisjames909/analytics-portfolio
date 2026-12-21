-- Aggregate actuals to the budget grain before joining. The union of keys
-- retains planned segments without sales and unplanned segments with sales.
WITH actual AS (
    SELECT
        substr(order_date, 1, 7) AS month,
        category,
        channel,
        COUNT(*) AS orders,
        SUM(gross_cents) AS gross,
        SUM(discount_cents) AS discounts,
        SUM(refund_cents) AS refunds
    FROM sales
    GROUP BY month, category, channel
),
reporting_keys AS (
    SELECT month, category, channel FROM actual
    UNION
    SELECT month, category, channel FROM targets
)
SELECT
    keys.month,
    keys.category AS segment,
    keys.channel,
    COALESCE(actual.orders, 0) AS orders,
    COALESCE(actual.gross, 0) AS gross,
    COALESCE(actual.discounts, 0) AS discounts,
    COALESCE(actual.refunds, 0) AS refunds,
    COALESCE(actual.gross - actual.discounts - actual.refunds, 0) AS net,
    COALESCE(targets.target_cents, 0) AS target
FROM reporting_keys AS keys
LEFT JOIN actual USING (month, category, channel)
LEFT JOIN targets USING (month, category, channel)
ORDER BY keys.month, keys.category, keys.channel;
