"""The SMC-structure report - shared by every section with a buffered window.

Extracted 2026-11-28 (A1). The two renderers were 338 and 328 lines at **93% identical**;
every difference was configuration (window clock, bar count, clock zones, bin grid) or prose.
Each section keeps a thin shim supplying its own numbers.
"""
from __future__ import annotations
from dataclasses import dataclass

import sys
from datetime import time
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

from shared import population as population  # noqa: E402
from shared import smc_events as smc  # noqa: E402
from shared.measurements import summary_stats  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB_DEFAULT = Path(str(_paths.GLOBAL_DB))

FRACTAL_WINDOW = 2
BOX_PCT = 50.0

SQL_BARS = (
    "SELECT bucket, open, high, low, close, volume FROM bars "
    "WHERE instrument='NQ' AND CAST(bucket AS DATE)=CAST(? AS DATE) "
    "AND CAST(bucket AS TIME)>=? AND CAST(bucket AS TIME)<? ORDER BY bucket"
)

DIRECTIONS = ("DOWN", "UP", "FLAT")
STRUCTURES = (smc.BOX, smc.V, smc.LADDER_STEP)
@dataclass(frozen=True)
class SmcReportCfg:
    """Everything that differed between the two section renderers."""

    section_label: str                                             # "07-09am"
    window_start: object                                           # time(6, 45)
    window_end: object                                             # time(9, 15)
    window_bars: int                                               # 150
    window_text: str                                               # "06:45-09:15"
    phases: tuple[tuple[str, str, int, int], ...] = ()             # (name, label, lo, hi)
    bin_lo: int = 0                                                # 405
    bin_hi: int = 0                                                # 555
    zone_caption: str = ""          # the per-zone table intro sentence
    measurements_doc: str = ""                        # "07-09am_spike_measurements.md"

DASH = "\u2014"


def _num(value) -> str:
    """Integers with thousands separators; a missing value stays missing."""
    if value is None:
        return DASH
    return f"{int(value):,}"


def _pts(value) -> str:
    """Points to 2 decimals; a missing value is a dash, never a zero."""
    if value is None:
        return DASH
    return f"{value:,.2f}"


def _mean(values: list) -> float | None:
    """Group mean via `summary_stats`; None values drop out instead of becoming 0."""
    return summary_stats(values)["mean"]


def _share(part: int, whole: int) -> str:
    if not whole:
        return DASH
    return f"{100.0 * part / whole:.1f}%"


def _minutes(hm: str) -> int:
    """`HH:MM` -> minutes of the UTC day. Legs carry their own start clock."""
    return int(hm[:2]) * 60 + int(hm[3:5])


