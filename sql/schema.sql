CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    warehouse TEXT NOT NULL,
    carrier TEXT NOT NULL,
    ordered_on TEXT NOT NULL,
    promised_on TEXT NOT NULL CHECK (promised_on >= ordered_on),
    units_ordered INTEGER NOT NULL CHECK (units_ordered > 0),
    delivered_on TEXT CHECK (delivered_on >= ordered_on),
    units_delivered INTEGER,
    CHECK (
        (delivered_on IS NULL AND units_delivered IS NULL)
        OR (
            delivered_on IS NOT NULL AND units_delivered IS NOT NULL
            AND units_delivered BETWEEN 1 AND units_ordered
        )
    )
);
