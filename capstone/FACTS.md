# FACTS.md

Single source of truth for the assistant. If a number is not on this sheet, the assistant may not state or compute it. Every source file exists in this repository.

## 1. Core Facts (F01 to F40)

| ID | Statement | Scope | Source |
| --- | --- | --- | --- |
| F01 | Period 1 had 768 clean orders, 687 delivered orders, 81 cancelled orders, a 10.5% cancellation rate, INR 117,510 value lost, and INR 945,010 delivered revenue. | All clean orders, 1 Aug-30 Sep 2026 | `sql/01_periods.sql` |
| F02 | Period 2 had 819 clean orders, 675 delivered orders, 144 cancelled orders, a 17.6% cancellation rate, INR 226,620 value lost, and INR 959,520 delivered revenue. | All clean orders, 1 Oct-30 Nov 2026 | `sql/01_periods.sql` |
| F03 | The cluster cancellation rate rose by 7.1 percentage points from Period 1 (10.5%) to Period 2 (17.6%), using rounded rates. | Difference of rounded Period 2 and Period 1 rates | `sql/01_periods.sql` |
| F04 | In Period 1, reliable store Warangal Hanamkonda (`081`, Superstore) had 88 orders, 14 cancelled, and a 15.9% cancellation rate (rank 1 of 6 reliable stores). | Store 081, 1 Aug-30 Sep 2026 | `sql/02_by_store.sql` |
| F05 | In Period 1, reliable store Hyderabad Madhapur (`042`, Dark Store) had 140 orders, 17 cancelled, and a 12.1% cancellation rate (rank 2 of 6). | Store 042, 1 Aug-30 Sep 2026 | `sql/02_by_store.sql` |
| F06 | In Period 1, reliable store Hyderabad Jubilee Hills (`041`, Dark Store) had 150 orders, 17 cancelled, and an 11.3% cancellation rate (rank 3 of 6). | Store 041, 1 Aug-30 Sep 2026 | `sql/02_by_store.sql` |
| F07 | In Period 1, reliable store Visakhapatnam MVP Colony (`061`, Dark Store) had 145 orders, 15 cancelled, and a 10.3% cancellation rate (rank 4 of 6). | Store 061, 1 Aug-30 Sep 2026 | `sql/02_by_store.sql` |
| F08 | In Period 1, reliable store Vijayawada Central (`051`, Dark Store) had 160 orders, 12 cancelled, and a 7.5% cancellation rate (rank 5 of 6). | Store 051, 1 Aug-30 Sep 2026 | `sql/02_by_store.sql` |
| F09 | In Period 1, reliable store Vijayawada Benz Circle (`052`, Superstore) had 85 orders, 6 cancelled, and a 7.1% cancellation rate (rank 6 of 6). | Store 052, 1 Aug-30 Sep 2026 | `sql/02_by_store.sql` |
| F10 | In Period 1, three stores had 0 orders and are unranked: Hyderabad Kondapur (`043`), Guntur Brodipet (`071`), and Warangal Kazipet (`091`). | Stores 043, 071, 091, 1 Aug-30 Sep 2026 | `sql/02_by_store.sql` |
| F11 | In Period 2, reliable store Vijayawada Central (`051`, Dark Store) had 175 orders, 43 cancelled, and a 24.6% cancellation rate (rank 1 of 6 reliable stores), which is 7.0 points above the 17.6% cluster rate. | Store 051, 1 Oct-30 Nov 2026 | `sql/02_by_store.sql`, `sql/05_vs_company.sql` |
| F12 | In Period 2, reliable store Visakhapatnam MVP Colony (`061`, Dark Store) had 140 orders, 30 cancelled, and a 21.4% cancellation rate (rank 2 of 6), which is 3.8 points above the 17.6% cluster rate. | Store 061, 1 Oct-30 Nov 2026 | `sql/02_by_store.sql`, `sql/05_vs_company.sql` |
| F13 | In Period 2, reliable store Hyderabad Madhapur (`042`, Dark Store) had 145 orders, 29 cancelled, and a 20.0% cancellation rate (rank 3 of 6), which is 2.4 points above the 17.6% cluster rate. | Store 042, 1 Oct-30 Nov 2026 | `sql/02_by_store.sql`, `sql/05_vs_company.sql` |
| F14 | In Period 2, reliable store Hyderabad Jubilee Hills (`041`, Dark Store) had 155 orders, 22 cancelled, and a 14.2% cancellation rate (rank 4 of 6), which is 3.4 points below the 17.6% cluster rate. | Store 041, 1 Oct-30 Nov 2026 | `sql/02_by_store.sql`, `sql/05_vs_company.sql` |
| F15 | In Period 2, reliable store Vijayawada Benz Circle (`052`, Superstore) had 88 orders, 7 cancelled, and an 8.0% cancellation rate (rank 5 of 6), which is 9.6 points below the 17.6% cluster rate. | Store 052, 1 Oct-30 Nov 2026 | `sql/02_by_store.sql`, `sql/05_vs_company.sql` |
| F16 | In Period 2, reliable store Warangal Hanamkonda (`081`, Superstore) had 91 orders, 6 cancelled, and a 6.6% cancellation rate (rank 6 of 6), which is 11.0 points below the 17.6% cluster rate. | Store 081, 1 Oct-30 Nov 2026 | `sql/02_by_store.sql`, `sql/05_vs_company.sql` |
| F17 | Three reliable Period 2 stores were above the 17.6% cluster cancellation rate: Vijayawada Central (24.6%), Visakhapatnam MVP Colony (21.4%), and Hyderabad Madhapur (20.0%). | Reliable Period 2 stores (>= 20 orders), 1 Oct-30 Nov 2026 | `sql/05_vs_company.sql` |
| F18 | In Period 2, Guntur Brodipet (`071`, Superstore) had 11 orders and 5 cancelled (45.5% raw rate), which is below the 20-order reliability line and is never ranked. | Store 071, 1 Oct-30 Nov 2026 (unranked) | `sql/02_by_store.sql` |
| F19 | In Period 2, Hyderabad Kondapur (`043`, Micro-Hub) had 14 orders and 2 cancelled (14.3% raw rate), which is below the 20-order reliability line and is never ranked. | Store 043, 1 Oct-30 Nov 2026 (unranked) | `sql/02_by_store.sql` |
| F20 | In Period 2, Warangal Kazipet (`091`, Micro-Hub) had 0 orders and 0 cancelled (no rate computed), and is listed separately as no-orders. | Store 091, 1 Oct-30 Nov 2026 | `sql/02_by_store.sql` |
| F21 | In Period 1 by sign-up channel, `app` had 385 orders (43 cancelled, 11.2%, INR 55,140 lost), `website` had 222 orders (24 cancelled, 10.8%, INR 44,080 lost), `referral` had 109 orders (11 cancelled, 10.1%, INR 14,910 lost), and `Unregistered` (non-channel, never ranked) had 52 orders (3 cancelled, 5.8%, INR 3,380 lost). | All clean orders, 1 Aug-30 Sep 2026 | `sql/03_by_channel.sql` |
| F22 | In Period 2 by sign-up channel, `website` had the highest reliable rate with 307 orders (90 cancelled, 29.3%, INR 154,920 lost, rank 1), `app` had 338 orders (38 cancelled, 11.2%, INR 53,260 lost, rank 2), `referral` had 111 orders (7 cancelled, 6.3%, INR 9,330 lost, rank 3), and `Unregistered` (non-channel, never ranked) had 63 orders (9 cancelled, 14.3%, INR 9,110 lost). | All clean orders, 1 Oct-30 Nov 2026 | `sql/03_by_channel.sql` |
| F23 | In Period 1, `app` cancellation rate was 11.2% (43 of 385) and in Period 2 `app` cancellation rate was 11.2% (38 of 338), a change of 0.0 percentage points. | `app` sign-up channel, Period 1 vs Period 2 | `sql/03_by_channel.sql` |
| F24 | In Period 1 for Dark Stores by channel: `app` had 294 orders (32 cancelled, 10.9%), `website` had 178 orders (20 cancelled, 11.2%, INR 36,980 lost), `referral` had 80 orders (7 cancelled, 8.8%), and `Unregistered` had 43 orders (2 cancelled, 4.7%). | Dark Store orders, 1 Aug-30 Sep 2026 | `sql/04_store_type_channel.sql` |
| F25 | In Period 1 for Superstores by channel: `app` had 91 orders (11 cancelled, 12.1%), `website` had 44 orders (4 cancelled, 9.1%), `referral` had 29 orders (4 cancelled, 13.8%), and `Unregistered` had 9 orders (1 cancelled, 11.1%, non-channel). | Superstore orders, 1 Aug-30 Sep 2026 | `sql/04_store_type_channel.sql` |
| F26 | In Period 2 for Dark Stores by channel: `website` had 257 orders (84 cancelled, 32.7%, INR 143,600 lost), `app` had 240 orders (28 cancelled, 11.7%, INR 39,280 lost), `referral` had 76 orders (5 cancelled, 6.6%, INR 6,870 lost), and `Unregistered` had 42 orders (7 cancelled, 16.7%, INR 7,110 lost, non-channel). | Dark Store orders, 1 Oct-30 Nov 2026 | `sql/04_store_type_channel.sql` |
| F27 | In Period 2 for Superstores by channel: `website` had 48 orders (6 cancelled, 12.5%, INR 11,320 lost), `app` had 90 orders (8 cancelled, 8.9%, INR 10,170 lost), `referral` had 31 orders (2 cancelled, 6.5%, INR 2,460 lost), and `Unregistered` had 21 orders (2 cancelled, 9.5%, INR 2,000 lost, non-channel). | Superstore orders, 1 Oct-30 Nov 2026 | `sql/04_store_type_channel.sql` |
| F28 | In Period 2 for Micro-Hubs by channel (all below 20 orders, never ranked): `app` had 8 orders (2 cancelled, 25.0%, INR 3,810 lost), `referral` had 4 orders (0 cancelled, 0.0%), and `website` had 2 orders (0 cancelled, 0.0%). | Micro-Hub orders, 1 Oct-30 Nov 2026 | `sql/04_store_type_channel.sql` |
| F29 | Using `NOT IN (SELECT customer_id FROM orders)` wrongly returned 0 customers who never ordered because `orders.customer_id` contains NULL for unregistered buyers; the corrected `NOT EXISTS` query returned 66 registered customers who never ordered (354 of 420 ordered). | All 420 registered customers vs clean orders | `sql/06_never_ordered.sql` |
| F30 | Across all clean orders, 352 registered customers had at least one delivered order, spending INR 1,802,980 in total, for an average delivered spend of INR 5,122.10; 165 registered customers spent above that average. | Registered customers with >= 1 delivered order, 1 Aug-30 Nov 2026 | `sql/07_high_spenders.sql` |
| F31 | The highest-spending registered customer was customer `1309` (`website`, Guntur) with 11 delivered orders and INR 18,170 delivered spend. | Registered customers with >= 1 delivered order, 1 Aug-30 Nov 2026 | `sql/07_high_spenders.sql` |
| F32 | Mean website orders per reliable Dark Store (across the 4 reliable Dark Stores each period) rose from 44.50 orders per store (178 total) in Period 1 to 64.25 orders per store (257 total) in Period 2. | Reliable Dark Stores (041, 042, 051, 061) | `sql/08_extra_facts.sql` |
| F33 | At Vijayawada Central (`051`) in Period 1, website orders were 41 (4 cancelled, 9.8%, INR 7,990 lost) and other orders (`app`, `referral`, `Unregistered`) were 119 (8 cancelled, 6.7%, INR 10,020 lost). | Store 051, 1 Aug-30 Sep 2026 | `sql/08_extra_facts.sql` |
| F34 | At Vijayawada Central (`051`) in Period 2, website orders were 87 (34 cancelled, 39.1%, INR 58,170 lost) and other orders (`app`, `referral`, `Unregistered`) were 88 (9 cancelled, 10.2%, INR 9,790 lost). | Store 051, 1 Oct-30 Nov 2026 | `sql/08_extra_facts.sql` |
| F35 | In Period 2, there were 562 orders outside Dark Store + Website (60 cancelled, 10.7%, INR 83,020 value lost), compared with 257 orders in Dark Store + Website (84 cancelled, 32.7%, INR 143,600 value lost). | All Period 2 clean orders, 1 Oct-30 Nov 2026 | `sql/08_extra_facts.sql` |
| F36 | The three stores below the 20-order line in Period 2 all opened during Period 2: Guntur Brodipet (`071`) on `2026-10-18` (11 orders), Hyderabad Kondapur (`043`) on `2026-11-05` (14 orders), and Warangal Kazipet (`091`) on `2026-11-28` (0 orders). | Stores 071, 043, 091 | `sql/08_extra_facts.sql` |
| F37 | Mean customer rating over rated delivered orders was 4.06 in Period 1 (488 rated delivered orders) and 3.79 in Period 2 (450 rated delivered orders). | Rated delivered orders (rating 1-5) | `sql/08_extra_facts.sql` |
| F38 | Seven cancelled orders carry a non-blank `delivery_date`: order IDs `5139`, `5234`, `5511`, `5771`, `5793`, `5852`, and `5923`. | Clean cancelled orders, 1 Aug-30 Nov 2026 | `sql/08_extra_facts.sql` |
| F39 | Scope line: The clean dataset covers 1,587 orders placed from 1 August 2026 to 30 November 2026 across 9 stores in 5 cities (Hyderabad, Vijayawada, Visakhapatnam, Guntur, Warangal), 420 registered customers, and 115 unregistered orders. | Entire clean dataset (`ops.db`) | `sql/08_extra_facts.sql` |
| F40 | Overall clean control totals are 1,587 orders, 1,362 delivered, 225 cancelled, 14.2% overall cancellation rate, INR 1,904,530 delivered revenue, INR 1,416.93 mean order value, and INR 1,390 median order value. | Entire clean dataset (`ops.db`) | `CLEANING.md` |

