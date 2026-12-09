WITH snapshot AS (
    SELECT *,
        CASE WHEN delivered_on <= :as_of THEN delivered_on END AS observed_delivery,
        CASE WHEN delivered_on <= :as_of THEN units_delivered END AS observed_units
    FROM orders
    WHERE promised_on <= :as_of
),
classified AS (
    SELECT warehouse, carrier,
        CASE
            WHEN observed_delivery IS NULL THEN 'undelivered'
            WHEN observed_delivery > promised_on AND observed_units < units_ordered
                THEN 'late_and_short'
            WHEN observed_delivery > promised_on THEN 'late'
            WHEN observed_units < units_ordered THEN 'short'
            ELSE 'otif'
        END AS status
    FROM snapshot
),
groups AS (
    SELECT 'Network' AS segment, 'All orders' AS name, status FROM classified
    UNION ALL
    SELECT 'Warehouse', warehouse, status FROM classified
    UNION ALL
    SELECT 'Carrier', carrier, status FROM classified
)
SELECT
    segment,
    name,
    COUNT(*) AS due_orders,
    SUM(status = 'otif') AS otif_orders,
    ROUND(100.0 * SUM(status = 'otif') / COUNT(*), 1) AS otif_pct,
    SUM(status = 'late') AS late_only,
    SUM(status = 'short') AS short_only,
    SUM(status = 'late_and_short') AS late_and_short,
    SUM(status = 'undelivered') AS undelivered
FROM groups
GROUP BY segment, name
ORDER BY CASE segment WHEN 'Network' THEN 0 WHEN 'Warehouse' THEN 1 ELSE 2 END,
    otif_pct, name;
