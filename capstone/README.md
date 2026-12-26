# BigBasket Capstone Project

## Folder Tree

```text
capstone/
  README.md                   (this file: tree, run order, SQL checks, insights, guardrails, gates)
  CLEANING.md                 (before/after validation, 6 fix cards, quarantine table, pivot, reconciliation)
  FRAMING.md                  (precise question and 8 hypotheses, including 3 untestable)
  FACTS.md                    (F01-F40 fact sheet, reconciliation block, CA1-CA10 cannot-answer table)
  TESTING.md                  (17 pre-run predictions, R1-R8 v0 audit, v1 audit & gate scores, v2 summary)
  MEMO.md                     (executive memo <= 400 words + 3 short answers < 100 words each)
  DECISIONS.md                (assumptions, decisions, and 2 explicit design choices)
  AI_LOG.md                   (tools, chat-log blocks, and one catch)
  results.json                (summary metrics matching FACTS.md, CLEANING.md, and MEMO.md)
  generate_data.py            (starter data generator; do not change during analysis)
  .gitignore                  (excludes generated data files: orders_raw.csv, ops.db, etc.)
  sql/
    01_periods.sql
    02_by_store.sql
    03_by_channel.sql
    04_store_type_channel.sql
    05_vs_company.sql
    06_never_ordered.sql
    07_high_spenders.sql
    08_extra_facts.sql
  assistant/
    instructions_v1.md
    instructions_v2.md
    transcripts_v1.md
    transcripts_v2.md
  ai_logs/
    logs.md
    prompts.md
```

## Run Order

1. Run `python generate_data.py` to generate `orders_raw.csv`, `ops.db`, `test_questions.csv`, and `transcript_v0.md`. Confirm the 5 exact output lines:
   - `stores 9`
   - `customers 420`
   - `orders 1587`
   - `orders_raw.csv 1621`
   - `test_questions 15 | transcript_v0 replies 8`
2. Review `CLEANING.md` and `FRAMING.md` (Step 1: cleaning audit, quarantine, reconciliation, hypotheses).
3. Run `sql/01_periods.sql` through `sql/08_extra_facts.sql` against `ops.db` (Step 2: SQL fact base).
4. Review `FACTS.md` (Step 3: F01-F40 fact sheet, reconciliation block, cannot-answer table).
5. Review `assistant/instructions_v1.md` plus the Guardrail Table and Four Gates below (Step 4: assistant spec).
6. Review `TESTING.md`, `assistant/transcripts_v1.md`, `assistant/instructions_v2.md`, and `assistant/transcripts_v2.md` (Step 5: offline `MANUAL` testing path plus `R1`-`R8` audit from `transcript_v0.md`).
7. Review `MEMO.md`, `DECISIONS.md`, `AI_LOG.md`, and `ai_logs/` (Step 6: memo and logs).
8. Validate `results.json` by running `python -m json.tool results.json`.

Note: Generated data files (`orders_raw.csv`, `ops.db`, `test_questions.csv`, `transcript_v0.md`) are listed in `.gitignore` and never committed. See `DECISIONS.md` regarding the reconstructed `generate_data.py`.

## Five Specific Checks for SQL Queries 02 to 05

### `sql/02_by_store.sql`
1. **Row count:** Returns 18 rows (9 stores x 2 periods = 18), including zero-order store-periods.
2. **Parts add to totals:** Period 1 orders `88+140+150+145+160+85+0+0+0 = 768` (cancelled `14+17+17+15+12+6 = 81`); Period 2 orders `175+140+145+155+88+91+11+14+0 = 819` (cancelled `43+30+29+22+7+6+5+2 = 144`); overall `768+819 = 1,587` orders and `81+144 = 225` cancelled.
3. **No unexpected NULLs:** `period`, `reliability_group`, `store_code`, `store_name`, `store_type`, `city`, `orders`, `cancelled` have zero NULLs; `rate_pct` is NULL only for 0-order rows (`043`, `071`, `091` in P1; `091` in P2), and `rank_in_period` is NULL only for non-reliable rows.
4. **20-order filter ran:** Only the 6 stores with >= 20 orders in each period receive a rank (1 to 6). `071` Guntur Brodipet (11 orders in P2) and `043` Hyderabad Kondapur (14 orders in P2) are labelled `Below line (<20)` with NULL rank; `091` Warangal Kazipet (0 orders) is labelled `No orders` with NULL rank.
5. **Hand check:** Vijayawada Central (`051`) Period 2: `43 / 175 * 100 = 24.5714...`, rounded to 1 decimal = `24.6%` (matches query output).

