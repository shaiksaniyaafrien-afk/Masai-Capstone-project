-- Question: Which reliable Period 2 stores (>= 20 orders) have a cancellation rate
-- above the overall Period 2 cluster rate?
-- Plan: Use CTEs for (1) cluster_p2 across ALL Period 2 orders and (2) store_p2
-- filtered to stores with >= 20 Period 2 orders, displaying cluster rate beside each store.
-- Check: Store counts reconcile with sql/02_by_store.sql Period 2 reliable stores.

WITH cluster_p2 AS (
    SELECT
        COUNT(*) AS cluster_orders,
        SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cluster_cancelled,
        ROUND(SUM(CASE WHEN status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS cluster_rate_pct
    FROM orders
    WHERE order_date BETWEEN '2026-10-01' AND '2026-11-30'
),
store_p2 AS (
    SELECT
        s.store_code,
        s.store_name,
        s.store_type,
        s.city,
        COUNT(*) AS orders,
        SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
        ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS store_rate_pct
    FROM orders o
    JOIN stores s ON s.store_code = o.store_code
    WHERE o.order_date BETWEEN '2026-10-01' AND '2026-11-30'
    GROUP BY s.store_code, s.store_name, s.store_type, s.city
    HAVING COUNT(*) >= 20
)
SELECT
    sp.store_code,
    sp.store_name,
    sp.store_type,
    sp.city,
    sp.orders,
    sp.cancelled,
    sp.store_rate_pct,
    cp.cluster_rate_pct,
    ROUND(sp.store_rate_pct - cp.cluster_rate_pct, 1) AS diff_vs_cluster_pts,
    CASE
        WHEN sp.store_rate_pct > cp.cluster_rate_pct THEN 'Above cluster rate'
        WHEN sp.store_rate_pct < cp.cluster_rate_pct THEN 'Below cluster rate'
        ELSE 'Equal to cluster rate'
    END AS comparison
FROM store_p2 sp
CROSS JOIN cluster_p2 cp
ORDER BY sp.store_rate_pct DESC, sp.store_code;
