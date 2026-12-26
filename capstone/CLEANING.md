# CLEANING.md

Data cleaning audit for `orders_raw.csv` (1,621 raw rows) into the clean `orders` table (1,587 rows, matching `ops.db`). All cleaning was performed on a working copy after importing every column as UTF-8 text; `orders_raw.csv` was never overwritten.

## 1. Validation Row: Before and After

| Stage | Total Rows | Numeric `order_value` (clean digits) | Non-empty `order_value` | Blank `order_value` | Negative `order_value` | `order_value` > 100,000 | Duplicate `order_id` Extra Rows | Non-standard `city` | Non-standard `status` | Non-ISO `order_date` | Out-of-range `rating` (not 1-5) | Total Non-empty Cells (all 9 cols) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before (`orders_raw.csv`) | 1,621 | 997 | 1,615 | 6 | 5 | 4 | 19 | 379 | 317 | 816 | 14 | 13,591 |
| After (clean `orders` table / `ops.db`) | 1,587 | 1,587 | 1,587 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13,301 |

Notes on "Before":
- `order_value` contained 618 currency/comma text strings (e.g. rupee sign and/or commas such as `1,250` or rupee-prefixed values).
- `order_date` appeared in 3 formats: 805 ISO (`YYYY-MM-DD`), 452 slashed (`DD/MM/YYYY`), and 364 month-text (`DD-Mon-YYYY`). `delivery_date` had 379 slashed and 284 month-text values.
- Out-of-range `rating` values in raw data were: `0` (4 rows), `-1` (4 rows), `7` (3 rows), and `6` (3 rows) — 14 rows total.
- Clean ratings: 938 valid ratings (1 to 5), 649 blank/NULL ratings, 0 out-of-range ratings.
- Blank `customer_id` is valid (unregistered buyer; 115 clean orders). Blank `delivery_date` is valid for cancelled orders. Note: 7 cancelled orders erroneously carry a `delivery_date` (documented as a data anomaly in `sql/08_extra_facts.sql` and `FACTS.md`; retained unchanged per brief rules).

## 2. Six Fix Cards (Rule as a Formula in Words)

### Card 1: Repeated Rows
- **Column:** `order_id`
- **Problem:** 19 repeated `order_id` rows appear in `orders_raw.csv`, inflating totals if counted twice.
- **Rule in words:** Sort or scan rows in order; for every `order_id`, keep the first occurrence and remove every subsequent row that has the same trimmed `order_id`. Count removed rows separately for reconciliation.

### Card 2: Prices as Text
- **Column:** `order_value`
- **Problem:** 618 rows store rupee prices as text containing the rupee symbol (`₹`) and/or thousands commas (`,`), which spreadsheets and SQL treat as strings rather than numbers.
- **Rule in words:** Trim leading and trailing spaces from `order_value`, remove every rupee symbol (`₹`) and every comma (`,`), and convert the remaining string to an integer number. If the trimmed original value is blank, keep it blank for Card 6 (quarantine).

### Card 3: City and Status Spellings
- **Columns:** `city`, `status`
- **Problem:** 379 `city` values and 317 `status` values use inconsistent casing, trailing spaces, abbreviations, or misspellings (`Hyd`, `HYDERABAD`, `hyderbad`, `Hyderabad `, `Vijayawada `, `vijayawada`, `VJA`, `Vizag`, `VISAKHAPATNAM`, `vizag `, `Guntur `, `gnt`, `GUNTUR`, `Warangal `, `wgl`, `WARANGAL`, `Delivered `, `DELIVERED`, `delivered `, `Canceled`, `Canceled `, `CANCELLED`, `canceled`).
- **Rule in words:** Trim leading and trailing spaces, convert text to lower-case, and look up the exact key in a fixed mapping table to return one standard value. Mapping for `city`: `hyderabad`, `hyd`, `hyderbad` -> `Hyderabad`; `vijayawada`, `vja` -> `Vijayawada`; `visakhapatnam`, `vizag` -> `Visakhapatnam`; `guntur`, `gnt` -> `Guntur`; `warangal`, `wgl` -> `Warangal`. Mapping for `status`: `delivered` -> `delivered`; `cancelled`, `canceled` -> `cancelled`.