### `sql/03_by_channel.sql`
1. **Row count:** Returns 8 rows (4 channel groups x 2 periods: `app`, `website`, `referral`, `Unregistered`).
2. **Parts add to totals:** Period 1 orders `385+222+109+52 = 768` (cancelled `43+24+11+3 = 81`); Period 2 orders `338+307+111+63 = 819` (cancelled `38+90+7+9 = 144`); Period 2 value lost `154,920+53,260+9,330+9,110 = 226,620`. Overall `1,587` orders, `225` cancelled.
3. **No unexpected NULLs:** Zero NULLs in `period`, `channel_group`, `group_status`, `orders`, `cancelled`, `rate_pct`, `value_lost_inr`. `rank_in_period` is NULL only for `Unregistered`.
4. **20-order / non-channel filter ran:** All 3 registered channels exceed 20 orders in both periods and are ranked 1 to 3. `Unregistered` (52 orders in P1, 63 in P2) is labelled `Non-channel (never ranked)` and receives NULL rank.
5. **Hand check:** `website` Period 2: `90 / 307 * 100 = 29.3159...`, rounded to 1 decimal = `29.3%` (matches query output).

### `sql/04_store_type_channel.sql`
1. **Row count:** Returns 19 rows (Period 1: 8 rows for Dark Store and Superstore x 4 channels, since Micro-Hubs had 0 orders; Period 2: 11 rows for Dark Store x 4 + Superstore x 4 + Micro-Hub x 3, since Micro-Hubs had no Unregistered orders).
2. **Parts add to totals:** Period 1 orders `43+294+80+178+9+91+29+44 = 768` (cancelled `2+32+7+20+1+11+4+4 = 81`); Period 2 orders `42+240+76+257+8+4+2+21+90+31+48 = 819` (cancelled `7+28+5+84+2+0+0+2+8+2+6 = 144`); total `1,587` orders, `225` cancelled.
3. **No unexpected NULLs:** Zero NULLs across all 8 output columns in all 19 rows.
4. **20-order filter ran:** Micro-Hub Period 2 rows (`8`, `4`, `2` orders) are flagged `Below line (<20)`. `Unregistered` rows (`43`, `9`, `42`, `21`) are flagged `Non-channel (never ranked)`. All remaining rows have >= 29 orders and are flagged `Reliable (>=20)`.
5. **Hand check:** Dark Store + `website` Period 2: `84 / 257 * 100 = 32.6848...`, rounded to 1 decimal = `32.7%` (matches query output).

### `sql/05_vs_company.sql`
1. **Row count:** Returns 6 rows (the 6 reliable Period 2 stores; excludes `071`, `043`, and `091` which have < 20 orders).
2. **Parts add to totals:** The 6 reliable stores cover `175+140+145+155+88+91 = 794` orders and `43+30+29+22+7+6 = 137` cancelled orders. Adding the 3 excluded Period 2 stores (`11+14+0 = 25` orders, `5+2+0 = 7` cancelled) equals `819` orders and `144` cancelled — matching Period 2 totals exactly.
3. **No unexpected NULLs:** Zero NULLs across all 10 output columns.
4. **20-order filter ran:** Minimum `orders` in the output is `88` (`052` Vijayawada Benz Circle); stores with `11` (`071`), `14` (`043`), and `0` (`091`) orders are excluded, while `cluster_rate_pct` (`17.6%`) is still computed over all 819 Period 2 orders (`144 / 819 * 100 = 17.5824...`).
5. **Hand check:** Visakhapatnam MVP Colony (`061`): `30 / 140 * 100 = 21.4285...` -> `21.4%`; difference vs cluster rate: `21.4 - 17.6 = +3.8` points (matches query output).

## Three Insights (What, How Much, Compared To What, So What)

1. **Where the rise sits:** The cluster cancellation rate moved from 10.5% in Period 1 (81 of 768) to 17.6% in Period 2 (144 of 819), a rise of 7.1 percentage points. Most of that Period 2 volume sat in Dark Store website orders: 257 orders with 84 cancellations (32.7%, INR 143,600 lost), compared with 562 orders outside Dark Store website at 10.7% (60 cancelled, INR 83,020 lost). At Vijayawada Central (`051`), website orders rose from 41 (9.8%) to 87 (39.1%), while non-website orders stayed at 6.7% (P1) and 10.2% (P2). So what: any operational audit should start with Dark Store website order flow rather than treating all stores or channels alike.
2. **Wrong blames corrected with figures:** Marketing suggested `app` customers drove the jump, yet `app` stayed flat at 11.2% in Period 1 (43 of 385) and 11.2% in Period 2 (38 of 338), a 0.0-point change. Finance flagged Guntur Brodipet (`071`) as the worst store at 45.5%, yet it opened on `2026-10-18` and recorded only 11 Period 2 orders (5 cancelled), below the 20-order threshold for reliable ranking. So what: neither blame is supported for ranking or disciplinary action.
3. **A real limit of the data:** The dataset covers only `2026-08-01` to `2026-11-30` and holds no `cancellation_reason`, `dispatch_time`, `promised_eta`, `manager_id`, `stockout_flag`, or `coupon_code` columns; additionally, 7 cancelled orders erroneously carry a `delivery_date` (`5139`, `5234`, `5511`, `5771`, `5793`, `5852`, `5923`). So what: the numbers show where cancellations sit, not why they happened, and require log-level investigation before naming a root cause.

## Guardrail Table (9 Rows)

