-- Question: What is the cancellation rate by customer sign-up channel in each period,
-- keeping unregistered buyers as a separate labelled non-channel row (never ranked)?
-- Plan: LEFT JOIN orders to customers, label NULL customer_id as 'Unregistered',
-- group by period and channel_group, mark reliability (>=20 orders) and exclude Unregistered from ranking.
-- Check: Sum of all channel rows per period matches sql/01_periods.sql exactly.

WITH channel_stats AS (
    SELECT
        CASE
            WHEN o.order_date BETWEEN '2026-08-01' AND '2026-09-30' THEN 'Period 1 (Aug-Sep 2026)'
            WHEN o.order_date BETWEEN '2026-10-01' AND '2026-11-30' THEN 'Period 2 (Oct-Nov 2026)'
        END AS period,
        CASE
            WHEN o.customer_id IS NULL THEN 'Unregistered'
            ELSE c.signup_channel
        END AS channel_group,
        CASE
            WHEN o.customer_id IS NULL THEN 'Non-channel (never ranked)'
            WHEN COUNT(*) >= 20 THEN 'Reliable (>=20)'
            ELSE 'Below line (<20)'
        END AS group_status,
        COUNT(*) AS orders,
        SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
        ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS rate_pct,
        SUM(CASE WHEN o.status = 'cancelled' THEN o.order_value ELSE 0 END) AS value_lost_inr
    FROM orders o
    LEFT JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY period, channel_group
)
SELECT
    period,
    channel_group,
    group_status,
    orders,
    cancelled,
    rate_pct,
    value_lost_inr,
    CASE
        WHEN group_status = 'Reliable (>=20)'
        THEN RANK() OVER (PARTITION BY period, group_status ORDER BY rate_pct DESC, orders DESC)
        ELSE NULL
    END AS rank_in_period
FROM channel_stats
ORDER BY
    period,
    CASE WHEN channel_group = 'Unregistered' THEN 2 ELSE 1 END,
    rate_pct DESC,
    channel_group;
