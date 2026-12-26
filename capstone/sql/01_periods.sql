-- Question: How many orders, delivered orders, cancelled orders, cancellation rate (%),
-- value lost (INR), and delivered revenue (INR) occurred in Period 1 and Period 2?
-- Plan: Read orders table, bucket order_date into Period 1 (2026-08-01 to 2026-09-30)
-- and Period 2 (2026-10-01 to 2026-11-30), and aggregate sums and rounded cancellation rate.
-- Check: Sum of both periods must equal CLEANING.md control totals (diff = 0).

WITH period_stats AS (
    SELECT
        CASE
            WHEN order_date BETWEEN '2026-08-01' AND '2026-09-30' THEN 'Period 1 (Aug-Sep 2026)'
            WHEN order_date BETWEEN '2026-10-01' AND '2026-11-30' THEN 'Period 2 (Oct-Nov 2026)'
        END AS period,
        COUNT(*) AS orders,
        SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS delivered,
        SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
        ROUND(SUM(CASE WHEN status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS rate_pct,
        SUM(CASE WHEN status = 'cancelled' THEN order_value ELSE 0 END) AS value_lost_inr,
        SUM(CASE WHEN status = 'delivered' THEN order_value ELSE 0 END) AS delivered_revenue_inr
    FROM orders
    GROUP BY period
)
SELECT
    period,
    orders,
    delivered,
    cancelled,
    rate_pct,
    value_lost_inr,
    delivered_revenue_inr
FROM period_stats
ORDER BY period;

-- Period-over-period change in percentage points (difference of rounded rates):
WITH period_rates AS (
    SELECT
        ROUND(SUM(CASE WHEN order_date BETWEEN '2026-08-01' AND '2026-09-30' AND status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0
              / SUM(CASE WHEN order_date BETWEEN '2026-08-01' AND '2026-09-30' THEN 1 ELSE 0 END), 1) AS p1_rate,
        ROUND(SUM(CASE WHEN order_date BETWEEN '2026-10-01' AND '2026-11-30' AND status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0
              / SUM(CASE WHEN order_date BETWEEN '2026-10-01' AND '2026-11-30' THEN 1 ELSE 0 END), 1) AS p2_rate
    FROM orders
)
SELECT
    p1_rate AS period1_rate_pct,
    p2_rate AS period2_rate_pct,
    ROUND(p2_rate - p1_rate, 1) AS change_points
FROM period_rates;
