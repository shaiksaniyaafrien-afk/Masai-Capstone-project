-- Question: Which registered customers spend above the average delivered spend?
-- Definition: Delivered spend per registered customer, over all clean orders,
-- averaged over registered customers with at least one delivered order.
-- Plan: Use a table subquery to compute each registered customer's delivered spend,
-- compare each row against the mean of that subquery (rounded to 2 decimals).
-- Check: Summary row count of delivered customers and total delivered spend (excl. unregistered).

-- 1. Summary metrics: average delivered spend and count of customers above it
SELECT
    ROUND(AVG(cust.delivered_spend), 2) AS avg_delivered_spend_inr,
    COUNT(*) AS customers_with_delivered_orders,
    SUM(CASE WHEN cust.delivered_spend > avg_tbl.avg_spend THEN 1 ELSE 0 END) AS customers_above_average,
    SUM(cust.delivered_spend) AS registered_delivered_revenue_inr
FROM (
    SELECT
        customer_id,
        SUM(order_value) AS delivered_spend
    FROM orders
    WHERE status = 'delivered'
      AND customer_id IS NOT NULL
    GROUP BY customer_id
) AS cust
CROSS JOIN (
    SELECT AVG(delivered_spend) AS avg_spend
    FROM (
        SELECT
            customer_id,
            SUM(order_value) AS delivered_spend
        FROM orders
        WHERE status = 'delivered'
          AND customer_id IS NOT NULL
        GROUP BY customer_id
    )
) AS avg_tbl;

-- 2. All registered customers spending above the average (165 rows)
SELECT
    c.customer_id,
    c.signup_channel,
    c.city,
    cust.delivered_orders,
    cust.delivered_spend,
    ROUND(avg_tbl.avg_spend, 2) AS avg_delivered_spend_inr,
    ROUND(cust.delivered_spend - avg_tbl.avg_spend, 2) AS above_avg_by_inr
FROM (
    SELECT
        customer_id,
        COUNT(*) AS delivered_orders,
        SUM(order_value) AS delivered_spend
    FROM orders
    WHERE status = 'delivered'
      AND customer_id IS NOT NULL
    GROUP BY customer_id
) AS cust
JOIN customers c ON c.customer_id = cust.customer_id
CROSS JOIN (
    SELECT AVG(delivered_spend) AS avg_spend
    FROM (
        SELECT customer_id, SUM(order_value) AS delivered_spend
        FROM orders
        WHERE status = 'delivered'
          AND customer_id IS NOT NULL
        GROUP BY customer_id
    )
) AS avg_tbl
WHERE cust.delivered_spend > avg_tbl.avg_spend
ORDER BY cust.delivered_spend DESC, c.customer_id;
