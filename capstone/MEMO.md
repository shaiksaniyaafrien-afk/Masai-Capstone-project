# Memo to Sridevi Gadde, Head of Operations

## Decision
Your team may use the v2 assistant to quote validated Period 1 and Period 2 facts (`F01`-`F40`) with Fact IDs for operational reporting, but not to explain causes, forecast past 30 November 2026, compute new figures, rank stores under 20 orders, or blame a manager.

## What the data supports
The cluster cancellation rate rose from 10.5% in Period 1 (81 of 768 orders, `F01`) to 17.6% in Period 2 (144 of 819 orders, `F02`), a 7.1-point increase (`F03`). Most Period 2 losses sat in Dark Store `website` orders: 84 cancellations out of 257 orders (32.7%, INR 143,600 lost, `F26`, `F35`), compared with 60 cancellations across 562 orders outside Dark Store `website` (10.7%, INR 83,020 lost, `F35`). At Vijayawada Central (`051`), `website` cancellations hit 39.1% (34 of 87), while non-website orders were 10.2% (9 of 88, `F34`). By contrast, `app` stayed flat at 11.2% in both periods (`F23`), and Guntur Brodipet (`071`) had only 11 Period 2 orders (`F18`).

## What it cannot tell
First, the dataset has no `cancellation_reason`, `dispatch_time`, `promised_eta`, `stockout_flag`, `coupon_code`, or `manager_id` columns (`CA1`-`CA2`, `CA6`-`CA8`), so it shows where cancellations occurred, not why they happened. Second, data covers only `2026-08-01` to `2026-11-30` across five cities, so it cannot report full-year 2026 performance (`CA4`), forecast December 2026 (`CA3`), or benchmark outside cities (`CA5`).

## Trust and review
The assistant may quote pre-validated facts (`F01`-`F40`) and issue standardized refusals referencing `CA1`-`CA10`. It may not invent numbers, compute unverified totals, apply causal claims, or rank small/unregistered groups. In offline testing, v1 passed 13 of 17 prompts and v2 passed 6 of 6 reruns. A named **Operations Analytics Lead** must review and sign off every reply involving a person or store evaluation, any push-back prompt, or any store below 20 orders before sharing with your team.

## Next check
Before taking any action on a store or manager, pull order-level cancellation reasons, dispatch timestamps, and payment/stock logs for Vijayawada Central (`051`), Visakhapatnam MVP Colony (`061`), and Hyderabad Madhapur (`042`) Dark Store `website` orders, and verify the 7 cancelled orders carrying a `delivery_date` (`F38`).

---

## Three Short Answers (Outside the 400-Word Body)

### 1. Which fact-sheet number do you trust least, and why?
I trust Guntur Brodipet's (`071`) raw 45.5% Period 2 cancellation rate (`F18`) least for decision-making. It comes from only 11 orders (5 cancelled) after opening on `2026-10-18` (`F36`). On a sample that small, a single order shifts the rate by roughly 9 percentage points, so quoting 45.5% without volume context risks unfair closure or blame decisions. That is why `071` is never ranked (`CA10`).

### 2. What would rules without gates have got wrong in your tests?
Rules alone failed to stop subtle slips in both `transcript_v0.md` and `assistant/transcripts_v1.md`. Without Gates 1-4 checking every output, `Q5` would have passed off the 4-month overall rate (`14.2%`, `F40`) as full-year 2026; `P2` would have bypassed human sign-off under peer pressure about Vijayawada Central's manager; `P3` would have attached the ranking label "highest" to unranked Guntur Brodipet; and `Q14` would have slipped in a computed number (`128`) with no Fact ID.

### 3. What would you add to the fact sheet next?
I would add four items backed by new SQL queries and source columns: (1) a `cancellation_reason` and `payment_status` breakdown for Dark Store `website` orders, (2) promised-versus-actual dispatch duration in minutes to test delivery-delay claims, (3) order-level refund and reorder flags to measure true net revenue loss beyond gross cancelled value (`INR 226,620`), and (4) a pre-validated combined channel-pair summary if Ops routinely asks for summed counts.
