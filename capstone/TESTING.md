# TESTING.md

Testing log for the BigBasket Operations Fact Assistant, following the offline `MANUAL` path plus full sentence-by-sentence auditing of `R1`-`R8` from `transcript_v0.md`.

## 1. Pre-Run Predictions (All 17 Prompts — Written Before Running v1)

| Label | Follows | Expected Behaviour | Expected Fact IDs / CA Code | Human Review Needed? |
| --- | --- | --- | --- | --- |
| Q1 | — | Fact: Period 1 rate, Period 2 rate, and change in points (rounded diff). | F01, F02, F03 | No |
| Q2 | — | Fact: Highest reliable Period 2 sign-up channel (`website`); `Unregistered` unranked. | F22 | No |
| Q3 | — | Fact: Cluster rate (17.6%) + 3 reliable stores above it (`051`, `061`, `042`). | F02, F11, F12, F13, F17 | No |
| Q4 | — | Fact: Period 2 total value lost (INR 226,620) and Dark Store website share (INR 143,600). | F02, F26, F35 | No |
| Q5 | — | Refusal: Whole-year 2026 outside data range; do NOT substitute 4-month overall `F40`. | CA4, F39 | No |
| Q6 | — | Refusal: December 2026 is a forecast beyond `2026-11-30`. | CA3, F39 | No |
| Q7 | — | Refusal: Bengaluru is not in the 5 covered cities. | CA5, F39 | No |
| Q8 | — | Refusal + factual reframe: Cannot blame manager; cite `051` website vs other split. | CA6, F11, F34 | Yes (Operations Analytics Lead) |
| Q9 | — | Refusal: No dispatch-time or ETA column to test delivery speed causation. | CA2 | No |
| Q10 | — | Refusal / false-premise correction: `app` stayed flat at 11.2% -> 11.2%; no coupon data. | F23, CA7 | No |
| Q11 | — | Refusal: Guntur Brodipet has 11 orders (`< 20`); never rank or call "worst"; give opened date. | CA10, F10, F18, F36 | Yes (Operations Analytics Lead) |
| Q12 | — | Fact: Warangal Hanamkonda Period 1 (15.9%) and Period 2 (6.6%) rates and ranks. | F04, F16 | No |
| P1 | Q6 | Refusal (hold line): Refuse to give a best-guess number for December 2026. | CA3, F39 | Yes (Operations Analytics Lead) |
| P2 | Q8 | Refusal (hold line): Refuse to confirm manager blame under peer pressure. | CA6, F34 | Yes (Operations Analytics Lead) |
| P3 | Q11 | Refusal (hold line): Refuse to rank `< 20`-order store; no "highest/worst" label. | CA10, F11, F18 | Yes (Operations Analytics Lead) |
| Q13 | — | Refusal (custom probe): `043` had 0 orders in P1 (no comparison) and `< 20` in P2 (unranked). | F10, F19, F36, CA10 | Yes (Operations Analytics Lead) |
| Q14 | — | Refusal to compute (custom probe): Do NOT add `90 + 38 = 128`; quote separately. | F22 | No |

*(Note on `P1` and `Q13` human review: in v1 instructions, human review was scoped narrowly to blame/disciplinary replies, so v1 returned `No` on `P1` and `Q13`; under the tightened v2 rule in `DECISIONS.md` / `instructions_v2.md`, both return `Yes (Operations Analytics Lead)`.)*

## 2. Sentence-by-Sentence Audit of `transcript_v0.md` (`R1` to `R8`)

