CREATE TABLE subscriptions (
    customer_id INTEGER PRIMARY KEY,
    observation_date TEXT NOT NULL CHECK (date(observation_date) IS NOT NULL),
    plan TEXT NOT NULL CHECK (plan IN ('Basic', 'Plus', 'Premium')),
    tenure_months INTEGER NOT NULL CHECK (tenure_months > 0),
    tickets_30d INTEGER NOT NULL CHECK (tickets_30d >= 0),
    usage_days_30d INTEGER NOT NULL CHECK (usage_days_30d BETWEEN 0 AND 30),
    monthly_fee_cents INTEGER NOT NULL CHECK (monthly_fee_cents > 0),
    churned_30d INTEGER NOT NULL CHECK (churned_30d IN (0, 1))
);