## 2. Reconciliation Block

| Check | Parts Sum | Whole Total | Difference |
| --- | ---: | ---: | ---: |
| Raw rows = clean + quarantined + duplicates | 1,587 + 15 + 19 = 1,621 | 1,621 | 0 |
| Clean orders = Period 1 + Period 2 | 768 + 819 = 1,587 | 1,587 | 0 |
| Clean cancelled = Period 1 + Period 2 | 81 + 144 = 225 | 225 | 0 |
| Clean delivered revenue = P1 + P2 (INR) | 945,010 + 959,520 = 1,904,530 | 1,904,530 | 0 |
| P1 channels (`app`+`website`+`referral`+`Unregistered`) orders | 385 + 222 + 109 + 52 = 768 | 768 | 0 |
| P1 channels cancelled | 43 + 24 + 11 + 3 = 81 | 81 | 0 |
| P2 channels orders | 338 + 307 + 111 + 63 = 819 | 819 | 0 |
| P2 channels cancelled | 38 + 90 + 7 + 9 = 144 | 144 | 0 |
| P2 channels value lost (INR) | 53,260 + 154,920 + 9,330 + 9,110 = 226,620 | 226,620 | 0 |
| P2 Dark Store+Website + Outside orders | 257 + 562 = 819 | 819 | 0 |
| P2 Dark Store+Website + Outside cancelled | 84 + 60 = 144 | 144 | 0 |
| P2 Dark Store+Website + Outside value lost (INR) | 143,600 + 83,020 = 226,620 | 226,620 | 0 |
| P2 Vijayawada Central Website + Other orders | 87 + 88 = 175 | 175 | 0 |
| P2 Vijayawada Central Website + Other cancelled | 34 + 9 = 43 | 43 | 0 |
| Registered customers = ordered + never ordered | 354 + 66 = 420 | 420 | 0 |
| Unregistered orders = P1 + P2 | 52 + 63 = 115 | 115 | 0 |

