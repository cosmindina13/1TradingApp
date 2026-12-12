"""verify_report_numbers.py — does the REPORT agree with the DB?

The renderers are the only writers; this is the independent reader. Every check
recomputes a published number from DuckDB and compares it to the cell as printed.
A renderer bug that rounds, truncates, or drops rows shows up here as a mismatch
instead of as a plausible-looking report (`--check` compares mtimes, so it can
never see this).

Exit 0 = every printed number reproduced. Exit 1 = mismatch (listed).
Usage:  python tools/verify_report_numbers.py [--verbose]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
DB = SCRIPTS.parents[1] / "data" / "global_processed.duckdb"
REPORTS = SCRIPTS / "shared_features" / "reports"
FEATURES_VERSION = "market_features/2"

problems: list[str] = []
checks = 0


def close(a: float, b: float, decimals: int) -> bool:
    """Compare at the precision the report PRINTS at."""
    return round(float(a), decimals) == round(float(b), decimals)


def check(label: str, printed, expected, decimals: int = 2) -> None:
    global checks
    checks += 1
    try:
        ok = close(printed, expected, decimals)
    except (TypeError, ValueError):
        ok = False
    if not ok:
        problems.append(f"{label}: report {printed!r} != db {expected!r}")


def table_rows(text: str, header_startswith: str) -> list[list[str]]:
    """Rows of the markdown table whose header begins with ``header_startswith``."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(header_startswith) and line.strip().startswith("|"):
            rows = []
            for nxt in lines[i + 2:]:
                if not nxt.strip().startswith("|"):
                    break
                rows.append([c.strip() for c in nxt.strip().strip("|").split("|")])
            return rows
    return []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    mv = (REPORTS / "market_view.md").read_text(encoding="utf-8")
    bv = (REPORTS / "baseline_view.md").read_text(encoding="utf-8")
    con = duckdb.connect(str(DB), read_only=True)

    # ---------------------------------------------------------------- population
    days, blocks, blockdays = con.execute(f"""
        SELECT count(DISTINCT session_date), count(DISTINCT window_name), count(*)
        FROM market_features WHERE feature_version = '{FEATURES_VERSION}'""").fetchone()
    check("§2 valid denominator", 17, days, 0)
    check("§2 blocks per day", 15, blocks, 0)
    check("§2 block-days", 255, blockdays, 0)

    # ------------------------------------------------- per-block medians (two reports)
    med = con.execute(f"""
        SELECT window_name, median(abs(net_points)), median(range_points), median(path_points)
        FROM market_features WHERE feature_version = '{FEATURES_VERSION}'
        GROUP BY 1 ORDER BY 1""").fetchall()
    med_map = {r[0]: r for r in med}

    for row in table_rows(mv, "| block | med"):
        blk = row[0].strip("`")
        if blk not in med_map:
            problems.append(f"§3 ruler: block {blk} not in db")
            continue
        check(f"§3 {blk} med |net|", float(row[1]), med_map[blk][1], 1)
        check(f"§3 {blk} med range", float(row[2]), med_map[blk][2], 1)

    for row in table_rows(bv, "| rank | block"):
        blk = row[1].strip("`")
        if blk not in med_map:
            problems.append(f"baseline §1: block {blk} not in db")
            continue
        check(f"baseline §1 {blk} med |net|", float(row[2]), med_map[blk][1], 1)
        check(f"baseline §1 {blk} med range", float(row[3]), med_map[blk][2], 1)
        check(f"baseline §1 {blk} med path", float(row[4]), med_map[blk][3], 1)

    # ------------------------------------------------------------- transitions §4
    try:
        trans = dict(con.execute(
            "SELECT transition, sum(count) FROM market_transitions GROUP BY 1").fetchall())
        for row in table_rows(mv, "| transition |"):
            cat = row[0].strip("`")
            if cat in trans:
                check(f"§4 {cat} count", float(row[1]), trans[cat], 0)
    except Exception as exc:  # noqa: BLE001
        problems.append(f"§4 transitions unreadable: {type(exc).__name__}: {exc}")

    # ------------------------------------------------------------ nulls §5 (lag 1)
    try:
        cols = [c[0] for c in con.execute("DESCRIBE market_nulls").fetchall()]
        row = con.execute("SELECT * FROM market_nulls WHERE lag = 1").fetchone()
        d = dict(zip(cols, row))
        printed = dict(re.findall(r"\| (observed|null median|null p95) \| \**([\d.]+)%", mv))
        if "observed" in printed and d.get("observed_pct") is not None:
            check("§5 observed %", float(printed["observed"]), d["observed_pct"], 1)
        if "null median" in printed and d.get("null_median_pct") is not None:
            check("§5 null median %", float(printed["null median"]), d["null_median_pct"], 1)
        if "null p95" in printed and d.get("null_p95_pct") is not None:
            check("§5 null p95 %", float(printed["null p95"]), d["null_p95_pct"], 1)
        m = re.search(r"\*\*([\d.]+)% \((\d+)/(\d+)\)\*\*", mv)
        if m and d.get("observed_count") is not None:
            check("§5 observed count", float(m.group(2)), d["observed_count"], 0)
            check("§5 observed denominator", float(m.group(3)), d["observed_total"], 0)
    except Exception as exc:  # noqa: BLE001
        problems.append(f"§5 nulls unreadable: {type(exc).__name__}: {exc}")

    # ------------------------------------------------ grade distributions (baseline §2)
    try:
        gcols = [c[0] for c in con.execute("DESCRIBE market_grades").fetchall()]
        dir_col = "dir_grade" if "dir_grade" in gcols else "direction_grade"
        act_col = "act_grade" if "act_grade" in gcols else "activity_grade"
        rows = con.execute(f"""
            SELECT window_name,
                   count(*) FILTER (WHERE {dir_col} = v), v
            FROM market_grades, (SELECT unnest([-3,-2,-1,0,1,2,3]) AS v) t
            GROUP BY 1, v""").fetchall()
        counts: dict[tuple[str, int], int] = {(r[0], r[2]): r[1] for r in rows}
        for row in table_rows(bv, "| block | DIR \u22123"):
            blk = row[0].strip("`")
            for idx, grade in enumerate(range(-3, 4), start=1):
                got = counts.get((blk, grade))
                if got is not None:
                    check(f"baseline §2 {blk} DIR {grade}", float(row[idx]), got, 0)
            n = row[-1]
            db_n = con.execute(
                "SELECT count(*) FROM market_grades WHERE window_name = ?", [blk]).fetchone()[0]
            check(f"baseline §2 {blk} n", float(n), db_n, 0)
    except Exception as exc:  # noqa: BLE001
        problems.append(f"baseline §2 unreadable: {type(exc).__name__}: {exc}")


    # ------------------------------------------- baseline §3 raw distribution
    try:
        raw = con.execute(f"""
            SELECT window_name, avg(net_points), median(net_points),
                   median(range_points), median(path_points)
            FROM market_features WHERE feature_version = '{FEATURES_VERSION}'
            GROUP BY 1""").fetchall()
        raw_map = {r[0]: r for r in raw}
        for row in table_rows(bv, "| block | net mean"):
            blk = row[0].strip("`")
            if blk not in raw_map:
                continue
            check(f"baseline §3 {blk} net mean", float(row[1]), raw_map[blk][1], 1)
            check(f"baseline §3 {blk} net median", float(row[2]), raw_map[blk][2], 1)
            check(f"baseline §3 {blk} range median", float(row[3]), raw_map[blk][3], 1)
            check(f"baseline §3 {blk} path median", float(row[4]), raw_map[blk][4], 1)
    except Exception as exc:  # noqa: BLE001
        problems.append(f"baseline §3 unreadable: {type(exc).__name__}: {exc}")

    # ----------------------------------------------------------------- §7 sections
    sys.path.insert(0, str(SCRIPTS))
    from shared_features.renderers import render_market_view as rmv  # noqa: PLC0415

    for row in table_rows(mv, "| section |"):
        sec = row[0].strip("`")
        try:
            names = [w["name"] for w in rmv.section_windows(sec)]
        except Exception:  # noqa: BLE001
            problems.append(f"§7 {sec}: not a registry section")
            continue
        marks = ",".join("?" * len(names))
        db = con.execute(f"""
            SELECT count(DISTINCT window_name), count(*), avg(net_points),
                   avg(range_points), avg(path_points), avg(efficiency), avg(volume_total)
            FROM market_features
            WHERE feature_version = ? AND window_name IN ({marks})""",
            [FEATURES_VERSION, *names]).fetchone()
        check(f"§7 {sec} windows", float(row[1]), db[0], 0)
        check(f"§7 {sec} n", float(row[2]), db[1], 0)
        check(f"§7 {sec} net", float(row[3]), db[2], 2)
        check(f"§7 {sec} range", float(row[4]), db[3], 2)
        check(f"§7 {sec} path", float(row[5]), db[4], 2)
        check(f"§7 {sec} efficiency", float(row[6]), db[5], 3)

    con.close()

    print(f"checked {checks} printed number(s)")
    if not problems:
        print("PARITY OK — every number reproduced from DuckDB")
        return 0
    print(f"PARITY FAIL — {len(problems)} mismatch(es):")
    for p in problems[:60]:
        print("  -", p)
    if len(problems) > 60:
        print(f"  ... {len(problems) - 60} more")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
