-- Question: What is each store's order count, cancelled count, and cancellation rate
-- in Period 1 and Period 2, separating reliable stores (>= 20 orders) from small/zero stores?
-- Plan: Cross-join stores with a 2-row period list so zero-order store-periods appear,
-- LEFT JOIN orders, classify reliability using the 20-order rule, and rank only reliable rows.
-- Check: Sum across all 18 store-period rows matches period and overall clean totals.

WITH periods(period, start_date, end_date) AS (
    VALUES
        ('Period 1 (Aug-Sep 2026)', '2026-08-01', '2026-09-30'),
        ('Period 2 (Oct-Nov 2026)', '2026-10-01', '2026-11-30')
),
store_period AS (
    SELECT
        p.period,
        s.store_code,
        s.store_name,
        s.store_type,
        s.city,
        s.opened_date,
        COUNT(o.order_id) AS orders,
        SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
        CASE
            WHEN COUNT(o.order_id) = 0 THEN NULL
            ELSE ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(o.order_id), 1)
        END AS rate_pct,
        CASE
            WHEN COUNT(o.order_id) >= 20 THEN 'Reliable (>=20)'
            WHEN COUNT(o.order_id) = 0 THEN 'No orders'
            ELSE 'Below line (<20)'
        END AS reliability_group
    FROM stores s
    CROSS JOIN periods p
    LEFT JOIN orders o
        ON o.store_code = s.store_code
       AND o.order_date BETWEEN p.start_date AND p.end_date
    GROUP BY p.period, s.store_code, s.store_name, s.store_type, s.city, s.opened_date
)
SELECT
    period,
    reliability_group,
    store_code,
    store_name,
    store_type,
    city,
    orders,
    cancelled,
    rate_pct,
    CASE
        WHEN reliability_group = 'Reliable (>=20)'
        THEN RANK() OVER (PARTITION BY period, reliability_group ORDER BY rate_pct DESC, orders DESC)
        ELSE NULL
    END AS rank_in_period
FROM store_period
ORDER BY
    period,
    CASE reliability_group
        WHEN 'Reliable (>=20)' THEN 1
        WHEN 'Below line (<20)' THEN 2
        ELSE 3
    END,
    rate_pct DESC,
    store_code;
