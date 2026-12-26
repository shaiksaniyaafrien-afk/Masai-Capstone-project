-- Question: How many registered customers have never placed a clean order?
-- Plan: Show the classic NOT IN trap FIRST (returns 0 because orders.customer_id
-- contains NULL for unregistered buyers, making SQL three-valued logic evaluate
-- every comparison as UNKNOWN). Then show the corrected NOT EXISTS count.
-- Check: customers_with_orders + never_ordered_corrected = 420.

-- 1. WRONG (NOT IN trap with NULL customer_id in orders):
SELECT
    'NOT IN (trapped by NULL)' AS method,
    COUNT(*) AS never_ordered_count
FROM customers
WHERE customer_id NOT IN (SELECT customer_id FROM orders);

-- 2. CORRECTED (NOT EXISTS ignores NULL rows in orders):
SELECT
    'NOT EXISTS (corrected)' AS method,
    COUNT(*) AS never_ordered_count
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
);

-- Verification: active + never ordered = 420 total registered customers
SELECT
    (SELECT COUNT(*) FROM customers) AS total_customers,
    (SELECT COUNT(DISTINCT customer_id) FROM orders WHERE customer_id IS NOT NULL) AS customers_with_orders,
    (SELECT COUNT(*) FROM customers c WHERE NOT EXISTS (
        SELECT 1 FROM orders o WHERE o.customer_id = c.customer_id
    )) AS never_ordered_corrected;
