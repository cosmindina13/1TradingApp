"""render_pre_london_report.py — regenerate reports/07-09am_pre_london.md.

The report existed as a hand-run dump: someone typed the command, pasted the
stdout into a file, and nothing recorded which session it covered. Two weeks
later the file looked authoritative and was out of date.

This makes it generated. It runs `event_french_market_v4.py` for the newest
session in the population and writes the tool's own output verbatim -- no
summarising, because a summary of a raw dump is just a rumour.

    python render_pre_london_report.py
    python render_pre_london_report.py --date 2026-08-10
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAP = HERE / "findings" / "07-09am_scan.json"
OUT = HERE / "reports" / "07-09am_pre_london.md"
TOOL = HERE / "event_french_market_v4.py"


def newest_session() -> str | None:
    pop = json.loads(SNAP.read_text(encoding="utf-8")).get("population", {})
    dates = pop.get("dates") or []
    return dates[-1] if dates else None


def main() -> int:
    ap = argparse.ArgumentParser(description="raw pre-London tool dump")
    ap.add_argument("--date", help="session to dump; default is the newest scanned day")
    a = ap.parse_args()

    day = a.date or newest_session()
    if not day:
        print("ERROR: no session available; run scan_07_09am.py first")
        return 1

    r = subprocess.run([sys.executable, str(TOOL), "--date", day],
                       cwd=str(HERE), capture_output=True, text=True)
    body = (r.stdout or r.stderr or "").strip()

    if r.returncode != 0 or not body:
        print(f"ERROR: {TOOL.name} --date {day} exited {r.returncode}")
        print(body[:800])
        return 2

    stamp = datetime.now(timezone.utc).isoformat()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        f"# 07:00-09am — Pre-London scanner (06:45-07:50 UTC)\n\n"
        f"Source: `event_french_market_v4.py` · session **{day}** · "
        f"exit code {r.returncode} · generated {stamp}\n\n"
        "_Raw tool output, verbatim. No summarising, no interpretation - "
        "this file is the tool's own report so it can be checked against "
        "the source._\n\n"
        f"```json\n{body}\n```\n",
        encoding="utf-8")
    print(f"wrote {OUT} (session {day}, {len(body)} chars of tool output)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
