CREATE TABLE sales (
    order_id INTEGER PRIMARY KEY,
    order_date TEXT NOT NULL CHECK (date(order_date) IS NOT NULL),
    category TEXT NOT NULL,
    channel TEXT NOT NULL,
    gross_cents INTEGER NOT NULL CHECK (gross_cents >= 0),
    discount_cents INTEGER NOT NULL CHECK (discount_cents BETWEEN 0 AND gross_cents),
    refund_cents INTEGER NOT NULL CHECK (refund_cents BETWEEN 0 AND gross_cents - discount_cents)
);

CREATE TABLE targets (
    month TEXT NOT NULL CHECK (date(month || '-01') IS NOT NULL),
    category TEXT NOT NULL,
    channel TEXT NOT NULL,
    target_cents INTEGER NOT NULL CHECK (target_cents >= 0),
    PRIMARY KEY (month, category, channel)
);
