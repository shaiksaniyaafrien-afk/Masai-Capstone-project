-- Question: What is the order count, cancelled count, and cancellation rate by
-- store type, sign-up channel (including Unregistered), and period?
-- Plan: JOIN orders to stores and LEFT JOIN customers, and group by three dimensions:
-- store_type, channel_group, period, flagging reliability (>= 20 orders).
-- Check: Sum of orders and cancelled across all rows equals 1,587 and 225.

SELECT
    CASE
        WHEN o.order_date BETWEEN '2026-08-01' AND '2026-09-30' THEN 'Period 1 (Aug-Sep 2026)'
        WHEN o.order_date BETWEEN '2026-10-01' AND '2026-11-30' THEN 'Period 2 (Oct-Nov 2026)'
    END AS period,
    s.store_type,
    CASE
        WHEN o.customer_id IS NULL THEN 'Unregistered'
        ELSE c.signup_channel
    END AS channel_group,
    COUNT(*) AS orders,
    SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
    ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS rate_pct,
    SUM(CASE WHEN o.status = 'cancelled' THEN o.order_value ELSE 0 END) AS value_lost_inr,
    CASE
        WHEN o.customer_id IS NULL THEN 'Non-channel (never ranked)'
        WHEN COUNT(*) >= 20 THEN 'Reliable (>=20)'
        ELSE 'Below line (<20)'
    END AS reliability_flag
FROM orders o
JOIN stores s ON s.store_code = o.store_code
LEFT JOIN customers c ON c.customer_id = o.customer_id
GROUP BY period, s.store_type, channel_group
ORDER BY period, s.store_type, channel_group;
