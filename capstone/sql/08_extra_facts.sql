-- Question: Extra facts required for FACTS.md (Step 3 of the working guide).
-- Covers:
--   1. Website orders per dark store (mean of reliable dark stores' own counts, each period)
--   2. Vijayawada Central (051) website orders vs other orders (each period)
--   3. Period 2 orders outside dark-store website
--   4. Period 2 value lost in dark-store website orders
--   5. Opening dates of the stores below the 20-order line (in Period 2 or overall)
--   6. Mean ratings per period over rated delivered orders
--   7. Cancelled orders with a delivery date
--   8. Scope line (date range, clean orders, stores, cities, customers, unregistered orders)

-- 1. Website orders per dark store (mean of reliable dark stores' own counts, each period)
WITH ds_reliable AS (
    SELECT
        CASE
            WHEN o.order_date BETWEEN '2026-08-01' AND '2026-09-30' THEN 'Period 1 (Aug-Sep 2026)'
            WHEN o.order_date BETWEEN '2026-10-01' AND '2026-11-30' THEN 'Period 2 (Oct-Nov 2026)'
        END AS period,
        s.store_code,
        COUNT(*) AS total_store_orders,
        SUM(CASE WHEN c.signup_channel = 'website' THEN 1 ELSE 0 END) AS website_orders
    FROM orders o
    JOIN stores s ON s.store_code = o.store_code
    LEFT JOIN customers c ON c.customer_id = o.customer_id
    WHERE s.store_type = 'Dark Store'
    GROUP BY period, s.store_code
    HAVING COUNT(*) >= 20
)
SELECT
    period,
    COUNT(*) AS reliable_dark_stores,
    SUM(website_orders) AS total_dark_store_website_orders,
    ROUND(AVG(website_orders), 2) AS mean_website_orders_per_dark_store
FROM ds_reliable
GROUP BY period
ORDER BY period;

-- 2. Vijayawada Central (051) website orders vs its other orders, each period
SELECT
    CASE
        WHEN o.order_date BETWEEN '2026-08-01' AND '2026-09-30' THEN 'Period 1 (Aug-Sep 2026)'
        WHEN o.order_date BETWEEN '2026-10-01' AND '2026-11-30' THEN 'Period 2 (Oct-Nov 2026)'
    END AS period,
    CASE
        WHEN c.signup_channel = 'website' THEN 'Website'
        ELSE 'Other (app/referral/unregistered)'
    END AS order_group,
    COUNT(*) AS orders,
    SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
    ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS rate_pct,
    SUM(CASE WHEN o.status = 'cancelled' THEN o.order_value ELSE 0 END) AS value_lost_inr
FROM orders o
LEFT JOIN customers c ON c.customer_id = o.customer_id
WHERE o.store_code = '051'
GROUP BY period, order_group
ORDER BY period, order_group DESC;

-- 3 & 4. Period 2 dark-store website vs outside dark-store website (counts & value lost)
SELECT
    CASE
        WHEN s.store_type = 'Dark Store' AND c.signup_channel = 'website' THEN 'Dark Store + Website'
        ELSE 'Outside Dark Store + Website'
    END AS segment,
    COUNT(*) AS orders,
    SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
    ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS rate_pct,
    SUM(CASE WHEN o.status = 'cancelled' THEN o.order_value ELSE 0 END) AS value_lost_inr
FROM orders o
JOIN stores s ON s.store_code = o.store_code
LEFT JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_date BETWEEN '2026-10-01' AND '2026-11-30'
GROUP BY segment
ORDER BY segment;

-- 5. Opening dates of the stores below the 20-order line (in Period 2)
SELECT
    s.store_code,
    s.store_name,
    s.store_type,
    s.city,
    s.opened_date,
    COUNT(o.order_id) AS p2_orders
FROM stores s
LEFT JOIN orders o
    ON o.store_code = s.store_code
   AND o.order_date BETWEEN '2026-10-01' AND '2026-11-30'
GROUP BY s.store_code, s.store_name, s.store_type, s.city, s.opened_date
HAVING COUNT(o.order_id) < 20
ORDER BY s.opened_date, s.store_code;

-- 6. Mean ratings per period over rated delivered orders
SELECT
    CASE
        WHEN order_date BETWEEN '2026-08-01' AND '2026-09-30' THEN 'Period 1 (Aug-Sep 2026)'
        WHEN order_date BETWEEN '2026-10-01' AND '2026-11-30' THEN 'Period 2 (Oct-Nov 2026)'
    END AS period,
    COUNT(*) AS rated_delivered_orders,
    ROUND(AVG(rating), 2) AS mean_rating
FROM orders
WHERE status = 'delivered'
  AND rating IS NOT NULL
GROUP BY period
ORDER BY period;

-- 7. Cancelled orders with a delivery date (data anomaly)
SELECT
    COUNT(*) AS cancelled_with_delivery_date,
    GROUP_CONCAT(order_id, ', ') AS affected_order_ids
FROM orders
WHERE status = 'cancelled'
  AND delivery_date IS NOT NULL;

-- 8. Scope line
SELECT
    MIN(order_date) AS min_order_date,
    MAX(order_date) AS max_order_date,
    COUNT(*) AS total_clean_orders,
    (SELECT COUNT(*) FROM stores) AS total_stores,
    (SELECT COUNT(DISTINCT city) FROM stores) AS total_cities,
    (SELECT COUNT(*) FROM customers) AS total_registered_customers,
    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS unregistered_orders
FROM orders;
