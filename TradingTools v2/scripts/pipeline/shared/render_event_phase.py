"""The event-phase report - shared by every section that has an event anchor.

Extracted 2026-11-28 (A1). The two section renderers were 256 lines each and **90%
identical**; every difference was configuration (phase windows, bar bounds, event clock)
or prose. That configuration now arrives in `PhaseReportCfg`, so this module holds the
logic and each section keeps a thin shim supplying its own windows and output path.

Nothing here knows a section name except through `cfg`.
"""
from __future__ import annotations

import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shared import population as population  # noqa: E402
from shared.event_phase import PhaseWindows, decompose  # noqa: E402
from shared.measurements import summary_stats  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_DEFAULT = Path(str(_paths.GLOBAL_DB))

SQL_BARS = (
    "SELECT bucket, open, high, low, close, volume FROM bars "
    "WHERE instrument='NQ' AND CAST(bucket AS DATE)=CAST(? AS DATE) "
    "AND CAST(bucket AS TIME)>=? AND CAST(bucket AS TIME)<? ORDER BY bucket"
)

DASH = "\u2014"

PHASES = ("FLOW", "PRIMING", "SPIKE", "POST", "RESIDUAL")


@dataclass(frozen=True)
class PhaseReportCfg:
    """Everything that differed between the two section renderers."""

    section_label: str   # "07-09am"
    event_hhmm: str      # "07:50"  - the anchor bar, as written in the prose
    flow_range: str      # "06:45-07:50"
    flow_bars: int       # 65
    post_range: str      # "07:51-08:17"
    post_bars: int       # 26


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


def render(ok: list[dict], statuses: Counter, prov: dict, cfg: PhaseReportCfg) -> str:
    n_total = len(ok) + sum(statuses.values())
    n = len(ok)

    first = prov.get("first")
    last = prov.get("last")
    span = f"{first} \u2192 {last}" if first and last else "population empty"
    n_excluded = len(prov.get("excluded_rollover") or [])

    out: list[str] = []
    out.append(f"# event_phase \u2014 {cfg.section_label}")
    out.append("")
    out.append(
        f"{n_total} usable sessions ({span}; {n_excluded} overnight-rollover dates "
        f"excluded). The {cfg.event_hhmm} event read as a 5-phase sequence "
        f"(FLOW \u2192 PRIMING \u2192 SPIKE \u2192 POST \u2192 RESIDUAL), every ratio "
        f"normalised by the pre-{cfg.event_hhmm} window's own range."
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
        f"{n}/{n_total} sessions scalable; FLOW {cfg.flow_range} ({cfg.flow_bars} bars), event bar "
        f"{cfg.event_hhmm}, POST {cfg.post_range} ({cfg.post_bars} bars)."
    )
    out.append("")
    out.append("| measure | value |")
    out.append("| --- | --- |")
    out.append(f"| sessions measured | {_num(n_total)} |")
    out.append(f"| status OK | {_num(n)} |")
    out.append(f"| INSUFFICIENT_DATA | {_num(statuses.get('INSUFFICIENT_DATA', 0))} |")
    out.append(f"| UNSCALABLE | {_num(statuses.get('UNSCALABLE', 0))} |")
    out.append(f"| normalizer = pre-{cfg.event_hhmm} range (pts) | {_norm_dist(norms)} |")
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


def run(cfg: PhaseReportCfg, windows: PhaseWindows, bar_lo: str, bar_hi: str,
        out_path: Path, db: Path | None = None) -> int:
    """Measure every usable session and write the report. The shim supplies the config."""
    conn = duckdb.connect(str(db or DB_DEFAULT), read_only=True)
    try:
        sessions, prov = population.usable_sessions(conn, table="bars")
        ok: list[dict] = []
        statuses: Counter = Counter()
        for day in sessions:
            bars = conn.execute(SQL_BARS, [day, bar_lo, bar_hi]).fetchall()
            result = decompose(bars, windows=windows)
            if result.get("status") == "OK":
                ok.append(result)
            else:
                statuses[result.get("status", "UNKNOWN")] += 1
    finally:
        conn.close()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render(ok, statuses, prov, cfg), encoding="utf-8")
    print(f"wrote {out_path}")
    return 0
