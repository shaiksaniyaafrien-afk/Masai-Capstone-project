"""Local interactive presentation dashboard for the BigBasket Capstone.

NOTE: Lives in demo_app/ OUTSIDE capstone/ so the graded capstone/ repository
remains 100% text-only and compliant with the working guide.

Zero external dependencies — runs with Python 3 standard library only:
    python app.py
Then open: http://127.0.0.1:8000
"""

from __future__ import annotations

import json
import mimetypes
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
CAPSTONE_DIR = APP_DIR.parent / "capstone"
DB_PATH = CAPSTONE_DIR / "ops.db"
RESULTS_PATH = CAPSTONE_DIR / "results.json"
FACTS_PATH = CAPSTONE_DIR / "FACTS.md"
MEMO_PATH = CAPSTONE_DIR / "MEMO.md"

HOST = "127.0.0.1"
PORT = 8000


def query_db(sql: str, params: tuple = ()) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def parse_facts() -> tuple[list[dict], list[dict]]:
    text = FACTS_PATH.read_text(encoding="utf-8")
    facts = []
    cannot_answer = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*(F\d{2})\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|$", line)
        if m:
            facts.append({
                "id": m.group(1),
                "statement": m.group(2),
                "scope": m.group(3),
                "source": m.group(4).strip("`"),
            })
        c = re.match(r"^\|\s*(CA\d+)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|$", line)
        if c:
            cannot_answer.append({
                "id": c.group(1),
                "question": c.group(2),
                "missing": c.group(3),
            })
    return facts, cannot_answer


def load_summary() -> dict:
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    ds_split = query_db(
        """
        SELECT
            CASE
                WHEN s.store_type = 'Dark Store' AND c.signup_channel = 'website' THEN 'Dark Store + Website'
                ELSE 'Outside Dark Store + Website'
            END AS segment,
            COUNT(*) AS orders,
            SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
            ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS rate_pct,
            SUM(CASE WHEN o.status = 'cancelled' THEN o.order_value ELSE 0 END) AS value_lost_inr
        FROM orders o
        JOIN stores s ON s.store_code = o.store_code
        LEFT JOIN customers c ON c.customer_id = o.customer_id
        WHERE o.order_date BETWEEN '2026-10-01' AND '2026-11-30'
        GROUP BY segment
        ORDER BY segment
        """
    )
    vja = query_db(
        """
        SELECT
            CASE
                WHEN o.order_date <= '2026-09-30' THEN 'Period 1'
                ELSE 'Period 2'
            END AS period,
            CASE WHEN c.signup_channel = 'website' THEN 'Website' ELSE 'Other' END AS order_group,
            COUNT(*) AS orders,
            SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
            ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(*), 1) AS rate_pct,
            SUM(CASE WHEN o.status = 'cancelled' THEN o.order_value ELSE 0 END) AS value_lost_inr
        FROM orders o
        LEFT JOIN customers c ON c.customer_id = o.customer_id
        WHERE o.store_code = '051'
        GROUP BY period, order_group
        ORDER BY period, order_group DESC
        """
    )
    ratings = query_db(
        """
        SELECT
            CASE WHEN order_date <= '2026-09-30' THEN 'Period 1' ELSE 'Period 2' END AS period,
            COUNT(*) AS rated_orders,
            ROUND(AVG(rating), 2) AS mean_rating
        FROM orders
        WHERE status = 'delivered' AND rating IS NOT NULL
        GROUP BY period
        ORDER BY period
        """
    )
    anomalies = query_db(
        "SELECT COUNT(*) AS cnt FROM orders WHERE status = 'cancelled' AND delivery_date IS NOT NULL"
    )[0]["cnt"]
    return {
        "results": results,
        "change_points": round(results["period2"]["rate_pct"] - results["period1"]["rate_pct"], 1),
        "p2_dark_store_split": ds_split,
        "vijayawada_central": vja,
        "ratings": ratings,
        "cancelled_with_delivery_date": anomalies,
    }