def render(per: list[dict], sessions: list[str], prov: dict, cfg: "SmcReportCfg") -> str:
    n = len(sessions)
    ok = [p for p in per if p["status"] == "OK"]
    no_data = [p for p in per if p["status"] != "OK"]

    counts = {k: sum(p["counts"][k] for p in ok) for k in (
        "legs", "named_legs", "sub_floor_legs", "box", "v", "ladder_steps",
        "verdicts", "bos", "choch")}

    by_dir: dict[str, list[dict]] = {d: [] for d in DIRECTIONS}
    for p in ok:
        d = p["direction"]
        if d["direction"] in by_dir:
            by_dir[d["direction"]].append(d)
    disagree = sum(1 for p in ok
                   if p["direction"]["leg_count_direction"] != p["direction"]["direction"])

    ladder_hist: dict[int, int] = {}
    for p in ok:
        steps = p["ladder"]["max_same_direction_steps"]
        ladder_hist[steps] = ladder_hist.get(steps, 0) + 1
    ladder_sessions = sum(1 for p in ok if p["ladder"]["is_ladder"])

    phase_counts = {name: {s: 0 for s in STRUCTURES} for name, _, _, _ in cfg.phases}
    for p in ok:
        for s in p["structures"]:
            leg = s["leg"]
            if not leg["named"]:
                continue
            m = _minutes(leg["start_hm"])
            for name, _, lo, hi in cfg.phases:
                if lo <= m <= hi:
                    phase_counts[name][leg["structure"]] += 1
                    break

    first, last = prov.get("first"), prov.get("last")
    span = f"{first} \u2192 {last}" if first and last else "population empty"

    out: list[str] = []
    out.append(f"# smc_events \u2014 {cfg.section_label}")
    out.append("")
    out.append(
        f"{n} usable sessions ({span}), window {cfg.window_text} UTC ({cfg.window_bars} bars each), "
        f"fractal window={FRACTAL_WINDOW}, box threshold {BOX_PCT:g}% of the initiating leg."
    )
    out.append("")

    # --- A -----------------------------------------------------------------
    named = counts["named_legs"]
    out.append("## A \u00b7 Structure mix")
    out.append("")
    out.append(
        f"{_num(named)} of {_num(counts['legs'])} legs are named; "
        f"{_num(counts['sub_floor_legs'])} fall below the floor "
        f"(>={smc.MIN_LEG_BARS} bars AND >={smc.LEG_RANGE_FRAC * 100:g}% of the "
        f"window's range)."
    )
    out.append("")
    out.append("| structure | legs | share of named |")
    out.append("| --- | --- | --- |")
    for label in STRUCTURES:
        key = {smc.BOX: "box", smc.V: "v", smc.LADDER_STEP: "ladder_steps"}[label]
        out.append(f"| {label} | {_num(counts[key])} | {_share(counts[key], named)} |")
    out.append(f"| named total | {_num(named)} | {_share(named, named)} |")
    out.append(f"| sub-floor (not named) | {_num(counts['sub_floor_legs'])} | {DASH} |")
    out.append("")
    out.append(
        f"verdicts {_num(counts['verdicts'])} \u2192 BOS {_num(counts['bos'])} / "
        f"CHOCH {_num(counts['choch'])}."
    )
    out.append("")

    # --- B -----------------------------------------------------------------
    out.append("## B \u00b7 Market direction")
    out.append("")
    mix = " / ".join(f"{len(by_dir[d])} {d}" for d in DIRECTIONS)
    out.append(
        f"{mix}; in {_num(disagree)} of {_num(n)} sessions the LEG-COUNT direction "
        f"disagrees with the POINT direction \u2014 both are reported because they can."
    )
    out.append("")
    out.append("| direction by net pts | sessions | mean net pts | mean up legs | mean down legs |")
    out.append("| --- | --- | --- | --- | --- |")
    for d in DIRECTIONS:
        group = by_dir[d]
        out.append(
            f"| {d} | {_num(len(group))} | "
            f"{_pts(_mean([g['net_pts'] for g in group]))} | "
            f"{_pts(_mean([g['up_legs'] for g in group]))} | "
            f"{_pts(_mean([g['down_legs'] for g in group]))} |"
        )
    out.append("")

    # --- C -----------------------------------------------------------------
    out.append("## C \u00b7 Ladder counts")
    out.append("")
    out.append(
        f"A ladder is a COUNT of same-direction steps, not a label; "
        f"{_num(ladder_sessions)} of {_num(len(ok))} sessions reach the 3-step threshold."
    )
    out.append("")
    out.append("| max steps reached | sessions | is a ladder |")
    out.append("| --- | --- | --- |")
    for steps in sorted(ladder_hist):
        out.append(
            f"| {_num(steps)} | {_num(ladder_hist[steps])} | "
            f"{'yes' if steps >= 3 else '.'} |"
        )
    out.append("")
    out.append(
        "Consecutive pivot legs always alternate, so a naive \"two legs the same "
        f"direction\" test returns 0 forever \u2014 that is why a step is measured as "
        f"same-direction legs separated by a SMALL counter-leg "
        f"(frac {smc.COUNTER_LEG_FRAC:.2f})."
    )
    out.append("")

    # --- D -----------------------------------------------------------------
    out.append("## D \u00b7 Per-phase legs")
    out.append("")
    tot_phase = sum(sum(v.values()) for v in phase_counts.values())
    out.append(
        f"Every one of the {_num(tot_phase)} named structures bucketed by its leg's own "
        f"start time into 4 clock zones of the buffered window."
    )
    out.append("")
    out.append("| phase | window | legs | BOX | V | LADDER |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    for name, window, _, _ in cfg.phases:
        c = phase_counts[name]
        out.append(
            f"| {name} | {window} | {_num(sum(c.values()))} | {_num(c[smc.BOX])} | "
            f"{_num(c[smc.V])} | {_num(c[smc.LADDER_STEP])} |"
        )
    _win = f"{cfg.phases[0][1].split('-')[0]}-{cfg.phases[-1][1].split('-')[1]}"
    out.append(
        f"| total | {_win} | {_num(tot_phase)} | {_num(counts['box'])} | "
        f"{_num(counts['v'])} | {_num(counts['ladder_steps'])} |"
    )
    out.append("")
    if no_data:
        days = ", ".join(p["day"] for p in no_data)
        out.append(f"> {_num(len(no_data))} session(s) returned no structures: {days}.")
        out.append("")

    # ---- parity tables -----------------------------------------------------
    # `07-09am_spike_measurements.md` §1-§3 bin the same window into 6-minute
    # ranges. These three tables are the SMC equivalent, shaped for STRUCTURE
    # (BOX / V / LADDER) instead of volume, so the two reports can be read side
    # by side. Same bins, same n/days, same denominator rule.
    out += _parity_tables(per, sessions, cfg)
    return "\n".join(out)


#: 6-minute bins, matching 07-09am_spike_measurements.md §1-§3 exactly.
def _bins(cfg: "SmcReportCfg") -> tuple[tuple[str, int, int], ...]:
    """6-minute bins over THIS section's window, anchored at cfg.bin_lo (not midnight)."""
    return tuple(
        (f"{m // 60:02d}:{m % 60:02d}", m, min(m + 6, cfg.bin_hi))
        for m in range(cfg.bin_lo, cfg.bin_hi, 6)
    )


def _bin_of(hm: str, cfg: "SmcReportCfg") -> str | None:
    """'HH:MM' -> its 6-minute bin label, or None outside the window."""
    try:
        h, m = (int(x) for x in hm.split(":"))
    except Exception:
        return None
    t = h * 60 + m
    if not (cfg.bin_lo <= t < cfg.bin_hi):
        return None
    # Floor to the SAME grid _bins(cfg) uses. _bins(cfg) starts at 06:45 (405 min), which
    # is NOT a multiple of 6 from midnight, so flooring to midnight multiples
    # produced 06:48 for 06:53 -- a label that is not in _bins(cfg), so every cell
    # missed and the whole table rendered as dashes.
    b = cfg.bin_lo + ((t - cfg.bin_lo) // 6) * 6
    return f"{b // 60:02d}:{b % 60:02d}"


def _parity_tables(per: list[dict], sessions: list[str], cfg: "SmcReportCfg") -> list[str]:
    n_sess = len(sessions)
    # label -> {bin -> sessions-with-at-least-one}
    seen: dict[str, dict[str, set[str]]] = {}
    for p in per:
        day = p["day"]
        for s in p.get("structures", []):
            leg = s.get("leg") or {}
            if not leg.get("named"):
                continue
            b = _bin_of(leg.get("start_hm", ""), cfg)
            if b is None:
                continue
            # ANY plus the leg's OWN structure only. An earlier version looped
            # over all four keys and added the day to each, so BOX/V/LADDER
            # came out identical to ANY -- three tables, one number.
            seen.setdefault("ANY", {}).setdefault(b, set()).add(day)
            kind = leg.get("structure")
            if kind in (smc.BOX, smc.V, smc.LADDER_STEP):
                seen.setdefault(kind, {}).setdefault(b, set()).add(day)

    def _row(label: str, key: str) -> str:
        cells = []
        for b, _lo, _hi in _bins(cfg):
            days = seen.get(key, {}).get(b, set())
            cells.append(f"{len(days)}/{n_sess}" if days else "—")
        return f"| {label} | " + " | ".join(cells) + " |"

    out = ["", "## E · Parity with the spike report (6-minute bins)", "",
           "Same bins, same population and same denominator rule as "
           f"`{cfg.measurements_doc}` §1-§3 — but counted in STRUCTURES "
           "rather than volume. A dash means no named structure started in that "
           "bin on any session; it is a zero, not missing data.", "",
           "**E1 · All named structures (the §1 equivalent)**", "",
           "| structure | " + " | ".join(b for b, _, _ in _bins(cfg)) + " |",
           "|---|" + "---:|" * len(_bins(cfg)),
           _row("ANY", "ANY"), "",
           "**E2 · BOX only (the §2 equivalent — the market accepts the move)**", "",
           "| structure | " + " | ".join(b for b, _, _ in _bins(cfg)) + " |",
           "|---|" + "---:|" * len(_bins(cfg)),
           _row("BOX", smc.BOX), "",
           "**E3 · V only (the §3 equivalent — the market rejects it)**", "",
           "| structure | " + " | ".join(b for b, _, _ in _bins(cfg)) + " |",
           "|---|" + "---:|" * len(_bins(cfg)),
           _row("V", smc.V), "",
           cfg.zone_caption,
           ""]
    return out


def _hm(v) -> str:
    """Bind windows as 'HH:MM:SS' strings. duckdb's datetime.time conversion pulls a
    second numpy that raises `No module named 'numpy._core._multiarray_umath'` here."""
    return v.strftime("%H:%M:%S") if hasattr(v, "strftime") else str(v)


def run(cfg: "SmcReportCfg", out_path: Path, db: Path | None = None) -> int:
    """Measure every usable session and write the report. The shim supplies the config."""
    conn = duckdb.connect(str(db or DB_DEFAULT), read_only=True)
    try:
        sessions, prov = population.usable_sessions(conn, table="bars")
        per: list[dict] = []
        for day in sessions:
            bars = conn.execute(SQL_BARS, [day, _hm(cfg.window_start), _hm(cfg.window_end)]).fetchall()
            a = smc.analyse(bars, window=FRACTAL_WINDOW, box_pct=BOX_PCT)
            per.append({"day": day, "status": a.get("status"), "bars": len(bars), **a})
    finally:
        conn.close()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render(per, sessions, prov, cfg), encoding="utf-8")
    print(f"wrote {out_path}")
    return 0

