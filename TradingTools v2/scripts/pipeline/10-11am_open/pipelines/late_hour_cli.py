"""CLI and compact reports for the 10:20-11:15 UTC late-hour study."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from shared.population import usable_sessions
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402


HERE = Path(__file__).resolve().parent
CORE_PATH = HERE.parent / "tools" / "late_hour_windows.py"
SPEC = importlib.util.spec_from_file_location("late_hour_core_runtime", CORE_PATH)
assert SPEC is not None and SPEC.loader is not None
core = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = core
SPEC.loader.exec_module(core)

DB_PATH = Path(str(_paths.REPLAY_DB))
OUTPUT_DIR = HERE.parent / "context" / "findings"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def get_all_dates(conn: duckdb.DuckDBPyConnection) -> list[date]:
    # Population is owned by shared/population.py: 17 usable sessions of 20
    # candidates. The rollover days (07-31 / 08-05 / 08-11) are excluded
    # there, never re-derived as date literals in this file.
    sessions, _meta = usable_sessions(conn)
    return [date.fromisoformat(day) for day in sessions]


def build_aggregate_payload(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    summary = core.aggregate_results(sessions)
    shapes = summary["shape_observed_recurrence"]
    observed = {
        **{name: {"count": values["count"], "denominator": values["denominator"], "rate_pct": values["rate"]} for name, values in shapes.items()},
        "CONTEST": {
            "count": summary["contest_observed_recurrence"]["count"],
            "denominator": summary["contest_observed_recurrence"]["denominator"],
            "rate_pct": summary["contest_observed_recurrence"]["rate"],
        },
    }
    eligible = bool(summary["future_likelihood_eligible"])
    return {
        "observed_recurrence": observed,
        "conditional_rate": {},
        "future_likelihood": None,
        "future_likelihood_eligible": eligible,
        "likelihood_gate": "At least 30 complete sessions and a separate outcome test are required.",
    }


def markdown_report(result: dict[str, Any]) -> str:
    aggregate = result["aggregate"]
    lines = [
        "# NQ 10:20-11:15 UTC Late-Hour Movement",
        "",
        f"Generated: {result['generated_at_utc']}",
        f"Mode: {result['mode']}",
        f"Discovery envelope: {result['study_window_utc']}",
        f"Data: {result['database']}",
        "",
        "## Session Measurements",
        "",
        "| Date | Status | Bars | Prior | Shape | Contest |",
        "|---|---|---:|---|---|---|",
    ]
    for session in result["sessions"]:
        coverage = session.get("coverage", {})
        prior = session.get("prior", {})
        shape = session.get("shape", {}).get("shape", "NONE")
        contested = "YES" if session.get("contest", {}).get("contest_proxy") else "NO"
        bars = f"{coverage.get('observed_bars', 0)}/{coverage.get('expected_bars', 0)}"
        prior_text = f"{prior.get('direction', '-')}/{prior.get('strength', '-')}"
        lines.append(f"| {session['date']} | {session['status']} | {bars} | {prior_text} | {shape} | {contested} |")

    lines.extend([
        "",
        "## Observed Recurrence",
        "",
        "| Measurement | Count | Denominator | Rate |",
        "|---|---:|---:|---:|",
    ])
    for name, values in aggregate["observed_recurrence"].items():
        lines.append(f"| {name} | {values['count']} | {values['denominator']} | {values['rate_pct']:.1f}% |")

    lines.extend([
        "",
        f"Future likelihood: {'eligible' if aggregate['future_likelihood_eligible'] else 'not eligible'}",
        "",
        "These are observed recurrence counts from the measured sample, not a prediction.",
        "",
    ])
    return "\n".join(lines)


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent, text=True)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        Path(temporary_name).replace(path)
    except Exception:
        Path(temporary_name).unlink(missing_ok=True)
        raise


def write_outputs(result: dict[str, Any], output_dir: Path, date_label: str) -> tuple[Path, Path]:
    stem = f"late_hour_movement_{date_label}"
    json_path = output_dir / f"{stem}.json"
    markdown_path = output_dir / f"{stem}.md"
    atomic_write(json_path, json.dumps(result, indent=2, sort_keys=False) + "\n")
    atomic_write(markdown_path, markdown_report(result))
    return json_path, markdown_path


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Measure NQ movement from 10:20-11:15 UTC using 1-minute bars.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--date", type=parse_date, help="one UTC session date")
    mode.add_argument("--all-dates", action="store_true", help="all study dates in the replay range")
    parser.add_argument("--db", type=Path, default=DB_PATH)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    conn = duckdb.connect(str(args.db), read_only=True)
    try:
        dates = [args.date] if args.date is not None else get_all_dates(conn)
        sessions = [core.build_session(core.load_rows(conn, day), day) for day in dates]
    finally:
        conn.close()
    if not sessions:
        raise ValueError("no NQ sessions found in the study range")
    label = args.date.isoformat() if args.date is not None else "all"
    mode = "single" if args.date is not None else "all"
    result = {
        "mode": mode,
        "study_window_utc": "10:15-11:15",
        "database": str(args.db),
        "generated_at_utc": utc_now(),
        "sessions": sessions,
        "aggregate": build_aggregate_payload(sessions),
    }
    json_path, markdown_path = write_outputs(result, args.output_dir, label)
    complete = sum(session["status"] == "COMPLETE" for session in sessions)
    print(f"Late-hour complete: sessions={len(sessions)}, valid={complete}, json={json_path}, markdown={markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