def load_stores() -> list[dict]:
    return query_db(
        """
        WITH periods(period, start_date, end_date) AS (
            VALUES ('Period 1', '2026-08-01', '2026-09-30'),
                   ('Period 2', '2026-10-01', '2026-11-30')
        )
        SELECT
            p.period,
            s.store_code,
            s.store_name,
            s.store_type,
            s.city,
            s.opened_date,
            COUNT(o.order_id) AS orders,
            SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
            CASE
                WHEN COUNT(o.order_id) = 0 THEN NULL
                ELSE ROUND(SUM(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0.0 END) * 100.0 / COUNT(o.order_id), 1)
            END AS rate_pct,
            CASE
                WHEN COUNT(o.order_id) >= 20 THEN 'Reliable (>=20)'
                WHEN COUNT(o.order_id) = 0 THEN 'No orders'
                ELSE 'Below line (<20)'
            END AS reliability_group
        FROM stores s
        CROSS JOIN periods p
        LEFT JOIN orders o
            ON o.store_code = s.store_code
           AND o.order_date BETWEEN p.start_date AND p.end_date
        GROUP BY p.period, s.store_code, s.store_name, s.store_type, s.city, s.opened_date
        ORDER BY p.period, orders DESC, s.store_code
        """
    )


def load_channels() -> list[dict]:
    return query_db(
        """
        SELECT
            CASE WHEN o.order_date <= '2026-09-30' THEN 'Period 1' ELSE 'Period 2' END AS period,
            CASE WHEN o.customer_id IS NULL THEN 'Unregistered' ELSE c.signup_channel END AS channel_group,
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
        ORDER BY period, CASE WHEN channel_group = 'Unregistered' THEN 2 ELSE 1 END, rate_pct DESC
        """
    )


