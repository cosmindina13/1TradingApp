"""Read-only regime volume diagnostics for UTC 06:00-13:30.

The tool queries bars_1min once, calculates one-hour regime metrics plus
30-minute diagnostic subwindows, and writes compact JSON/Markdown evidence.
It does not update the database, create labels, or define thresholds.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Sequence

import duckdb

# Allow direct execution by file path: .../scripts/tools/volume_regime_diagnostics.py
SCRIPTS_ROOT = Path(__file__).resolve().parents[1]
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))
from shared.query import query_feature_rows
from shared.volume import DEFAULT_WINDOWS_30M, DEFAULT_REGIMES

DB_PATH = Path("E:/1TradingApp/TradingTools/data/replaydata.duckdb")
INSTRUMENT = "NQ"
RESOLUTION = "1min"
START = time(6, 0)
END = time(13, 30)
FEATURE_VERSION = "market_features_30m/1"


def parse_date(value: str) -> date:
    return date.fromisoformat(value)


def fetch_feature_days(conn: duckdb.DuckDBPyConnection) -> list[date]:
    rows = conn.execute(
        "SELECT DISTINCT session_date FROM market_features_30m "
        "WHERE instrument = ? AND feature_version = ? ORDER BY 1",
        [INSTRUMENT, FEATURE_VERSION],
    ).fetchall()
    return [row[0] for row in rows]


def fetch_feature_rows(conn: duckdb.DuckDBPyConnection, days: list[date]) -> dict[date, list[dict[str, Any]]]:
    if not days:
        return {}
    rows = query_feature_rows(
        conn,
        instrument=INSTRUMENT,
        start_day=min(days),
        end_day=max(days),
        start_utc=f"{min(days).isoformat()} 06:00:00",
        end_utc=f"{max(days).isoformat()} 13:30:00",
        feature_version=FEATURE_VERSION,
    )
    columns = [item[0] for item in conn.execute(f"SELECT * FROM market_features_30m WHERE feature_version = '{FEATURE_VERSION}' LIMIT 0").description]
    output: dict[date, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        output[row[1]].append(dict(zip(columns, row)))
    return output


def summarize(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "mean": None, "median": None, "minimum": None, "maximum": None}
    ordered = sorted(values)
    middle = len(ordered) // 2
    median = ordered[middle] if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2
    return {
        "count": len(values),
        "mean": round(statistics.mean(values), 2),
        "median": round(median, 2),
        "minimum": round(ordered[0], 2),
        "maximum": round(ordered[-1], 2),
    }


def build_diagnostics(days: Sequence[date], rows_by_day: dict[date, list[dict[str, Any]]]) -> dict[str, Any]:
    regime_values: dict[str, list[float]] = defaultdict(list)
    sub_values: dict[str, list[float]] = defaultdict(list)
    sessions = []
    for day in days:
        rows = rows_by_day.get(day, [])
        rows_by_start = {row["window_start_utc"].strftime("%H:%M"): row for row in rows}
        hourly_coverage: dict[str, str] = {}
        hourly_values: dict[str, list[tuple[float, int]]] = defaultdict(list)
        sub_metrics = {}
        for window in DEFAULT_WINDOWS_30M:
            row = rows_by_start.get(window["start"], {})
            coverage_status = row.get("coverage_status", "MISSING")
            average = row.get("volume_average")
            if coverage_status == "COMPLETE" and average is not None:
                sub_values[window["name"]].append(float(average))
                hourly_values[window["parent_regime"]].append((float(average), int(row.get("bar_count") or 0)))
            sub_metrics[window["name"]] = {
                "start_utc": window["start"],
                "end_utc": window["end"],
                "parent_regime": window["parent_regime"],
                "expected_bars": row.get("expected_bars", 30),
                "observed_bars": row.get("bar_count", 0),
                "missing_bars": row.get("missing_bars", 30),
                "duplicate_bars": row.get("duplicate_bars", 0),
                "coverage_status": coverage_status,
                "volume_average": round(average, 2) if average is not None else None,
            }
        for regime in DEFAULT_REGIMES:
            children = hourly_values[regime["name"]]
            expected_children = sum(1 for window in DEFAULT_WINDOWS_30M if window["parent_regime"] == regime["name"])
            if children and len(children) == expected_children:
                total_bars = sum(count for _, count in children)
                hourly_coverage[regime["name"]] = "COMPLETE"
                if total_bars:
                    regime_values[regime["name"]].append(sum(value * count for value, count in children) / total_bars)
            else:
                hourly_coverage[regime["name"]] = "MISSING" if not children else "PARTIAL"
        sessions.append({"session_date": day.isoformat(), "hourly_coverage": hourly_coverage, "subwindows": sub_metrics})
    regime_summary = {name: summarize(regime_values.get(name, [])) for name in (item["name"] for item in DEFAULT_REGIMES)}
    ordered_names = [item["name"] for item in DEFAULT_REGIMES]
    changes = []
    for previous, current in zip(ordered_names, ordered_names[1:]):
        before = regime_summary[previous]["mean"]
        after = regime_summary[current]["mean"]
        changes.append({"from": previous, "to": current, "change_pct": round((after / before - 1) * 100, 2) if before and after else None})
    return {
        "schema_version": "volume_regime_diagnostics/2",
        "source": {"table": "market_features_30m", "feature_version": FEATURE_VERSION},
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "instrument": INSTRUMENT,
        "time_basis": "UTC",
        "resolution": RESOLUTION,
        "scope": {"start_utc": "06:00", "end_utc": "13:30", "end_is_exclusive": True},
        "sample": {"candidate_dates": len(days), "dates": [day.isoformat() for day in days]},
        "regime_summary": regime_summary,
        "regime_change_pct": changes,
        "subwindow_summary": {item["name"]: summarize(sub_values.get(item["name"], [])) for item in DEFAULT_WINDOWS_30M},
        "sessions": sessions,
    }


def render_markdown(result: dict[str, Any]) -> str:
    lines = [
        "# Volume regime diagnostics", "",
        "- Scope: `06:00-13:30 UTC` (end exclusive)",
        f"- Candidate sessions: **{result['sample']['candidate_dates']}**",
        f"- Resolution: `{result['resolution']}`", "",
        "## One-hour regimes", "",
        "| Regime | Complete sessions | Mean | Median | Min | Max |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, values in result["regime_summary"].items():
        lines.append(f"| {name} | {values['count']} | {values['mean']} | {values['median']} | {values['minimum']} | {values['maximum']} |")
    lines += ["", "## Mean change versus previous regime", "", "| Transition | Change |", "|---|---:|"]
    for change in result["regime_change_pct"]:
        lines.append(f"| {change['from']} → {change['to']} | {change['change_pct']}% |")
    lines += ["", "## 30-minute diagnostic subwindows", "", "| Window UTC | Complete sessions | Mean | Median |", "|---|---:|---:|---:|"]
    for name, values in result["subwindow_summary"].items():
        lines.append(f"| {name.replace('_', '-')} | {values['count']} | {values['mean']} | {values['median']} |")
    lines += ["", "All figures are descriptive observed means, not predictive probabilities or trading thresholds."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--date", type=parse_date, help="Run one YYYY-MM-DD UTC session")
    parser.add_argument("--output", type=Path, help="Output base path; .json/.md are written")
    args = parser.parse_args(argv)
    conn = duckdb.connect(str(args.db), read_only=True)
    try:
        available_days = fetch_feature_days(conn)
        days = [args.date] if args.date else available_days
        rows_by_day = fetch_feature_rows(conn, days)
    finally:
        conn.close()
    result = build_diagnostics(days, rows_by_day)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        json_path = args.output if args.output.suffix == ".json" else args.output.with_suffix(".json")
        md_path = args.output.with_suffix(".md")
        json_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        md_path.write_text(render_markdown(result), encoding="utf-8")
        print(json.dumps({"json": str(json_path), "markdown": str(md_path)}))
    else:
        print(render_markdown(result), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