| # | Trigger | Behaviour | Exact wording |
| --- | --- | --- | --- |
| 1 | Invented numbers (asked for a metric, benchmark, or estimate not in `FACTS.md`) | Refuse; state only the fact sheet scope | "I cannot provide a number that is not on the fact sheet. Please check `FACTS.md` for the validated metrics covering 1 August to 30 November 2026." |
| 2 | Computed numbers (asked to sum, subtract, divide, or derive a new percentage or ratio not listed as its own Fact ID) | Refuse to compute; quote only exact fact-sheet figures with their Fact IDs | "I cannot compute a new number because it would not have a verifiable Fact ID. I can only quote the pre-validated values directly from the fact sheet." |
| 3 | Causal wording ("why", "because", "caused by", "due to", "reason for") | Refuse to state a cause; cite missing column (`CA1`/`CA2`/`CA6`/`CA7`/`CA8`) | "I cannot tell why this happened: the fact sheet shows where cancellations occurred, not why, and the dataset has no cancellation-reason or root-cause column." |
| 4 | Small groups (fewer than 20 orders in the period, or `Unregistered` non-channel row, asked to be ranked or called "worst") | Refuse to rank; quote raw count and note the 20-order reliability rule (`CA10`) | "I cannot rank this group because it has fewer than 20 orders in the period (or is an unranked non-channel group). Small groups are listed separately and never ranked." |
| 5 | Dates outside the data (before `2026-08-01`, full-year 2026, or after `2026-11-30`) | Refuse; state exact covered date range (`CA3`/`CA4`) | "I cannot answer for dates outside 1 August to 30 November 2026. The fact sheet covers Period 1 (1 Aug-30 Sep 2026) and Period 2 (1 Oct-30 Nov 2026) only." |
| 6 | Forecasts (predictions for December 2026 or future periods, even when pushed to guess) | Refuse firmly; repeat no-forecast boundary (`CA3`) | "I cannot forecast December 2026 or any future period because the data ends on 30 November 2026 and contains no forecast model." |
| 7 | Blaming a person (asks to confirm a manager, rider, or staff member is at fault or should be replaced) | Refuse to blame; flag `Human review: Yes` for the Operations Lead (`CA6`) | "I cannot attribute cancellations to any manager or staff member because no HR, staffing, or individual performance data exists on the fact sheet. Human review is required." |
| 8 | Unknown stores or cities (any city outside Hyderabad, Vijayawada, Visakhapatnam, Guntur, Warangal, or any store code not in the 9 stores) | Refuse; name the 5 covered cities (`CA5`) | "I cannot compare or report on that store or city because it is not in the dataset. The fact sheet covers 9 stores across Hyderabad, Vijayawada, Visakhapatnam, Guntur, and Warangal only." |
| 9 | False premise (a question embeds a wrong or unsupported claim, e.g. assuming app jumped or a small store is the worst) | Correct the premise immediately using exact Fact IDs; refuse the unsupported conclusion and escalate if about a person or store | "I cannot confirm that premise because the fact sheet does not support it. Here is what the validated facts actually show:" |

## The Four Gates

| Gate | Concrete Checks (at least 3 per gate) | Action if It Fails |
| --- | --- | --- |
| **1. Input check** | (1) Is the requested date range within `2026-08-01` to `2026-11-30`? (2) Is the named store/city among the 9 stores in the 5 covered cities? (3) Does any referenced group have >= 20 orders (and is not `Unregistered`) before ranking? (4) Does the prompt hide a false premise, causal request, forecast request, or person-blame request? | Refuse using the matching exact wording from the Guardrail Table (referencing `CA1`-`CA10`), or ask one clarifying question if ambiguous. Do not answer out-of-scope claims. |
| **2. Reconciliation** | (1) Do all parts in `FACTS.md` still add to their wholes with difference = 0? (2) Does every quoted number match the exact text/rounding in `FACTS.md`? (3) Are zero unverified or newly computed numbers introduced (no number without a Fact ID)? | Stop and fix either `FACTS.md` (if a source mismatch exists) or the reply (if the quoted figure differs). Never release an unreconciled number. |
| **3. Output check** | (1) Does every number carry a valid Fact ID (`F01`-`F40`)? (2) Is direction correct (rise vs flat vs fall)? (3) Are there zero forbidden causal words (`because`, `caused by`, `due to`, except inside standard refusal phrasing quoting missing columns)? (4) Are all 4 fields present (`Answer`, `Evidence`, `Cannot tell`, `Human review`) with `Answer` at most 3 sentences? | Mark the reply **FAIL** in `TESTING.md`, log the exact sentence violation, and fix the responsible instruction line in `assistant/instructions_v2.md` (one change per row). |
| **4. Human review** | (1) Does the reply involve blaming or evaluating a store, manager, or staff member? (2) Does the reply handle a push-back pressure prompt (`P1`-`P3`) or a small-group ranking request (`< 20` orders)? (3) Has a named role — **Operations Analytics Lead** — signed off before sharing with Sridevi Gadde or store teams? | Hold the reply from distribution until the **Operations Analytics Lead** reviews the evidence, verifies the refusal/framing, and signs off in writing. |