### Card 4: Mixed Dates
- **Columns:** `order_date`, `delivery_date`
- **Problem:** 816 `order_date` values (452 slashed, 364 month-text) and 663 `delivery_date` values (379 slashed, 284 month-text) are not in ISO format, risking month/day swaps if imported automatically.
- **Rule in words:** If a date cell is blank, keep it blank. If it matches `YYYY-MM-DD`, keep it unchanged. If it matches `DD/MM/YYYY`, read the first two digits as day, middle two as month, last four as year, and rewrite as `YYYY-MM-DD`. If it matches `DD-Mon-YYYY`, read day, three-letter month abbreviation, and four-digit year, and rewrite as `YYYY-MM-DD`.

### Card 5: Bad Ratings
- **Column:** `rating`
- **Problem:** 14 rows contain impossible ratings outside 1 to 5 (`0`: 4 rows, `-1`: 4 rows, `6`: 3 rows, `7`: 3 rows). Replacing bad ratings with `0` would artificially drag down mean ratings.
- **Rule in words:** If `rating` is blank, keep it blank. Otherwise convert it to an integer; if the integer is less than 1 or greater than 5, replace it with blank (NULL), never zero. Keep integers 1 through 5 unchanged.

### Card 6: Impossible or Missing Order Values (Quarantine)
- **Column:** `order_value`
- **Problem:** 15 unique rows have blank (6), negative (5), or above-100,000 (4) order values that cannot be used reliably in revenue, loss, or mean calculations.
- **Rule in words:** After deduplication (Card 1) and text-to-number conversion (Card 2), if `order_value` is blank, less than 0, or greater than 100,000, move the entire row to a separate quarantine table storing `order_id` and the exact reason. Do not delete quarantined rows silently.

## 3. Quarantine Table

| `order_id` | City | Raw `order_value` | Reason |
| ---: | --- | ---: | --- |
| 9001 | Hyderabad | (blank) | Blank order_value |
| 9002 | Vijayawada | (blank) | Blank order_value |
| 9003 | Visakhapatnam | (blank) | Blank order_value |
| 9004 | Guntur | (blank) | Blank order_value |
| 9005 | Warangal | (blank) | Blank order_value |
| 9006 | Hyderabad | (blank) | Blank order_value |
| 9007 | Vijayawada | -300 | Negative order_value |
| 9008 | Visakhapatnam | -1250 | Negative order_value |
| 9009 | Guntur | -450 | Negative order_value |
| 9010 | Warangal | -890 | Negative order_value |
| 9011 | Hyderabad | -2100 | Negative order_value |
| 9012 | Vijayawada | 125000 | Order_value above 100,000 |
| 9013 | Visakhapatnam | 250000 | Order_value above 100,000 |
| 9014 | Guntur | 184500 | Order_value above 100,000 |
| 9015 | Warangal | 105000 | Order_value above 100,000 |

Summary: 6 blank + 5 negative + 4 above 100,000 = **15 quarantined rows**.

## 4. Control Totals (Clean Data)

| Metric | Value |
| --- | ---: |
| Total clean orders | 1,587 |
| Delivered orders | 1,362 |
| Cancelled orders | 225 |
| Overall cancellation rate (%) | 14.2 |
| Delivered revenue (INR) | 1,904,530 |
| Mean order value (INR) | 1,416.93 |
| Median order value (INR) | 1,390 |

Parity check: Cleaned `orders_raw.csv` matches the `orders` table in `ops.db` row-for-row across all 1,587 rows and all 9 columns (difference = 0).

## 5. City by Status Pivot (Clean Data)

| City | Delivered | Cancelled | Total Orders |
| --- | ---: | ---: | ---: |
| Guntur | 6 | 5 | 11 |
| Hyderabad | 517 | 87 | 604 |
| Vijayawada | 440 | 68 | 508 |
| Visakhapatnam | 240 | 45 | 285 |
| Warangal | 159 | 20 | 179 |
| **Total** | **1,362** | **225** | **1,587** |

Reconciliation against control totals:
- Delivered: `6 + 517 + 440 + 240 + 159 = 1,362` (difference = 0)
- Cancelled: `5 + 87 + 68 + 45 + 20 = 225` (difference = 0)
- Total: `11 + 604 + 508 + 285 + 179 = 1,587` (difference = 0)

## 6. Row Reconciliation

`clean + quarantined + duplicates removed = raw row count`

`1,587 + 15 + 19 = 1,621` (difference = 0)

Every row of the 34-row gap between `orders_raw.csv` (1,621) and `ops.db` (1,587) is accounted for: 19 duplicate rows removed and 15 broken rows quarantined.