## 3. Cannot-Answer Table

| # | Question people may ask | What is missing |
| --- | --- | --- |
| CA1 | Why did customers cancel orders? | No `cancellation_reason` column in `orders`. |
| CA2 | Did slow deliveries or missed ETAs cause cancellations? | No `dispatch_time`, `promised_eta`, or delivery-duration column; only calendar dates exist, mostly blank on cancelled orders. |
| CA3 | What will happen in December 2026 (forecasts)? | Data ends on `2026-11-30`; no forecast model or post-November data exists. |
| CA4 | What was the rate for the full year 2026 (or before 1 August)? | Data covers only `2026-08-01` to `2026-11-30`; January-July and December 2026 are missing. |
| CA5 | How does our cluster compare with other cities (e.g., Bengaluru, Chennai, Mumbai)? | Dataset includes only 5 cities (Hyderabad, Vijayawada, Visakhapatnam, Guntur, Warangal). |
| CA6 | Is a specific store manager, rider, or staff member responsible? | No `manager_id`, HR roster, shift log, or staff performance columns exist. |
| CA7 | Did promotions, coupon terms, or app UI changes trigger cancellations? | No `coupon_code`, `offer_id`, `campaign_name`, or app-version columns exist. |
| CA8 | Were cancellations linked to stock-outs, SKU unavailability, or payment failures? | No `sku_id`, `inventory_level`, `stockout_flag`, or `payment_status` columns exist. |
| CA9 | How many cancelled orders were actually refunded or recovered later? | No `refund_status`, `reordered_order_id`, or `refund_date` columns exist. |
| CA10 | Which store under 20 orders (e.g. Guntur Brodipet, Hyderabad Kondapur, Warangal Kazipet) is the "worst"? | Reliable ranking requires >= 20 orders in the period; small-sample volatility prevents ranking. |
