"""SHARED computation and formatting for the per-session tools report.

Everything a section part needs that is not presentation lives here, so two
parts can never compute the same number two different ways.

The rule for this package:
  * common.py  OWNS the numbers
  * *_*.py     OWN the wording and layout only

A part that needs a figure it cannot find here should compute it ONCE in a
part and pass it forward, not recompute it locally.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SECTION_DIR = HERE.parent.parent   # up past render_parts/ -> the section root

#: the leg engine lives in the parent scripts/ directory under `shared/`.
#: Without this the import fails and - because _legs() degrades quietly -
#: every leg count renders as 0, which is what happened on 2026-10-02.
_SCRIPTS_ROOT = SECTION_DIR.parent
if str(_SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_ROOT))

#: leg size bands (small/medium/large), shared by every section.
#: Imported at module level so a failure here is loud, not a silent 0:
#: `leg_counts()` calls `leg_size_counts()` on every span.
from shared.measurements import leg_size_counts  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))  # v2 root: _paths.py
import _paths  # noqa: E402

FINDINGS = SECTION_DIR / "findings"
SNAP = FINDINGS / "07-09am_tools_study.json"
SPIKE = FINDINGS / "0716_spike_event.json"
EXT = FINDINGS / "event_extension_0830.json"

DB = str(_paths.REPLAY_DB)

#: mirrors event_french_market_v4.py
BUILDUP_MIN_TICKS = 40
WINDOW_END_MIN = 7 * 60 + 50

#: medium/large leg bands, in points. Counts, never filters.
MED_MIN, LARGE_MIN = 20.0, 40.0

#: plain-language reading of each (phase, confidence) pair the decision tree
#: can emit. Printed beside the raw labels so a row reads on its own.
STAGE_READING = {
    ("NEUTRAL", "NONE"): "1 \u00b7 nothing qualified",
    ("BUILDUP", "WATCH"): "2 \u00b7 ran up, unresolved",
    ("RESISTANCE_TAG", "WATCH"): "3 \u00b7 tagged, unresolved",
    ("COORDINATED_SELL", "PARTIAL"): "4 \u00b7 sold, untagged",
    ("COORDINATED_SELL", "HIGH"): "5 \u00b7 sold + tagged",
}

#: set by _legs() when the swing engine cannot load. The renderer surfaces it
#: so a table of zeros can never be mistaken for a market result.
LEG_ERROR: str | None = None


# ------------------------------------------------------------------ format
def tbl(head, rows, align=None):
    a = align or ["---"] * len(head)
    o = ["| " + " | ".join(head) + " |", "|" + "|".join(a) + "|"]
    for r in rows:
        o.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(o)


def d_row(label, d, unit="", n_in_label=False):
    """One measurements row. `n_in_label` folds the denominator into the name:
    a standalone n beside min/median/mean/max reads as a sixth statistic.

    `d` is a `shared.measurements.summary_stats` dict: count / mean / median /
    min / max. `n` is accepted as a read-only alias so older call sites and
    pre-2026-11-19 snapshots keep working.
    """
    if isinstance(d, dict) and "count" not in d and "n" in d:
        d = {"count": d.get("n"), "mean": d.get("mean"),
             "median": d.get("median"), "min": d.get("min"), "max": d.get("max")}
    if not d or not d.get("count"):
        return ([f"{label} (n=0)", "-", "-", "-", "-"] if n_in_label
                else [label, "n=0", "-", "-", "-", "-"])
    cells = [f"{d['min']}{unit}", f"{d['median']}{unit}",
             f"{d['mean']}{unit}", f"{d['max']}{unit}"]
    return ([f"{label} (n={d['count']})"] + cells) if n_in_label \
        else [label, d["count"]] + cells


# ------------------------------------------------------------------ scalars
def _mins(hhmm):
    """'07:12' -> minute-of-day. None when the field is absent."""
    m = re.search(r"(\d{2}):(\d{2})", str(hhmm))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def _hm(x):
    return f"{x // 60:02d}:{x % 60:02d}" if x is not None else "\u2014"



def _median(vals):
    """Kept for callers that need a bare median; `summary_stats` is the shape."""
    s = sorted(vals)
    m = len(s) // 2
    return (s[m - 1] + s[m]) / 2 if len(s) % 2 == 0 else s[m]


def _clockdist(values):
    """Sorted clock strings -> earliest / median / latest."""
    v = sorted(values)
    return {"n": len(v), "earliest": v[0], "median": v[len(v) // 2],
            "latest": v[-1]}


def agg_field(rows, field, drop_zero=False):
    """Aggregate one per-session field into `summary_stats`'s shape.

    2026-11-19: this used to hand-roll count/min/median/mean/max. It now
    delegates to shared.measurements.summary_stats, which drops None instead of
    zeroing it -- the same guard, one implementation.

    The snapshot pre-computes only buildup_ticks and sell_pct_of_buildup.
    Anything else must be derived, or d_row() receives a missing dict and
    prints a confident `n=0` - a fabricated zero for a measure nobody took.
    """
    from shared.measurements import summary_stats
    vals = [r.get(field) for r in rows.values()]
    vals = [v for v in vals
            if isinstance(v, (int, float)) and not (drop_zero and not v)]
    d = summary_stats(vals)
    return d if d["count"] else None


# -------------------------------------------------------------------- data
def _fetch_1m(date, lo, hi):
    """1-min bars for [lo, hi) on one UTC date. Half-open, like the tools."""
    import duckdb
    conn = duckdb.connect(DB, read_only=True)
    try:
        return conn.execute(
            "SELECT bucket, open, high, low, close, volume FROM bars_1min "
            "WHERE instrument = ? AND CAST(bucket AS DATE) = ? "
            "  AND bucket >= ? AND bucket < ? ORDER BY bucket",
            ["NQ", date, f"{date} {lo}", f"{date} {hi}"]).fetchall()
    finally:
        conn.close()


def _legs(bars):
    """Alternating swing legs, or [] plus a recorded reason if unavailable."""
    global LEG_ERROR
    if not bars:
        return []
    try:
        from shared import smc_events
    except Exception as exc:
        LEG_ERROR = f"import failed: {type(exc).__name__}: {exc}"
        return []
    try:
        return smc_events.build_legs(bars, window=2)
    except Exception as exc:
        LEG_ERROR = f"build_legs failed: {type(exc).__name__}: {exc}"
        return []


def leg_counts(pl_rows):
    """Leg structure for every session, split at the peak.

    The two no-peak sessions have no split point, so they are measured as ONE
    whole-window half rather than dropped: a peak that never printed is not an
    absence of movement.

    Returns (per_day, halves, no_peak) where
      per_day = [(date, legs, medium, large, end_clock, bars)]
      halves  = {"pre-peak"|"post-peak"|"whole (no peak)": [(legs, med, large)]}
    """
    per_day, halves = [], {"pre-peak": [], "post-peak": [], "whole (no peak)": []}
    no_peak = []
    for d in sorted(pl_rows):
        pk = pl_rows[d].get("peak_utc")
        spans = ([("06:45", pk), (pk, "07:50")] if pk else [("06:45", "07:50")])
        if not pk:
            no_peak.append(d)
        legs_n = small_n = med_n = large_n = bars_n = 0
        for lo, hi in spans:
            bs = _fetch_1m(d, lo, hi)
            pts = [l["pts"] for l in _legs(bs)]
            # EXCLUSIVE bands via shared.measurements -- see the note below.
            span = leg_size_counts(pts)
            span_small = span["small"]
            span_med = span["medium"]
            span_large = span["large"]
            legs_n += len(pts)
            bars_n += len(bs)
            small_n += span_small
            med_n += span_med
            large_n += span_large
            lbl = ("whole (no peak)" if not pk
                   else ("pre-peak" if lo == "06:45" else "post-peak"))
            # per-SPAN counts: accumulating here would double-count the
            # pre-half's mediums inside the post-half's row
            halves[lbl].append((len(pts), span_med, span_large, span_small))
        per_day.append((d, legs_n, med_n, large_n, pk or "07:50", bars_n,
                        small_n))
    return per_day, halves, no_peak


def stall(pl_rows):
    """Post-peak stall: peak -> sell bar, at both denominators.

    n is the qualifying set the tool itself aggregates over (the 40-tick
    filter), while n_both counts every session that produced a timestamp pair
    before that filter. Publishing only the qualifying count would hide the
    suppressed pair behind the median.
    """
    lags, qual, no_sell = [], [], 0
    for v in pl_rows.values():
        pk, sb = _mins(v.get("peak_utc")), _mins(v.get("sell_bar_utc"))
        if pk is None or sb is None:
            if not v.get("sell_bar_utc"):
                no_sell += 1
            continue
        lags.append(sb - pk)
        if float(v.get("buildup_ticks") or 0) >= BUILDUP_MIN_TICKS:
            qual.append(sb - pk)
    return {"lags": lags, "qual": qual, "no_sell": no_sell,
            "n_all": len(pl_rows)}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
