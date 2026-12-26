# FRAMING.md

## Precise Question

Did the order cancellation rate in the 9-store BigBasket cluster (Hyderabad, Vijayawada, Visakhapatnam, Guntur, and Warangal) change between Period 1 (1 August to 30 September 2026) and Period 2 (1 October to 30 November 2026), and in which stores, store types, and customer sign-up channels did the change sit?

## Hypotheses

| # | Hypothesis | Column(s) Needed | Test / Why Untestable |
| --- | --- | --- | --- |
| H1 | The cancellation rate rose overall between Period 1 and Period 2. | `order_date`, `status` | Compare `cancelled / total * 100` for `2026-08-01..2026-09-30` vs `2026-10-01..2026-11-30` (`sql/01_periods.sql`). |
| H2 | The Period 2 cancellation jump was concentrated at one or more Dark Stores rather than spread evenly across all reliable stores. | `store_code`, `stores.store_type`, `order_date`, `status` | Compare Period 1 vs Period 2 rates for every store with >= 20 orders in the period (`sql/02_by_store.sql`, `sql/05_vs_company.sql`). |
| H3 | App sign-up customers (Marketing's hypothesis) drove the Period 2 cancellation jump. | `customer_id`, `customers.signup_channel`, `order_date`, `status` | Compare Period 1 vs Period 2 cancellation rates across `app`, `website`, `referral`, and `Unregistered` (`sql/03_by_channel.sql`). |
| H4 | A specific combination of store type and sign-up channel accounts for most of the Period 2 cancellations and value lost. | `stores.store_type`, `customers.signup_channel`, `order_date`, `status`, `order_value` | Cross-tabulate `store_type x channel x period` (`sql/04_store_type_channel.sql`, `sql/08_extra_facts.sql`). |
| H5 | Guntur Brodipet (Finance's hypothesis) is reliably the worst store in the cluster in Period 2. | `store_code`, `stores.opened_date`, `order_date`, `status` | Check whether Guntur Brodipet meets the 20-order reliability threshold in Period 2 and inspect its `opened_date` (`sql/02_by_store.sql`, `sql/08_extra_facts.sql`). |
| H6 | Slow delivery times (dispatch delay in minutes) caused the rise in cancellations in Period 2. | None in dictionary (`delivery_minutes` / `promised_eta` / `dispatch_timestamp` missing) | Untestable: `orders` only has calendar `order_date` and `delivery_date`, and `delivery_date` is blank for most cancelled orders (no timestamp or SLA column). |
| H7 | Stock-outs, payment gateway failures, or confusing coupon terms caused customers to cancel website orders. | None in dictionary (`cancellation_reason`, `payment_status`, `stockout_flag`, `coupon_code` missing) | Untestable: no table records why an order was cancelled, whether payment failed, or which promotion/coupon applied. |
| H8 | Store manager performance or staffing levels caused Vijayawada Central's Period 2 rate. | None in dictionary (`manager_id`, `staffing_count`, `shift_log` missing) | Untestable: no HR, manager roster, or shift-level operational log exists in `ops.db`. |
