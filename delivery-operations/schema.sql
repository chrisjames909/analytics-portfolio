CREATE TABLE deliveries (
    order_id INTEGER PRIMARY KEY,
    order_date TEXT NOT NULL CHECK (date(order_date) IS NOT NULL),
    region TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('On time', 'Late', 'Cancelled')),
    transit_days INTEGER,
    CHECK ((status = 'Cancelled' AND transit_days IS NULL) OR
           (status = 'On time' AND transit_days BETWEEN 1 AND 4 AND transit_days IS NOT NULL) OR
           (status = 'Late' AND transit_days > 4 AND transit_days IS NOT NULL))
);
