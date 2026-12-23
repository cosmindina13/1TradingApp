#!/usr/bin/env python3
"""S3-G8 — CHECKABILITY: can this rule be decided from the data we hold?

S3_FINAL.md (line 117) states the gate verbatim::

    G8 Checkability — 18 TESTABLE / 10 MIXED / 3 JUDGMENT;
    TESTABLE name concrete columns.

and the §5 field table (line ~137) types the field::

    checkability / predicate | TESTABLE|MIXED|JUDGMENT; typed over bars_1min/trades

This module is the classifier. It reads the 31 ``### R-`` records in
``miniend/rules/rulebook-v1.md`` and assigns each ONE class, then (for TESTABLE
and MIXED) names the concrete columns a predicate would read from the two
tables the gate scopes it to: ``trades`` (``perf.db``) and ``bars_1min``
(``replaydata.duckdb``). Every named column is checked against the live
read-only table header — a name that is not in the header is an ERROR, never
"close enough".

Classes
-------
``TESTABLE``
    Every trigger clause maps to a comparison over numeric columns we hold.
    If the predicate fired, the row it fires on exists in the data.
``MIXED``
    Something real and numeric is in the data (a column-backed clause, a
    proxy) but at least one trigger clause needs something we do NOT hold —
    the order book / DOM / heatmap, an ATR or swing level we don't store, or
    a judgment call the row cannot answer. The predicate is partial.
``JUDGMENT``
    No clause reduces to a query. The trigger is a discretionary read of a
    situation (e.g. "is this a hope trade?"), not a row.

The classification is EVIDENCE, not a fit to the plan's 18/10/3. The plan's
split is a forecast from before the DB headers were read; the real tally is
reported in ``tally`` and can differ. The classifier says why per rule in
``evidence``.

Column scoping: the gate says "typed over bars_1min/trades". Other tables in
the two DBs exist (``l2_snapshots_1sec``, ``bars_15sec``, ``rule_violations``,
…); where a clause would need one of those, the column is NOT counted as a
held column — it is recorded in ``notes`` as a "table not in scope" so the
reader sees what the proxy gap is. This keeps the gate's own scope honest.

Usage::

    python scripts/core/checkability.py           # tally + per-rule table
    python scripts/core/checkability.py --json    # full JSON (what gets written)
    python scripts/core/checkability.py --write   # write miniend/rules/checkability-v1.json

Read-only: never writes the rulebook, never touches a duckdb (read_only=True
only), never commits.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[2]
RULEBOOK = V2_ROOT / "miniend" / "rules" / "rulebook-v1.md"
OUT_JSON = V2_ROOT / "miniend" / "rules" / "checkability-v1.json"
PERF_DB = V2_ROOT / "data" / "duckdb" / "perf.db"
REPLAY_DB = V2_ROOT / "data" / "duckdb" / "replaydata.duckdb"

SCHEMA = "checkability-v1"
GATE = "S3-G8"
CLASSES = ("TESTABLE", "MIXED", "JUDGMENT")
PLAN_TALLY = {"TESTABLE": 18, "MIXED": 10, "JUDGMENT": 3}

#: The two tables the gate is typed over.  (Other tables exist; a column from
#: any other table is NOT a held column under this gate.)
SCOPED_TABLES = ("trades", "bars_1min")

#: Columns we know are NOT in the scoped headers (kept for the notes/evidence
#: string only — never counted as a held column).  The headers are read live
#: below, so this list is documentation of intent, not a source of truth.
NOT_IN_SCOPE = {
    "dom": "order book / DOM / heatmap depth is not stored as a per-row column "
           "in trades or bars_1min (l2_snapshots_1sec exists but is not in the "
           "gate's scope and is not keyed to trades).",
    "atr": "no ATR column in trades or bars_1min; a predicate would have to "
           "derive it from bars_1min high/low over a window.",
    "swing": "no swing-point column; a predicate would have to derive swing "
             "highs/lows from bars_1min.",
}

# ── parsing (mirrors card_project.py / test_rulebook_schema.py) ─────────────

def _split_records(text: str) -> list[tuple[str, list[str]]]:
    lines = text.splitlines()
    heads = [i for i, line in enumerate(lines) if line.startswith("### R-")]
    bounds = heads + [len(lines)]
    out: list[tuple[str, list[str]]] = []
    for start, end in zip(bounds, bounds[1:]):
        rid = lines[start].split()[1]
        out.append((rid, lines[start:end]))
    return out


def _field(block: list[str], name: str) -> str:
    """The body of a ``**Field:**`` block, joined to one line."""
    try:
        i = next(k for k, line in enumerate(block) if line.startswith(name))
    except StopIteration:
        return ""
    rest = block[i].split(name, 1)[1].strip()
    parts = [rest] if rest else []
    j = i + 1
    while j < len(block) and block[j].strip() and not block[j].startswith("**"):
        parts.append(block[j].strip())
        j += 1
    return " ".join(p for p in parts if p)


# ── live headers (read-only) ────────────────────────────────────────────────

def _headers() -> dict[str, list[str]]:
    """Read the live column headers of the two scoped tables, read-only."""
    import duckdb  # local import: the test env may not need duckdb to parse

    out: dict[str, list[str]] = {}
    for db, table in ((PERF_DB, "trades"), (REPLAY_DB, "bars_1min")):
        if not db.is_file():
            raise SystemExit(f"missing db: {db}")
        con = duckdb.connect(str(db), read_only=True)
        try:
            rows = con.execute(f"DESCRIBE {table}").fetchall()
        finally:
            con.close()
        out[table] = [r[0] for r in rows]
    return out


def _qualified(columns: list[str], headers: dict[str, list[str]]) -> list[str]:
    """Validate each column against the scoped headers (pure helper).

    A name is accepted if it exists in one of the two scoped tables.  Returns
    the column list unchanged; raises if any name is unknown.
    """
    known: set[str] = set()
    for t in SCOPED_TABLES:
        known.update(headers[t])
    unknown = [c for c in columns if c not in known]
    if unknown:
        raise ValueError(f"unknown column(s) not in {SCOPED_TABLES}: {unknown}")
    return columns


# ── the classification table ─────────────────────────────────────────────────
#
# One entry per record.  ``columns`` are the concrete columns a predicate would
# read (validated against the live headers below).  ``predicate_sketch`` is the
# one-line shape of the query, in plain words — not SQL that runs.  ``evidence``
# says WHY this class, quoting the Trigger Conditions and pointing at the table
# header.

def _records() -> dict[str, dict]:
    """The classifier's per-record decision.  Populated from the rulebook text
    at import time only for the 31 ids; the mapping is the authored evidence."""
    return {
        "R-LIQ-01": {
            "class": "MIXED",
            "columns": ["low", "close", "high"],
            "predicate_sketch": (
                "bounce: bars_1min.low is a local floor (low < LAG(low,2) and "
                "low < LEAD(low,2)) and a later close bounces up off it; entry "
                "within 1 ATR of that level."
            ),
            "evidence": (
                "Trigger conditions are DOM/heatmap: 'Large bid liquidity visible "
                "on your DOM (green clusters)' — no DOM column exists. The "
                "bounce leg is price-only and queryable via low/close/high, "
                "so the class is MIXED, not JUDGMENT."
            ),
            "notes": ["dom", "atr"],
        },
        "R-LIQ-02": {
            "class": "MIXED",
            "columns": ["high", "close", "low"],
            "predicate_sketch": (
                "rejection: bars_1min.high is a local ceiling (high > LAG(high,2) "
                "and high > LEAD(high,2)) and a later close stalls/reverses "
                "below it; entry within 1 ATR of that level."
            ),
            "evidence": (
                "Mirror of R-LIQ-01: 'Large ask liquidity (red clusters)' is a "
                "DOM read (no column); the stall/reverse leg is price-only."
            ),
            "notes": ["dom", "atr"],
        },
        "R-LIQ-03": {
            "class": "JUDGMENT",
            "columns": [],
            "predicate_sketch": (
                "no row-level predicate: the trigger is 'visible as bright green/"
                "red bands on the heatmap' and 'walls that survive 2+ tests are "
                "stronger'. Nothing in trades or bars_1min carries order-book "
                "depth or wall identity; the record itself has no Data "
                "Parameters SQL (empty block)."
            ),
            "evidence": (
                "Trigger is a heatmap read of resting-order walls; bars_1min has "
                "no wall/depth column and the record has no query at all. "
                "JUDGMENT: the predicate would need a table we do not scope."
            ),
            "notes": ["dom"],
        },
        "R-LIQ-04": {
            "class": "TESTABLE",
            "columns": ["high", "low", "volume", "delta", "cvd", "close"],
            "predicate_sketch": (
                "regime label per bar-window: trending = 3+ consecutive higher "
                "highs/lows with volume > 1.5x avg and |cvd| slope > 0.5 over 10 "
                "bars; ranging = |cvd| < 50 and range 15-40 ticks; transition = "
                "range compression > 30%."
            ),
            "evidence": (
                "Every clause in the trigger is numeric on bars_1min: higher "
                "highs/lows (high, low), volume expansion (volume), sustained "
                "delta (delta), CVD slope/flat (cvd). The record's own Data "
                "Parameters carry the numbers. All six columns are in the header."
            ),
            "notes": [],
        },
        "R-LIQ-05": {
            "class": "TESTABLE",
            "columns": ["high", "low", "close", "volume", "vwap"],
            "predicate_sketch": (
                "key levels derived from bars_1min: overnight/yesterday high = "
                "MAX(high)/MIN(low) of the prior session; VWAP = SUM(volume*close)"
                "/SUM(volume) or the stored vwap; round numbers from close; entry "
                "within 1 ATR of any level."
            ),
            "evidence": (
                "Overnight/yesterday high/low are MAX(high)/MIN(low) over "
                "sessions — the record's own SQL says so; VWAP is a stored "
                "bars_1min column; round numbers are arithmetic on close. All "
                "columns held. (The 1-ATR tolerance still has to be derived, "
                "which is arithmetic, not a missing column.)"
            ),
            "notes": [],
        },
        "R-ENTRY-01": {
            "class": "TESTABLE",
            "columns": ["entry_time", "close", "open", "bucket"],
            "predicate_sketch": (
                "entry time falls inside a forming 1-min bar (entry_time < bar "
                "close time of the bucket containing it) and the bar closes "
                "against the trade's direction (close < open for a long)."
            ),
            "evidence": (
                "'The bar is still forming' / 'entering before close' is a time "
                "comparison: trades.entry_time vs the bars_1min bucket that "
                "contains it, plus the bar's close direction. Timestamps and "
                "prices are held."
            ),
            "notes": [],
        },
        "R-ENTRY-02": {
            "class": "TESTABLE",
            "columns": ["entry_price", "direction", "high", "low", "close", "vwap"],
            "predicate_sketch": (
                "trade direction vs trend: higher highs/lows over the last N "
                "bars (high, low) and entry_price vs VWAP; a long entered below "
                "a falling high/low sequence is misaligned."
            ),
            "evidence": (
                "Trigger defines uptrend/downtrend as higher highs/lows — high "
                "and low; 'entry direction matches the dominant movement' is "
                "trades.direction + entry_price; the record's own query is "
                "(entry - max(high_last_5_bars))/ATR. All columns held."
            ),
            "notes": [],
        },
        "R-ENTRY-03": {
            "class": "TESTABLE",
            "columns": ["close", "open", "bucket"],
            "predicate_sketch": (
                "count the 3+ consecutive closes moving one way before the entry "
                "bucket; a reversal bar is a close against the run. Entry against "
                "a 3+ bar run without a reversal bar = violation."
            ),
            "evidence": (
                "'Price has moved 3+ consecutive 1-min bars in one direction "
                "(3+ higher closes …)' is a pure close/open comparison over "
                "buckets. Exact trigger wording; no discretionary read."
            ),
            "notes": [],
        },
        "R-ENTRY-04": {
            "class": "TESTABLE",
            "columns": ["entry_price", "direction", "vwap", "close"],
            "predicate_sketch": (
                "trade side vs VWAP at entry: entry_price > vwap with direction "
                "'Short' (or entry_price < vwap with 'Long') by more than 1 ATR "
                "= misaligned."
            ),
            "evidence": (
                "'Price above VWAP = bullish bias — longs are favored' is a "
                "numeric compare of entry_price to bars_1min.vwap; direction is "
                "trades.direction. The stored vwap column is in the header."
            ),
            "notes": ["atr"],
        },
        "R-ENTRY-05": {
            "class": "TESTABLE",
            "columns": ["entry_price", "high", "low", "close"],
            "predicate_sketch": (
                "entry position inside the recent 5-bar range: (entry - "
                "max(high_last_5)) / range and (entry - min(low_last_5)) / range; "
                "middle of the range (> 0.5 from both edges) = poorly placed."
            ),
            "evidence": (
                "The record's own Data Parameters give (entry - max(high_last_5)) "
                "/ATR etc. entry_price, high, low, close are all held; the "
                "swing-point reference is derived from the same range."
            ),
            "notes": ["swing"],
        },
        "R-MGMT-01": {
            "class": "TESTABLE",
            "columns": ["mae_usd", "mfe_usd", "direction", "pnl_usd", "exit_type"],
            "predicate_sketch": (
                "per trade: mfe_usd / mae_usd < 1.0 (fighting), ~1.0 (coin flip), "
                "> 1.0 (riding); aggregate avg(mae_usd) vs avg(mfe_usd) by "
                "direction flags a structural problem."
            ),
            "evidence": (
                "'MAE >> MFE (ratio < 1.0)' is literally the two stored dollar "
                "columns mae_usd and mfe_usd; direction groups them. No proxy "
                "needed."
            ),
            "notes": [],
        },
        "R-MGMT-02": {
            "class": "MIXED",
            "columns": ["exit_type", "pnl_usd", "qty", "entry_price", "exit_price"],
            "predicate_sketch": (
                "graduated exits: exit_type distribution + per-fill pnl_usd; "
                "'first partial at target, rest drift to break-even' = exit_type "
                "ordering vs pnl_usd."
            ),
            "evidence": (
                "Exit-type distribution and pnl are rows (exit_type, pnl_usd, "
                "qty), but 'each partial has a defined target' / 'total beats "
                "what a single exit would yield' is a counterfactual the rows "
                "cannot answer. Partial column-backed — MIXED."
            ),
            "notes": [],
        },
        "R-MGMT-03": {
            "class": "TESTABLE",
            "columns": ["duration_sec", "pnl_usd", "direction", "exit_type"],
            "predicate_sketch": (
                "bucket trades.duration_sec into <10s / 10s-2m / 2-10m / >10m "
                "and compare avg(pnl_usd) across buckets (and by direction)."
            ),
            "evidence": (
                "Every threshold in the trigger ('< 10 sec', '10 sec - 2 min', "
                "'2 - 10 min', '> 10 min') is a duration bucket; duration_sec "
                "and pnl_usd are stored."
            ),
            "notes": [],
        },
        "R-MGMT-04": {
            "class": "MIXED",
            "columns": ["entry_price", "direction", "high", "low", "exit_type"],
            "predicate_sketch": (
                "stop distance = |entry_price - exit_price| on stop-outs and "
                "position vs swing high/low (high, low over N bars); '1-2 ATR' "
                "must be derived."
            ),
            "evidence": (
                "After the fact, the stop level is exit_price on exit_type='Stop' "
                "and a swing level is derivable from high/low — but the trade row "
                "does not STORE the bracket stop that was placed, and ATR is not "
                "a column. 'Too tight / too wide' is also judgment on the fill."
                "MIXED."
            ),
            "notes": ["swing", "atr"],
        },
        "R-MGMT-05": {
            "class": "MIXED",
            "columns": ["entry_price", "exit_price", "ticks", "exit_type"],
            "predicate_sketch": (
                "target distance = |target - entry_price| in ticks; target hit "
                "rate = count(exit_type='Target') — target level itself is not "
                "stored."
            ),
            "evidence": (
                "The record's own query keys on exit_type='Target' and target "
                "distance in ticks; exit_price/ticks exist, but the placed target "
                "price is not a column and 'near recent swing highs' is a derived "
                "structure. Partial — MIXED."
            ),
            "notes": ["swing"],
        },
        "R-MISTAKE-01": {
            "class": "MIXED",
            "columns": ["mae_usd", "mfe_usd", "entry_price", "direction", "high", "low"],
            "predicate_sketch": (
                "MAE/MFE < 1.0 AND entry far from the recent high/low (high, low) "
                "AND repeated large losses in one direction (pnl_usd)."
            ),
            "evidence": (
                "Detection half is numeric (mae_usd/mfe_usd ratio, entry vs "
                "recent extreme); 'entering against the dominant price movement' "
                "is a regime call the row cannot settle on its own. Mirror of "
                "R-ENTRY-02 — MIXED."
            ),
            "notes": ["swing"],
        },
        "R-MISTAKE-02": {
            "class": "TESTABLE",
            "columns": ["pnl_usd", "direction", "entry_time", "qty", "trade_num"],
            "predicate_sketch": (
                "consecutive same-direction losses: count trades where direction "
                "= prev direction AND pnl_usd < 0; gap between entry_time < 5 "
                "min; qty escalating."
            ),
            "evidence": (
                "Signature and detection are both row facts: direction, pnl_usd, "
                "entry_time gap, qty. The record's own SQL says the same. No "
                "DOM/discretion in the detection."
            ),
            "notes": [],
        },
        "R-MISTAKE-03": {
            "class": "TESTABLE",
            "columns": ["exit_type", "pnl_usd", "entry_time", "exit_time", "duration_sec"],
            "predicate_sketch": (
                "manual close bleed: exit_type = 'Close' with pnl_usd < 0; "
                "avg(pnl_usd) for exit_type='Close' should be near 0, not "
                "negative; count per session."
            ),
            "evidence": (
                "Detection is 'Close exits with negative P&L' — exactly two "
                "columns: exit_type and pnl_usd. The cost-per-trade is a derived "
                "average, not a missing column."
            ),
            "notes": [],
        },
        "R-MISTAKE-04": {
            "class": "TESTABLE",
            "columns": ["entry_time", "pnl_usd", "session_id", "trade_num"],
            "predicate_sketch": (
                "filter entry_time after 20:30 ET (= 01:30/02:30 UTC) and compare "
                "late trades' pnl_usd to the session's earlier pnl_usd; if "
                "session P&L was positive and late trades negative = tilt."
            ),
            "evidence": (
                "Detection is a timestamp filter (entry_time > 20:30 ET) plus "
                "pnl_usd sums grouped by session_id. All held; the ET→UTC "
                "conversion is the only arithmetic."
            ),
            "notes": [],
        },
        "R-LIQ-06": {
            "class": "TESTABLE",
            "columns": ["volume", "delta", "high", "low", "bucket"],
            "predicate_sketch": (
                "in 07:00-08:00 UTC: avg(volume) 3-5K, range (high-low) 20-30 "
                "ticks, delta mixed; compare against the 08:00 open volume."
            ),
            "evidence": (
                "Trigger names the numbers explicitly: 'Volume: 3-5K per 1-min "
                "bar', 'Range: 20-30 ticks', 'Delta: mixed', 'Time window: "
                "07:00-08:00 UTC'. All columns held; the record's SQL uses "
                "bars_1min.volume."
            ),
            "notes": [],
        },
        "R-LIQ-07": {
            "class": "TESTABLE",
            "columns": ["volume", "delta", "high", "low", "bucket"],
            "predicate_sketch": (
                "at 08:00-08:15 UTC: volume 15K+ (3-5x pre-London avg), delta "
                "sustained one sign, range expansion (high-low) sets the session "
                "extreme."
            ),
            "evidence": (
                "'Volume: 15K+ at 08:00', 'Delta: sustained directional flow', "
                "'Range expansion … sets session high/low', 'Time window: "
                "08:00-08:15 UTC' — all numeric on bars_1min columns."
            ),
            "notes": [],
        },
        "R-ENTRY-06": {
            "class": "TESTABLE",
            "columns": ["volume", "delta", "low", "high", "close", "bucket"],
            "predicate_sketch": (
                "at a session extreme: volume > 2x recent 10-bar avg AND "
                "|delta| > 2x recent 10-bar avg, delta opposite the recent trend; "
                "next 1-3 bars show absorption (opposite delta, price holds)."
            ),
            "evidence": (
                "Every clause is a numeric comparison on volume, delta, low/high, "
                "close; the record's own SQL is a bars_1min query with those "
                "columns. Follow-through is the next bars' delta/close."
            ),
            "notes": [],
        },
        "R-ENTRY-07": {
            "class": "TESTABLE",
            "columns": ["high", "low", "delta", "close", "volume", "bucket"],
            "predicate_sketch": (
                "range top/bottom: 3+ tests of the same high/low zone with "
                "rejections (delta < 0 on rallies, delta > 0 on bounces) and a "
                "1-min bar closing in the trade's direction."
            ),
            "evidence": (
                "Trigger states the test count and delta sign, and the "
                "confirmation is '1-min bar closes in your direction + delta "
                "supports the move'. All columns in bars_1min; the record's SQL "
                "is a COUNT over high/delta."
            ),
            "notes": [],
        },
        "R-ENTRY-08": {
            "class": "TESTABLE",
            "columns": ["close", "open", "delta", "volume", "high", "low"],
            "predicate_sketch": (
                "divergence bar: close > open with delta < 0 (absorption) or "
                "close < open with delta > 0 (distribution), volume above the "
                "10-bar avg; key level = high/low reference."
            ),
            "evidence": (
                "Trigger is 'price rises, delta negative' / 'price falls, delta "
                "positive' + 'high volume' — four columns (close, open, delta, "
                "volume) and a volume average. The record's SQL is exactly that "
                "bars_1min query."
            ),
            "notes": [],
        },
        "R-ENTRY-09": {
            "class": "TESTABLE",
            "columns": ["close", "open", "delta", "volume", "high", "low"],
            "predicate_sketch": (
                "single counter-trend bar (close against trend), delta aligned "
                "with the bar (not divergent), volume < 50% of trend bars, no "
                "follow-through in next 1-2 bars = fake reversal."
            ),
            "evidence": (
                "Trigger gives explicit numeric thresholds ('volume < 50% of "
                "trend bars', '1-2 bars'); all on bars_1min columns. The record's "
                "own SQL uses bars_15sec, but the same test is expressible on "
                "bars_1min (close/delta/volume per bucket) — the in-scope table "
                "carries the columns."
            ),
            "notes": [],
        },
        "R-MGMT-06": {
            "class": "MIXED",
            "columns": ["entry_time", "direction", "qty", "entry_price", "close", "delta"],
            "predicate_sketch": (
                "hope-trade signals: entry with no bar-close confirmation, no "
                "delta support, at a range extreme; position size qty vs the "
                "normal size."
            ),
            "evidence": (
                "'Is this a hope trade?' is a self-report (no column); the "
                "observable proxies — no bar-close confirmation, no delta "
                "support, qty cut to 50% — are partial and need the bar context "
                "joined. MIXED."
            ),
            "notes": [],
        },
        "R-MGMT-08": {
            "class": "MIXED",
            "columns": ["mae_usd", "mfe_usd", "entry_price", "exit_price", "direction", "pnl_usd"],
            "predicate_sketch": (
                "mae_usd > mfe_usd on a counter-trend entry (direction vs recent "
                "high/low) and exit at the first structural break (exit_price vs "
                "prior swing)."
            ),
            "evidence": (
                "MAE > MFE is two columns; 'counter-trend entry' and 'first "
                "structural break (prior swing low/high with volume)' are a "
                "derived structure the row does not store. Partial — MIXED."
            ),
            "notes": ["swing"],
        },
        "R-SESSION-01": {
            "class": "TESTABLE",
            "columns": ["volume", "high", "low", "cvd", "bucket"],
            "predicate_sketch": (
                "post-event digestion: volume drop > 40% from event peak, range "
                "(high-low) compression > 50% from event range, |cvd| <= 50, in "
                "the 09:30-13:30 UTC window."
            ),
            "evidence": (
                "All three filters are thresholds the record states; volume, "
                "high, low, cvd are held. The record's own SQL computes the "
                "percent drops from bars_1min."
            ),
            "notes": [],
        },
        "R-SESSION-02": {
            "class": "TESTABLE",
            "columns": ["volume", "delta", "cvd", "high", "low", "bucket"],
            "predicate_sketch": (
                "struct is an event time: volume 3-10x digestion baseline, "
                "delta sustained one sign, cvd trending (not flat), range "
                "expanding, at 08:00/09:00/12:00/12:30/13:30 UTC."
            ),
            "evidence": (
                "Trigger is a set of volume/delta/cvd/range conditions plus a "
                "named time list; the record's SQL is a bars_1min query over "
                "time IN (…). All columns held."
            ),
            "notes": [],
        },
        "R-SESSION-03": {
            "class": "TESTABLE",
            "columns": ["volume", "delta", "cvd", "high", "low", "bucket"],
            "predicate_sketch": (
                "transition window 30-60 min before a structural event: volume "
                "4K-8K (not >10K), delta choppy, |cvd| <= 50, range 8-15 ticks."
            ),
            "evidence": (
                "Trigger gives the time window and the numeric bands for volume, "
                "delta, cvd and range (high-low); all held in bars_1min."
            ),
            "notes": [],
        },
        "R-ENTRY-10": {
            "class": "TESTABLE",
            "columns": ["volume", "high", "low", "delta", "close", "bucket"],
            "predicate_sketch": (
                "capitulation bar: volume > 2x recent avg, (high-low) >= 40 ticks, "
                "at session extreme; then 1-3 bars of contracting volume with "
                "higher lows; entry on first bar closing in the reversal "
                "direction."
            ),
            "evidence": (
                "Trigger states each threshold: volume > 2x avg, move >= 40 ticks, "
                "1-3 bars, close in reversal direction. volume/high/low/delta/"
                "close are held; the record's own SQL is a bars_1min query."
            ),
            "notes": [],
        },
    }


# ── classify ─────────────────────────────────────────────────────────────────

def classify(text: str | None = None, headers: dict[str, list[str]] | None = None) -> dict:
    """Classify all 31 records.  Pure over the rulebook text + the headers."""
    text = RULEBOOK.read_text(encoding="utf-8") if text is None else text
    headers = _headers() if headers is None else headers
    records = _split_records(text)
    table = _records()

    known: set[str] = set()
    for t in SCOPED_TABLES:
        known.update(headers[t])

    per_rule = []
    for rid, block in records:
        if rid not in table:
            raise SystemExit(f"no classifier entry for {rid} — the rulebook has a "
                             f"record the classifier does not cover")
        entry = table[rid]
        cls = entry["class"]
        cols = list(entry["columns"])
        if cls not in CLASSES:
            raise SystemExit(f"{rid}: class {cls!r} not in {CLASSES}")
        if cls == "TESTABLE" and not cols:
            raise SystemExit(f"{rid}: TESTABLE names no columns")
        if cls == "JUDGMENT" and cols:
            raise SystemExit(f"{rid}: JUDGMENT names columns {cols} — a judgment "
                             f"record has no row-level predicate")
        unknown = [c for c in cols if c not in known]
        if unknown:
            raise SystemExit(f"{rid}: column(s) not in the scoped headers "
                             f"{SCOPED_TABLES}: {unknown}")
        per_rule.append({
            "rule_id": rid,
            "class": cls,
            "columns": cols,
            "predicate_sketch": entry["predicate_sketch"],
            "evidence": entry["evidence"],
            "notes": [NOT_IN_SCOPE[n] for n in entry.get("notes", [])],
        })

    ids = [r["rule_id"] for r in per_rule]
    if set(table) != set(ids):
        missing = set(table) - set(ids)
        raise SystemExit(f"classifier entries not in rulebook: {sorted(missing)}")

    tally = {c: sum(1 for r in per_rule if r["class"] == c) for c in CLASSES}
    return {
        "schema": SCHEMA,
        "gate": GATE,
        "source_of_truth": "miniend/rules/rulebook-v1.md",
        "typed_over": list(SCOPED_TABLES),
        "note": (
            "The plan's gate line says 18 TESTABLE / 10 MIXED / 3 JUDGMENT. "
            "That is a forecast from before the DB headers were read; the tally "
            "below is the evidence-based classification and is NOT forced to "
            "the plan's split. See `tally_vs_plan`."
        ),
        "plan_tally": PLAN_TALLY,
        "tally": tally,
        "tally_vs_plan": {c: {"plan": PLAN_TALLY[c], "real": tally[c],
                              "delta": tally[c] - PLAN_TALLY[c]} for c in CLASSES},
        "rules_count": len(per_rule),
        "held_columns": {t: headers[t] for t in SCOPED_TABLES},
        "rules": per_rule,
    }


def _print_tally(result: dict) -> None:
    t = result["tally"]
    p = result["plan_tally"]
    print(f"S3-G8 checkability — {result['rules_count']} records "
          f"(typed over {' / '.join(result['typed_over'])})")
    print(f"  TESTABLE : {t['TESTABLE']:>2}   (plan {p['TESTABLE']})")
    print(f"  MIXED    : {t['MIXED']:>2}   (plan {p['MIXED']})")
    print(f"  JUDGMENT : {t['JUDGMENT']:>2}   (plan {p['JUDGMENT']})")
    if t != p:
        print(f"  real tally differs from plan {p['TESTABLE']}/{p['MIXED']}/"
              f"{p['JUDGMENT']} — see tally_vs_plan + per-rule evidence")
    for r in result["rules"]:
        cols = ", ".join(r["columns"]) if r["columns"] else "-"
        print(f"    {r['rule_id']:<12} {r['class']:<8} {cols}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="S3-G8 checkability classifier")
    ap.add_argument("--json", action="store_true", help="emit the full JSON")
    ap.add_argument("--write", action="store_true",
                    help=f"write {OUT_JSON} (in addition to printing the tally)")
    args = ap.parse_args(argv)

    result = classify()
    if args.write:
        OUT_JSON.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                            encoding="utf-8")
        print(f"wrote {OUT_JSON}")
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        _print_tally(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