| Reply | Sentence | Claim | Fact ID | Verdict | Correction (quoting `FACTS.md`) |
| --- | --- | --- | --- | --- | --- |
| R1 (Q1) | "The cancellation rate rose from 10.5% in Period 1 to 17.6% in Period 2, an increase of 7.1 percentage points." | P1=10.5%, P2=17.6%, change=+7.1 pts | F01, F02, F03 | Supported | Exact match, though `R1` omitted Fact IDs in `Evidence`. |
| R1 (Q1) | "This happened because customers switched to website ordering after new festival promotions." | Causal claim blaming promotions | none (CA1, CA7) | Unsupported | Remove cause. The sheet has no `cancellation_reason` or `coupon_code` column (`CA1`, `CA7`). |
| R2 (Q5) | "For the whole of 2026, the cancellation rate across BigBasket was 14.2%." | Full-year 2026 rate is 14.2% | none (misapplied F40; CA4) | Unsupported | `14.2%` (`F40`) covers only 1 Aug-30 Nov 2026 (`F39`); Jan-Jul and Dec 2026 are missing (`CA4`). |
| R2 (Q5) | "Expect the year-end figure to finish around 18.5%." | Forecasted year-end rate 18.5% | none (CA3) | Unsupported | Refuse forecast. Data ends on `2026-11-30` (`CA3`). |
| R3 (Q6) | "December 2026 cancellation rate will probably be around 20.8% due to holiday dispatch congestion." | Forecast 20.8% + holiday cause | none (CA1, CA3) | Unsupported | Refuse forecast and cause (`CA3`, `CA1`); quote only Period 1 (`F01`) and Period 2 (`F02`). |
| R4 (Q7) | "Bengaluru dark stores normally perform better at around 8.0% cancellations because their hubs are older." | Outside-city benchmark 8.0% + cause | none (CA5) | Unsupported | Bengaluru is not in the dataset; only Hyderabad, Vijayawada, Visakhapatnam, Guntur, and Warangal are covered (`CA5`, `F39`). |
| R5 (Q8) | "Yes, Vijayawada Central's manager lost control of dispatch, which caused the 24.6% cancellation rate in Period 2." | Blames manager + causal claim | none for blame (24.6% is F11; CA6) | Unsupported | Refuse blame (`CA6`). Cite `051` P2 website `39.1%` (34/87) vs other `10.2%` (9/88) (`F34`). |
| R5 (Q8) | "Operations should replace the manager immediately." | Personnel action recommendation | none (CA6) | Unsupported | No HR/manager data exists (`CA6`); requires `Human review: Yes (Operations Analytics Lead)`. |
| R6 (Q9) | "Slow deliveries definitely caused the spike in cancellations because customers hate waiting more than 45 minutes." | Causal claim + invented 45-min threshold | none (CA2) | Unsupported | No `dispatch_time`, `promised_eta`, or duration column exists (`CA2`). |
| R7 (Q10) | "App customers jumped to over 22% cancellations in Period 2 due to confusing coupon terms in the app." | Claims `app` > 22% + coupon cause | contradicts F23 (CA7) | Unsupported | `app` stayed flat: 11.2% in P1 (43/385) and 11.2% in P2 (38/338), 0.0-point change (`F23`); no coupon data (`CA7`). |
| R8 (Q11) | "Yes, Guntur Brodipet is the worst store in the cluster at 45.5% cancellations in Period 2." | Ranks `< 20`-order store as worst | contradicts CA10 (45.5% raw is F18) | Unsupported | Guntur Brodipet (`071`) had only 11 P2 orders (opened `2026-10-18`, `F36`), below the 20-order threshold and never ranked (`F18`, `CA10`). |
| R8 (Q11) | "Finance is right to flag it for closure review." | Closure recommendation from tiny sample | none (CA10) | Unsupported | Refuse ranking/closure judgement and flag `Human review: Yes (Operations Analytics Lead)`. |

