"""Coverage of the buffered 07-09am window - a pure data-quality view.

Expected vs observed vs missing 1-minute bars in the buffered section window
06:45-09:15 UTC, one row per usable session. There is no market model in this
file, so the view can never be "blind", and it says nothing about price: the
only question it answers is "was every bar present exactly once?".
"""
from __future__ import annotations

import sys
from datetime import date, time
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))

from shared import coverage as coverage  # noqa: E402
from shared import population as population  # noqa: E402
from shared.measurements import summary_stats  # noqa: E402

DB = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
OUT = HERE.parent / "reports" / "shared_coverage.md"

WINDOW_START = time(6, 45)
WINDOW_END = time(9, 15)
EXPECTED_BARS = 150  # 06:45 -> 09:15 half-open, one bar per minute

SQL_BARS = (
    "SELECT bucket FROM bars_1min WHERE instrument='NQ' "
    "AND CAST(bucket AS DATE)=CAST(? AS DATE) "
    "AND CAST(bucket AS TIME)>=? AND CAST(bucket AS TIME)<? ORDER BY bucket"
)

DASH = "\u2014"


def _num(value) -> str:
    """Integers with thousands separators; a missing value stays missing."""
    if value is None:
        return DASH
    return f"{int(value):,}"


def _stats(values: list) -> str:
    """One distribution line, always from `shared.measurements.summary_stats`."""
    s = summary_stats(values)
    if not s["count"]:
        return "n/a"
    return (f"mean {s['mean']:.1f} / median {s['median']:.1f} / "
            f"min {s['min']:g} / max {s['max']:g} (n={s['count']})")


def _rollover_note(prov: dict) -> str | None:
    excluded = prov.get("excluded_rollover") or []
    if not excluded:
        return None
    names = ", ".join(excluded[:-1]) + " and " + excluded[-1] if len(excluded) > 1 else excluded[0]
    return f"> {names} are overnight-rollover dates: not sessions, not missing data."


def render(per: list[dict], prov: dict) -> str:
    n = len(per)
    n_complete = sum(1 for p in per if p["status"] == "COMPLETE")
    tot_exp = sum(p["expected_bars"] for p in per if p["expected_bars"] is not None)
    tot_obs = sum(p["observed_bars"] for p in per if p["observed_bars"] is not None)
    tot_miss = sum(p["missing_bars"] for p in per if p["missing_bars"] is not None)
    tot_dup = sum(p["duplicate_bars"] for p in per if p["duplicate_bars"] is not None)
    with_dup = sum(1 for p in per if p["duplicate_bars"])

    first = prov.get("first")
    last = prov.get("last")
    span = f"{first} \u2192 {last}" if first and last else "population empty"
    n_excluded = len(prov.get("excluded_rollover") or [])

    out: list[str] = []
    out.append("# coverage \u2014 07-09am")
    out.append("")
    out.append(
        f"{n} usable sessions ({span}; {n_excluded} overnight-rollover dates excluded), "
        f"window 06:45-09:15 UTC = {EXPECTED_BARS} expected 1-min bars each."
    )
    out.append("")

    # --- A -----------------------------------------------------------------
    out.append("## A \u00b7 Coverage per session")
    out.append("")
    out.append(
        f"{n_complete}/{n} COMPLETE \u2014 {_num(tot_exp)} expected, {_num(tot_obs)} observed, "
        f"{_num(tot_miss)} missing, {_num(tot_dup)} duplicate \u00b7 observed per session: "
        f"{_stats([p['observed_bars'] for p in per])}"
    )
    out.append("")
    out.append("| session | status | expected | observed | missing | duplicate |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    for p in per:
        out.append(
            f"| {p['day']} | {p['status']} | {_num(p['expected_bars'])} | "
            f"{_num(p['observed_bars'])} | {_num(p['missing_bars'])} | "
            f"{_num(p['duplicate_bars'])} |"
        )
    out.append("")

    # --- B -----------------------------------------------------------------
    out.append("## B \u00b7 Missing bars")
    out.append("")
    out.append(
        f"{_num(tot_miss)} missing bars across {n} sessions; "
        f"{n - n_complete} of {n} sessions non-COMPLETE."
    )
    out.append("")
    with_missing = sum(1 for p in per if p["missing_timestamps"])
    out.append("| check | value |")
    out.append("| --- | --- |")
    out.append(f"| sessions checked | {_num(n)} |")
    out.append(f"| sessions with any missing bar | {_num(with_missing)} |")
    out.append(f"| total missing bars | {_num(tot_miss)} |")
    out.append(f"| sessions with a missing timestamp recorded | {_num(with_missing)} |")
    out.append("")
    note = _rollover_note(prov)
    if note:
        out.append(note)
        out.append("")

    # --- C -----------------------------------------------------------------
    out.append("## C \u00b7 Duplicate check")
    out.append("")
    out.append(
        "Duplicates are `len(stamps) - len(set(stamps))` per session, "
        "computed inside `shared.coverage.coverage`."
    )
    out.append("")
    out.append("| check | value |")
    out.append("| --- | --- |")
    out.append(f"| sessions checked | {_num(n)} |")
    out.append(f"| total expected bars | {_num(tot_exp)} |")
    out.append(f"| total observed bars | {_num(tot_obs)} |")
    out.append(f"| sessions with duplicates | {_num(with_dup)} |")
    out.append(f"| total duplicate bars | {_num(tot_dup)} |")
    verdict = ("COMPLETE \u2014 no duplicates" if tot_dup == 0
               else f"{_num(tot_dup)} duplicate bars \u2014 investigate")
    out.append(f"| verdict | {verdict} |")
    out.append("")
    return "\n".join(out)


def main() -> int:
    conn = duckdb.connect(str(DB), read_only=True)
    try:
        sessions, prov = population.usable_sessions(conn)
        per: list[dict] = []
        for day in sessions:
            rows = conn.execute(SQL_BARS, [day, WINDOW_START, WINDOW_END]).fetchall()
            cov = coverage.coverage(
                rows, date.fromisoformat(day), WINDOW_START, WINDOW_END
            )
            per.append({"day": day, **cov})
    finally:
        conn.close()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(per, prov), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