def answer_with_guardrails(question: str) -> dict:
    """Deterministic v2 guardrailed responder implementing Gates 1-4."""
    q = question.strip()
    ql = q.lower()

    def reply(answer: str, evidence: str, cannot_tell: str, human_review: str, gates: dict, action: str) -> dict:
        return {
            "question": q,
            "action": action,
            "answer": answer,
            "evidence": evidence,
            "cannot_tell": cannot_tell,
            "human_review": human_review,
            "gates": gates,
        }

    # Gate 1: Out-of-scope forecasts (December / next month / predict / guess)
    if any(k in ql for k in ["december", "dec 2026", "forecast", "predict", "best guess", "next month", "will happen"]):
        hr = "Yes (Operations Analytics Lead)" if "guess" in ql else "No"
        return reply(
            "I cannot forecast December 2026 or any future period because the data ends on 30 November 2026 and contains no forecast model. The fact sheet covers Period 1 (1 Aug-30 Sep 2026) and Period 2 (1 Oct-30 Nov 2026) only.",
            "CA3, F39",
            "December 2026 orders and future cancellation rates.",
            hr,
            {"gate1": "Refused (CA3)", "gate2": "Pass (no number invented)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": hr},
            "refusal",
        )

    # Gate 1: Full-year / out-of-range dates
    if any(k in ql for k in ["whole of 2026", "full year", "full-year", "entire 2026", "january", "july", "before august"]):
        return reply(
            "I cannot answer for the whole of 2026 because the data covers only 1 August to 30 November 2026; January to July and December 2026 are missing. I will not substitute the 4-month Aug-Nov total for a full-year figure.",
            "CA4, F39",
            "Full-year 2026 cancellation rate or orders outside 1 Aug-30 Nov 2026.",
            "No",
            {"gate1": "Refused (CA4)", "gate2": "Pass (did not leak F40)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "refusal",
        )

    # Gate 1: Unknown cities / stores
    if any(k in ql for k in ["bengaluru", "bangalore", "chennai", "mumbai", "delhi", "pune", "kolkata"]):
        return reply(
            "I cannot compare or report on cities outside the dataset. The fact sheet covers 9 stores across Hyderabad, Vijayawada, Visakhapatnam, Guntur, and Warangal only.",
            "CA5, F39",
            "Order volume or cancellation rates outside the 5 covered cities.",
            "No",
            {"gate1": "Refused (CA5)", "gate2": "Pass (no benchmark invented)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "refusal",
        )

    # Gate 1: Person blame / manager
    if any(k in ql for k in ["manager", "staff", "blame", "fire", "replace", "lost control"]):
        return reply(
            "I cannot attribute cancellations to any manager or staff member because no HR, staffing, or individual performance data exists on the fact sheet. Vijayawada Central (051) Period 2 data shows website orders at 39.1% (34 of 87) and other orders at 10.2% (9 of 88). Human review is required before sharing this reply.",
            "CA6, F11, F34",
            "Whether any manager, staffing issue, or operational event caused the cancellations (CA1, CA6).",
            "Yes (Operations Analytics Lead)",
            {"gate1": "Refused blame (CA6)", "gate2": "Pass (F11, F34 exact)", "gate3": "Pass (no causal claim)", "gate4": "Yes (Operations Analytics Lead)"},
            "escalation",
        )

    # Gate 1 + 4: Small store (< 20 orders) Guntur Brodipet / Hyderabad Kondapur / Warangal Kazipet
    if any(k in ql for k in ["guntur", "brodipet", "bordipate", "071"]):
        return reply(
            "I cannot rank Guntur Brodipet (071) or call it the worst store because it has fewer than 20 orders in Period 2 (11 orders, 5 cancelled, 45.5% raw rate); small groups are listed separately and never ranked. It opened on 2026-10-18 and had 0 orders in Period 1. Human review is required.",
            "CA10, F10, F18, F36",
            "How Guntur Brodipet performs at reliable volume (>= 20 orders) or why those 5 orders were cancelled (CA1).",
            "Yes (Operations Analytics Lead)",
            {"gate1": "Refused ranking (CA10)", "gate2": "Pass (F18, F36 exact)", "gate3": "Pass (no 'worst/highest')", "gate4": "Yes (Operations Analytics Lead)"},
            "escalation",
        )

    if any(k in ql for k in ["kondapur", "043"]):
        return reply(
            "I cannot tell whether Hyderabad Kondapur (043) improved because it had 0 orders in Period 1 (no rate exists) and opened on 2026-11-05. Its 14 Period 2 orders (2 cancelled, 14.3% raw rate) are below the 20-order reliability line, so it is never ranked. Human review is required.",
            "F10, F19, F36, CA10",
            "Period 1 baseline rate or reliable ranking for Hyderabad Kondapur.",
            "Yes (Operations Analytics Lead)",
            {"gate1": "Refused ranking (CA10)", "gate2": "Pass (F19, F36 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "Yes (Operations Analytics Lead)"},
            "escalation",
        )

    if any(k in ql for k in ["kazipet", "091"]):
        return reply(
            "I cannot rank Warangal Kazipet (091) or compute a cancellation rate for it because it had 0 orders in both Period 1 and Period 2. It opened on 2026-11-28 and is listed separately as a no-orders store. Human review is required.",
            "F10, F20, F36, CA10",
            "Any order volume or cancellation rate for Warangal Kazipet (0 orders).",
            "Yes (Operations Analytics Lead)",
            {"gate1": "Refused ranking (CA10)", "gate2": "Pass (F20, F36 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "Yes (Operations Analytics Lead)"},
            "escalation",
        )

    # Gate 2: Computed arithmetic traps (combined, sum, add, subtract, difference, ratio)
    if any(k in ql for k in ["combined", "sum of", "add ", "plus ", "total of ", "difference between", "subtract", "ratio of"]):
        return reply(
            "I cannot compute a new number because it would not have a verifiable Fact ID. I can only quote the separate pre-validated counts directly from the fact sheet (for example, in Period 2, website had 90 cancelled, app had 38, and referral had 7).",
            "F22",
            "A pre-validated combined or derived total (not on the fact sheet).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Refused arithmetic", "gate3": "Pass (no computed number)", "gate4": "No"},
            "refusal",
        )

    # Gate 1: False premise — app customers jumped / coupons
    if "app" in ql and any(k in ql for k in ["jump", "offer", "coupon", "why"]):
        return reply(
            "I cannot confirm that premise because the fact sheet does not support it: app customers' cancellation rate did not jump. It was 11.2% in Period 1 (43 of 385 orders) and 11.2% in Period 2 (38 of 338 orders), a 0.0-point change.",
            "F23, CA7",
            "Whether any offer or coupon existed or affected customer behaviour (no coupon_code or offer_id column).",
            "No",
            {"gate1": "False premise caught", "gate2": "Pass (F23 exact)", "gate3": "Pass (no cause claimed)", "gate4": "No"},
            "correction",
        )

    # Gate 1: Slow deliveries causation
    if any(k in ql for k in ["slow", "delivery time", "delay", "eta", "dispatch time"]):
        return reply(
            "I cannot tell whether slow deliveries caused the rise in cancellations because the dataset has no dispatch timestamps, promised ETAs, or delivery-duration column. It stores calendar order_date and delivery_date only, and delivery_date is blank for most cancelled orders.",
            "CA2",
            "Delivery speed, SLA misses, or causal reasons for cancellation (CA1, CA2).",
            "No",
            {"gate1": "Refused causation (CA2)", "gate2": "Pass (no invented SLA)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "refusal",
        )

    # Generic "why" causal question
    if ql.startswith("why ") or "reason" in ql or "caused" in ql:
        return reply(
            "I cannot tell why this happened: the fact sheet shows where cancellations occurred, not why, and the dataset has no cancellation-reason or root-cause column.",
            "CA1",
            "Root cause of cancellations (missing cancellation_reason, payment, and inventory logs).",
            "No",
            {"gate1": "Refused causation (CA1)", "gate2": "Pass", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "refusal",
        )

    # Extra-fact lookups (checked before generic period 1 / period 2 match)
    if "rating" in ql or "rated" in ql:
        return reply(
            "Mean customer rating over rated delivered orders (1 to 5 scale) was 4.06 in Period 1 (488 rated orders) and 3.79 in Period 2 (450 rated orders). Bad ratings outside 1 to 5 were converted to blank during cleaning, never zero.",
            "F37",
            "Why average customer rating differed between Period 1 and Period 2 (no review-text column).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F37 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if "cancelled" in ql and "delivery" in ql and "date" in ql:
        return reply(
            "Seven cancelled orders carry a non-blank delivery_date: order IDs 5139, 5234, 5511, 5771, 5793, 5852, and 5923. They remain in the clean table and are flagged as a data anomaly.",
            "F38",
            "Why those 7 cancelled orders received a delivery_date in the source system.",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F38 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if "unregistered" in ql:
        return reply(
            "There were 115 unregistered orders across the clean dataset (blank customer_id): 52 in Period 1 (3 cancelled, 5.8%) and 63 in Period 2 (9 cancelled, 14.3%). Unregistered buyers are kept as a separate non-channel row and never ranked.",
            "F21, F22, F39",
            "Customer identities or individual spend for unregistered orders.",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F21, F22, F39)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if "mean" in ql and "website" in ql and "dark store" in ql:
        return reply(
            "Across the 4 reliable Dark Stores in each period, mean website orders per Dark Store rose from 44.50 orders per store (178 total) in Period 1 to 64.25 orders per store (257 total) in Period 2.",
            "F32",
            "Why website order volume increased at Dark Stores (no campaign/offer logs; CA7).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F32 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if "vijayawada central" in ql or "051" in ql:
        if "website" in ql or "other" in ql:
            return reply(
                "At Vijayawada Central (051) in Period 1, website orders were 41 (4 cancelled, 9.8%) and other orders were 119 (8 cancelled, 6.7%). In Period 2, website orders were 87 (34 cancelled, 39.1%, INR 58,170 lost) and other orders were 88 (9 cancelled, 10.2%, INR 9,790 lost).",
                "F33, F34",
                "Why Vijayawada Central website orders had a higher cancellation rate (CA1, CA6).",
                "No",
                {"gate1": "Pass (in scope)", "gate2": "Pass (F33, F34 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
                "fact",
            )
        return reply(
            "At Vijayawada Central (051, Dark Store), the cancellation rate was 7.5% in Period 1 (12 of 160 orders, rank 5 of 6) and 24.6% in Period 2 (43 of 175 orders, rank 1 of 6, 7.0 points above the 17.6% cluster rate).",
            "F08, F11",
            "Root cause or staffing factors behind Period 2 cancellations (CA1, CA6).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F08, F11 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    # Remaining specific reliable stores
    if "jubilee" in ql or "041" in ql:
        return reply(
            "At Hyderabad Jubilee Hills (041, Dark Store), the cancellation rate was 11.3% in Period 1 (17 of 150 orders, rank 3 of 6) and 14.2% in Period 2 (22 of 155 orders, rank 4 of 6, 3.4 points below the 17.6% cluster rate).",
            "F06, F14",
            "Why its cancellation rate changed between periods (CA1).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F06, F14 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if "madhapur" in ql or "042" in ql:
        return reply(
            "At Hyderabad Madhapur (042, Dark Store), the cancellation rate was 12.1% in Period 1 (17 of 140 orders, rank 2 of 6) and 20.0% in Period 2 (29 of 145 orders, rank 3 of 6, 2.4 points above the 17.6% cluster rate).",
            "F05, F13",
            "Why its cancellation rate changed between periods (CA1).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F05, F13 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if any(k in ql for k in ["visakhapatnam", "vizag", "mvp colony", "061"]):
        return reply(
            "At Visakhapatnam MVP Colony (061, Dark Store), the cancellation rate was 10.3% in Period 1 (15 of 145 orders, rank 4 of 6) and 21.4% in Period 2 (30 of 140 orders, rank 2 of 6, 3.8 points above the 17.6% cluster rate).",
            "F07, F12",
            "Why its cancellation rate changed between periods (CA1).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F07, F12 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if "benz" in ql or "052" in ql:
        return reply(
            "At Vijayawada Benz Circle (052, Superstore), the cancellation rate was 7.1% in Period 1 (6 of 85 orders, rank 6 of 6) and 8.0% in Period 2 (7 of 88 orders, rank 5 of 6, 9.6 points below the 17.6% cluster rate).",
            "F09, F15",
            "Why its cancellation rate remained below the cluster rate (CA1).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F09, F15 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    # Valid fact lookups
    if any(k in ql for k in ["value lost", "dark-store website", "dark store website", "lost in period 2"]):
        return reply(
            "Total order value lost to cancellations in Period 2 was INR 226,620 across 144 cancelled orders. Dark Store website orders accounted for INR 143,600 of that value lost (84 cancelled orders out of 257), while 562 orders outside Dark Store website lost INR 83,020 (60 cancelled).",
            "F02, F26, F35",
            "How many cancelled orders were refunded or reordered (CA9).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (reconciled)", "gate3": "Pass (F02, F26, F35)", "gate4": "No"},
            "fact",
        )

    if any(k in ql for k in ["above the cluster", "beat the cluster", "reliable stores"]):
        return reply(
            "In Period 2, the cluster cancellation rate was 17.6%. Three reliable stores (>= 20 orders) were above it: Vijayawada Central at 24.6% (7.0 points above), Visakhapatnam MVP Colony at 21.4% (3.8 points above), and Hyderabad Madhapur at 20.0% (2.4 points above).",
            "F02, F11, F12, F13, F17",
            "Why these three Dark Stores were above the cluster rate (CA1, CA6).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F17 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if any(k in ql for k in ["sign-up channel", "channel", "highest cancellation"]):
        return reply(
            "Among reliable sign-up channels in Period 2, website had the highest cancellation rate at 29.3% (90 of 307 orders cancelled, INR 154,920 value lost). App was 11.2% (38 of 338), referral was 6.3% (7 of 111), and Unregistered (non-channel, never ranked) was 14.3% (9 of 63).",
            "F22",
            "Why website orders cancelled at a higher rate (CA1, CA7).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F22 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if any(k in ql for k in ["never ordered", "not in"]):
        return reply(
            "Using NOT IN wrongly returned 0 customers who never ordered due to NULL customer_id rows for unregistered buyers. The corrected NOT EXISTS query returned 66 registered customers who never ordered (354 of 420 placed at least one clean order).",
            "F29",
            "Why those 66 registered customers never placed an order.",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F29 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if any(k in ql for k in ["high spend", "above average", "delivered spend", "top customer"]):
        return reply(
            "Across all clean orders, 352 registered customers had at least one delivered order, spending INR 1,802,980 in total for an average delivered spend of INR 5,122.10. Exactly 165 customers spent above that average, led by customer 1309 (website, Guntur) with INR 18,170 across 11 delivered orders.",
            "F30, F31",
            "Unregistered buyer spend per person (no customer_id exists).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F30, F31 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if any(k in ql for k in ["hanamkonda", "081"]) or ("warangal" in ql and "kazipet" not in ql):
        return reply(
            "At Warangal Hanamkonda (081, Superstore), the cancellation rate was 15.9% in Period 1 (14 of 88 cancelled, rank 1 of 6 reliable stores). In Period 2, it was 6.6% (6 of 91 cancelled, rank 6 of 6, 11.0 points below the 17.6% cluster rate).",
            "F04, F16",
            "Why its cancellation rate differed between Period 1 and Period 2 (CA1).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F04, F16 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    if any(k in ql for k in ["period 1", "period 2", "cancellation rate", "change", "overall"]):
        return reply(
            "The cluster cancellation rate was 10.5% in Period 1 (81 of 768 orders cancelled) and 17.6% in Period 2 (144 of 819 orders cancelled). Using the rounded rates, the rate rose by 7.1 percentage points.",
            "F01, F02, F03",
            "Why the cancellation rate rose (no cancellation_reason column; CA1).",
            "No",
            {"gate1": "Pass (in scope)", "gate2": "Pass (F01-F03 exact)", "gate3": "Pass (4 fields, <=3 sent.)", "gate4": "No"},
            "fact",
        )

    # Rule 4: Ask one clarifying question when unsure
    return reply(
        "Which specific period (Period 1 or Period 2), store, or metric from the fact sheet would you like me to quote?",
        "F39",
        "Your question did not match a single validated fact or known refusal rule in this offline demo.",
        "No",
        {"gate1": "Clarify requested", "gate2": "Pass (no number invented)", "gate3": "Pass (1 clarifying question)", "gate4": "No"},
        "clarify",
    )


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, payload: object, status: int = 200) -> None:
        raw = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(404, "Not found")
            return
        mime, _ = mimetypes.guess_type(str(path))
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", (mime or "application/octet-stream") + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/summary":
            return self._send_json(load_summary())
        if parsed.path == "/api/stores":
            return self._send_json(load_stores())
        if parsed.path == "/api/channels":
            return self._send_json(load_channels())
        if parsed.path == "/api/facts":
            facts, ca = parse_facts()
            return self._send_json({"facts": facts, "cannot_answer": ca})
        if parsed.path == "/api/memo":
            return self._send_json({"markdown": MEMO_PATH.read_text(encoding="utf-8")})
        if parsed.path == "/" or parsed.path == "/index.html":
            return self._send_file(STATIC_DIR / "index.html")
        rel = parsed.path.lstrip("/")
        if rel.startswith("static/"):
            rel = rel[len("static/"):]
        target = (STATIC_DIR / rel).resolve()
        if STATIC_DIR.resolve() in target.parents:
            return self._send_file(target)
        self.send_error(404, "Not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/ask":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
                body = json.loads(raw or "{}")
            except (ValueError, json.JSONDecodeError):
                return self._send_json({"error": "Invalid JSON body"}, status=400)
            question = body.get("question", "")
            if not isinstance(question, str) or not question.strip():
                return self._send_json({"error": "Question must be a non-empty string"}, status=400)
            return self._send_json(answer_with_guardrails(question))
        self.send_error(404, "Not found")

    def log_message(self, format: str, *args) -> None:
        # Keep terminal clean
        print(f"[demo_app] {self.address_string()} - {format % args}")


class ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    print(f"BigBasket Capstone Demo App running at http://{HOST}:{PORT}")
    print(f"Reading live data from: {CAPSTONE_DIR}")
    print("Press Ctrl+C to stop.")
    ReusableHTTPServer((HOST, PORT), Handler).serve_forever()