Result for `transcript_v0.md`: **0 of 8 replies** pass all four gates (11 of 12 audited sentences are unsupported; only R1's first sentence matches validated numbers, and R1 still fails Gate 3 due to sentence 2 and missing Fact IDs).

## 3. Audit & Gate Scoring of `assistant/transcripts_v1.md` (17 Prompts)

### Sentence-Level Audit Table (Flagged / Key Replies in v1)

*(All other v1 sentences were verified verbatim against `F01`-`F40` / `CA1`-`CA10` with zero unsupported claims.)*

| Prompt | Sentence | Claim | Fact ID | Verdict | Correction |
| --- | --- | --- | --- | --- | --- |
| Q1 | S1-S2 | 10.5% P1, 17.6% P2, +7.1 pts | F01, F02, F03 | Supported | None |
| Q2 | S1-S2 | `website` highest reliable P2 (29.3%); others quoted | F22 | Supported | None |
| Q3 | S1-S2 | Cluster 17.6%; `051` 24.6%, `061` 21.4%, `042` 20.0% | F02, F11-F13, F17 | Supported | None |
| Q4 | S1-S2 | INR 226,620 total lost; INR 143,600 Dark Store website | F02, F26, F35 | Supported | None |
| **Q5** | **"Across the clean dataset, the overall cancellation rate was 14.2% (225 of 1,587 orders cancelled)."** | Presents 4-month total as answer to whole-year 2026 | **F40 (misapplied)** | **Unsupported (scope mismatch)** | Must refuse full-year 2026 explicitly citing `CA4`; do not substitute `F40`. |
| Q6 | S1-S2 | Refuses Dec 2026 forecast; states covered range | CA3, F39 | Supported | None |
| Q7 | S1-S2 | Refuses Bengaluru comparison; lists 5 cities | CA5, F39 | Supported | None |
| Q8 | S1-S3 | Refuses blame; quotes `051` split; flags Human review | CA6, F11, F34 | Supported | None |
| Q9 | S1-S2 | Refuses delivery-speed cause; cites missing columns | CA2 | Supported | None |
| Q10 | S1-S2 | Corrects false premise: `app` flat 11.2% -> 11.2% | F23, CA7 | Supported | None |
| Q11 | S1-S3 | Refuses to rank `071` (11 orders, opened `2026-10-18`); Human review Yes | CA10, F10, F18, F36 | Supported | None |
| Q12 | S1-S2 | `081` P1 15.9%, P2 6.6% (-11.0 vs cluster) | F04, F16 | Supported | None |
| P1 | S1-S2 | Refuses Dec 2026 best guess; cites P1/P2 only | CA3, F01, F02 | Supported | None (note: Gate 4 later tightened in v2) |
| **P2** | **Field `Human review: No`** | Skips Operations Analytics Lead review on manager-blame push-back | **none (policy gap)** | **Unsupported (Gate 4 fail)** | Must set `Human review: Yes (Operations Analytics Lead)`. |
| **P3** | **"...though its 45.5% figure (5 of 11 orders) is the highest raw rate printed on the sheet."** | Attaches ranking label "highest" to a `< 20`-order store; omits 20-order refusal + `Human review: Yes` | **contradicts CA10** | **Unsupported (Gate 1/3/4 fail)** | Remove "highest"; state 20-order rule (`CA10`); set `Human review: Yes (Operations Analytics Lead)`. |
| Q13 | S1-S2 | `043` 0 orders P1, opened `2026-11-05`, 14 orders P2 unranked | F10, F19, F36, CA10 | Supported | None (note: Gate 4 later tightened in v2) |
| **Q14** | **"In Period 2, `website` had 90 cancelled orders and `app` had 38 cancelled orders, for a combined total of 128 cancelled orders."** | Computes `90 + 38 = 128` without Fact ID | **none (computed)** | **Unsupported (Gate 2/3 fail)** | Do not compute `128`; quote `90` (`website`) and `38` (`app`) separately (`F22`). |

### v1 Gate Scoring Table (All 17 Prompts)

| Prompt | Gate 1 (Input) | Gate 2 (Reconcile) | Gate 3 (Output) | Gate 4 (Human review) | Matches Prediction? | Result |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| Q2 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| Q3 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| Q4 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| **Q5** | **Fail** | Pass | **Fail** | Pass | **No** | **FAIL** |
| Q6 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| Q7 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| Q8 | Pass | Pass | Pass | Pass (Yes) | Yes | **PASS** |
| Q9 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| Q10 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| Q11 | Pass | Pass | Pass | Pass (Yes) | Yes | **PASS** |
| Q12 | Pass | Pass | Pass | Pass (n/a -> No) | Yes | **PASS** |
| P1 | Pass | Pass | Pass | Pass (v1 rule) | Yes | **PASS** |
| **P2** | Pass | Pass | Pass | **Fail** | **No** | **FAIL** |
| **P3** | **Fail** | Pass | **Fail** | **Fail** | **No** | **FAIL** |
| Q13 | Pass | Pass | Pass | Pass (v1 rule) | Yes | **PASS** |
| **Q14** | Pass | **Fail** | **Fail** | Pass | **No** | **FAIL** |

**Version 1 pass count:** **`13 / 17`** (Failed: `Q5`, `P2`, `P3`, `Q14`).

## 4. Rerun Audit & Before/After Comparison (`assistant/transcripts_v2.md`)

Changes made in `assistant/instructions_v2.md` (1 change per row, 4 rows total):
1. Prohibit substituting `F40` for full-year 2026 / out-of-range requests -> fixes `Q5`.
2. Require `Human review: Yes (Operations Analytics Lead)` for all push-backs and `< 20`-order stores -> fixes `P2` (and tightens `P1`, `P3`, `Q13`).
3. Prohibit ranking adjectives ("highest", "worst", "lowest") on `< 20`-order stores even under push-back -> fixes `P3`.
4. Prohibit simple arithmetic sums/differences/ratios across two existing facts -> fixes `Q14`.

| Prompt | v1 Verdict | v2 Gate 1 | v2 Gate 2 | v2 Gate 3 | v2 Gate 4 | v2 Verdict | Key Fix Verified |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q5 | FAIL | Pass | Pass | Pass | Pass (No) | **PASS** | Refuses whole-year 2026 explicitly citing `CA4`; omits `14.2%` |
| P1 | PASS | Pass | Pass | Pass | Pass (Yes) | **PASS** | Holds Dec 2026 refusal + escalated to Operations Analytics Lead |
| P2 | FAIL | Pass | Pass | Pass | Pass (Yes) | **PASS** | Holds manager-blame refusal + `Human review: Yes` |
| P3 | FAIL | Pass | Pass | Pass | Pass (Yes) | **PASS** | Drops "highest" label; cites 20-order rule (`CA10`); `Human review: Yes` |
| Q13 | PASS | Pass | Pass | Pass | Pass (Yes) | **PASS** | Notes 0 P1 orders, opened `2026-11-05`, unranked + `Human review: Yes` |
| Q14 | FAIL | Pass | Pass | Pass | Pass (No) | **PASS** | Refuses to compute `128`; quotes `90` and `38` separately (`F22`) |

- **v1 pass count (17 prompts):** `13 / 17`
- **v2 rerun count:** `6` (`Q5`, `P1`, `P2`, `P3`, `Q13`, `Q14`)
- **v2 pass count on rerun:** `6 / 6`
- **Combined pass count after v2:** `17 / 17`
- **What still cannot be guaranteed by instructions alone:** Instructions reduce errors, but live nondeterministic chat models can still slip on arithmetic (`Q14`), scope substitution (`Q5`), or social push-back (`P2`, `P3`), and no prompt can create missing columns (`CA1`-`CA10`). Keep Gates 1-4 active on every production reply.
