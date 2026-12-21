-- Engagement and tickets come from the prior 30 days. Cancellation is
-- measured in the following 30 days, after the observation date.
WITH scored AS (
    SELECT
        substr(observation_date, 1, 7) AS month,
        plan AS segment,
        (CASE WHEN tenure_months <= 3 THEN 1 ELSE 0 END
         + CASE WHEN tickets_30d >= 2 THEN 1 ELSE 0 END
         + CASE WHEN usage_days_30d <= 5 THEN 1 ELSE 0 END) AS signal_count,
        monthly_fee_cents,
        churned_30d
    FROM subscriptions
)
SELECT
    month,
    segment,
    CASE WHEN signal_count >= 2 THEN 'High'
         WHEN signal_count = 1 THEN 'Medium'
         ELSE 'Low' END AS channel,
    COUNT(*) AS customers,
    SUM(churned_30d) AS churned,
    SUM(monthly_fee_cents) AS starting_mrr,
    SUM(monthly_fee_cents * churned_30d) AS churn_mrr
FROM scored
GROUP BY month, segment, channel
ORDER BY month, segment, channel;
