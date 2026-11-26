"""Read the 09:00 event as a five-phase sequence, normalized by the pre-window range.

`shared/event_phase.py` reads the 11:00 event; its clock lives in a
`PhaseWindows` dataclass, so the same reading re-anchors onto another event.
`decompose()` takes `windows=` keyword-only with NO default - a default window
is how one section silently measures another section's clock. This renderer
passes the clock explicitly:

    FLOW      08:45-09:00   the prevailing direction going into the event
    PRIMING   the counter-move off the FLOW extreme into 07:49
    SPIKE     the 09:00 bar itself
    POST      09:01-09:27   the reaction
    RESIDUAL  the direction still standing at 09:27

It is the same +15/-15 grammar as this section's own pre-London scanner, which
stops at 09:00 - the event bar is the last bar that scanner sees.

WHY THE PRE-WINDOW'S OWN RANGE, NOT PERCENT-OF-PRICE: points fail because 10pt
is a lot on a slow day and nothing on a buzzy one; percent-of-price fails
because a flat period turns a 20pt move into 200%. Normalising by the pre-09:00
window's own range puts the same unit on both sides, so the ratio is
dimensionless and bounded, and the 11:00 defaults play no part.

The phase grammar is DESCRIPTIVE and `cfg.status` is "unvalidated": no threshold
is fitted and no rate is published. Priming is measured from the FLOW extreme to
the last bar before the event, not from the open, because the counter-move the
eye reads is the pullback off that extreme.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

from shared import population as population  # noqa: E402
from shared.event_phase import PhaseWindows, decompose  # noqa: E402
from shared.measurements import summary_stats  # noqa: E402

DB = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
OUT = HERE.parent / "reports" / "shared_event_phase.md"

#: The 11:00 phase offsets re-anchored onto the 09:00 event.
WINDOWS = PhaseWindows(
    flow_lo=525,     # 08:45
    flow_hi=540,     # 09:00  <- the event bar (09:00 opening window)
    event_min=540,   # 09:00
    post_lo=541,     # 09:01
    post_hi=567,     # 09:27
    priming_lo=525,  # 08:45
)

#: Buffered to cover every phase window with room either side.
BAR_LO = "08:45:00"
BAR_HI = "10:15:00"

SQL_BARS = (
    "SELECT bucket, open, high, low, close, volume FROM bars_1min "
    "WHERE instrument='NQ' AND CAST(bucket AS DATE)=CAST(? AS DATE) "
    "AND CAST(bucket AS TIME)>=? AND CAST(bucket AS TIME)<? ORDER BY bucket"
)

DASH = "\u2014"

PHASES = ("FLOW", "PRIMING", "SPIKE", "POST", "RESIDUAL")


def _num(value) -> str:
    """Integers with thousands separators; a missing value stays missing."""
    if value is None:
        return DASH
    return f"{int(value):,}"


def _mix(directions: list) -> str:
    """`9 UP / 8 DOWN`, with FLAT shown only when it actually occurs."""
    counts = Counter(d for d in directions if d is not None)
    parts = [f"{counts[k]} {k}" for k in ("UP", "DOWN", "FLAT") if counts[k]]
    return " / ".join(parts) if parts else DASH


def _phase_pts(rec: dict, phase: str):
    if phase == "FLOW":
        return rec["flow"]["pts"], rec["flow"]["frac"], rec["flow"]["direction"]
    if phase == "PRIMING":
        return rec["priming"]["pts"], rec["priming"]["frac"], rec["priming"]["direction"]
    if phase == "SPIKE":
        return (rec["spike"]["range_pts"], rec["spike"]["range_frac"],
                rec["spike"]["direction"])
    if phase == "POST":
        return rec["post"]["pts"], rec["post"]["frac"], rec["post"]["direction"]
    return (rec["residual"]["net_pts"], rec["residual"]["frac"],
            rec["residual"]["direction"])


def _mean_fmt(values: list, nd: int) -> str:
    vals = [v for v in values if v is not None]
    if not vals:
        return DASH
    return f"{sum(vals) / len(vals):.{nd}f}"


def _norm_dist(values: list) -> str:
    """min / median / max of the normalizer, from `shared.measurements`."""
    s = summary_stats([v for v in values if v is not None])
    if not s["count"]:
        return DASH
    return f"min {s['min']:.2f} / median {s['median']:.2f} / max {s['max']:.2f}"


def render(ok: list[dict], statuses: Counter, prov: dict) -> str:
    n_total = len(ok) + sum(statuses.values())
    n = len(ok)

    first = prov.get("first")
    last = prov.get("last")
    span = f"{first} \u2192 {last}" if first and last else "population empty"
    n_excluded = len(prov.get("excluded_rollover") or [])

    out: list[str] = []
    out.append("# event_phase \u2014 09-10am")
    out.append("")
    out.append(
        f"{n_total} usable sessions ({span}; {n_excluded} overnight-rollover dates "
        f"excluded). The 09:00 event read as a 5-phase sequence "
        f"(FLOW \u2192 PRIMING \u2192 SPIKE \u2192 POST \u2192 RESIDUAL), every ratio "
        f"normalised by the pre-09:00 window's own range."
    )
    out.append("")

    # --- A -----------------------------------------------------------------
    denoms = [r["denominator"] for r in ok]
    norms = [r["normalizer"]["value"] for r in ok]
    if denoms and min(denoms) == max(denoms):
        denom_txt = f"{min(denoms)}"
    elif denoms:
        denom_txt = f"{min(denoms)}-{max(denoms)}"
    else:
        denom_txt = DASH

    out.append("## A \u00b7 Phase windows present")
    out.append("")
    out.append(
        f"{n}/{n_total} sessions scalable; FLOW 08:45-09:00 (15 bars), event bar "
        f"09:00, POST 09:01-09:27 (26 bars)."
    )
    out.append("")
    out.append("| measure | value |")
    out.append("| --- | --- |")
    out.append(f"| sessions measured | {_num(n_total)} |")
    out.append(f"| status OK | {_num(n)} |")
    out.append(f"| INSUFFICIENT_DATA | {_num(statuses.get('INSUFFICIENT_DATA', 0))} |")
    out.append(f"| UNSCALABLE | {_num(statuses.get('UNSCALABLE', 0))} |")
    out.append(f"| normalizer = pre-09:00 range (pts) | {_norm_dist(norms)} |")
    out.append(f"| FLOW bars per session | {denom_txt} |")
    out.append("")

    # --- B -----------------------------------------------------------------
    pts_by = {}
    frac_by = {}
    dir_by = {}
    for phase in PHASES:
        triples = [_phase_pts(r, phase) for r in ok]
        pts_by[phase] = [t[0] for t in triples]
        frac_by[phase] = [t[1] for t in triples]
        dir_by[phase] = [t[2] for t in triples]

    n_priming = sum(1 for r in ok if r["priming"]["detected"])
    n_spike = sum(1 for r in ok if r["spike"]["is_real_spike"])
    n_post = sum(1 for r in ok if r["post"]["is_real_reaction"])
    attempts = [r["post"]["recovery_attempts"] for r in ok]

    out.append("## B \u00b7 Phase outcome")
    out.append("")
    out.append(
        "FLOW and SPIKE set the direction, PRIMING and POST are the reaction "
        "around it; the counts below are what clears the module's own thresholds."
    )
    out.append("")
    out.append("| phase | direction mix | mean pts | mean frac |")
    out.append("| --- | --- | --- | --- |")
    for phase in PHASES:
        # POST's sign is fixed by construction (excursion in the SPIKE direction),
        # so a direction count there would read as a finding when it is a tautology.
        mix = "signed by spike dir" if phase == "POST" else _mix(dir_by[phase])
        out.append(
            f"| {phase} | {mix} | "
            f"{_mean_fmt(pts_by[phase], 2)} | {_mean_fmt(frac_by[phase], 3)} |"
        )
    out.append("")
    out.append(
        "> POST is measured as the excursion from the event close in the SPIKE's "
        "direction, so its sign is fixed by construction \u2014 read `post is_real` "
        "and the mean frac, not the direction mix."
    )
    out.append("")
    out.append(
        f"priming detected {n_priming}/{n} \u00b7 spike is_real {n_spike}/{n} \u00b7 "
        f"post is_real {n_post}/{n} \u00b7 mean recovery attempts "
        f"{_mean_fmt(attempts, 2)}."
    )
    out.append("")

    # --- C -----------------------------------------------------------------
    seqs = Counter("-".join(r["sequence"]) for r in ok)
    distinct = len(seqs)
    ranked = sorted(seqs.items(), key=lambda kv: (-kv[1], kv[0]))
    top_seq, top_n = ranked[0] if ranked else (DASH, 0)

    out.append("## C \u00b7 Phase sequence")
    out.append("")
    if ranked:
        out.append(
            f"{distinct} distinct sequences across {n} sessions; the most common "
            f"is FLOW-PRIMING-SPIKE-POST-RESIDUAL = {top_seq} on {top_n}/{n}."
        )
    else:
        out.append(f"0 distinct sequences across {n} sessions.")
    out.append("")
    out.append("| sequence (FLOW-PRIMING-SPIKE-POST-RESIDUAL) | sessions | rate |")
    out.append("| --- | --- | --- |")
    for seq, count in ranked:
        rate = f"{100.0 * count / n:.1f}%" if n else DASH
        out.append(f"| {seq} | {_num(count)} | {rate} |")
    out.append("")
    return "\n".join(out)


def main() -> int:
    conn = duckdb.connect(str(DB), read_only=True)
    try:
        sessions, prov = population.usable_sessions(conn)
        ok: list[dict] = []
        statuses: Counter = Counter()
        for day in sessions:
            bars = conn.execute(SQL_BARS, [day, BAR_LO, BAR_HI]).fetchall()
            result = decompose(bars, windows=WINDOWS)
            if result.get("status") == "OK":
                ok.append(result)
            else:
                statuses[result.get("status", "UNKNOWN")] += 1
    finally:
        conn.close()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(ok, statuses, prov), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
