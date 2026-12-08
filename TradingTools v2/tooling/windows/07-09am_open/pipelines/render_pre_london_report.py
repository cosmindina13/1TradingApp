"""render_pre_london_report.py — write findings/pre_london_latest.json.

MOVED 2026-10-01: this used to write reports/07-09am_pre_london.md, a file
whose entire body was a JSON fence. No human read it, and it sat in the
generated-reports tree pretending to be a report. It is evidence, so it now
lives in findings/ as JSON.

What changed and why:
  * OUTPUT is findings/pre_london_latest.json, not a Markdown fence.
  * The tool's payload is stored UNDER a `tool_output` key rather than being
    the whole file, so provenance (session, exit code, generated-at, tool) is
    stored beside the payload instead of in a prose header. Provenance is data,
    not decoration.
  * `--check` freshness: the JSON is written on every run, so the existing
    report-vs-evidence mtime check still applies to anything generated FROM
    it. The file itself is evidence, so it is exempt from being "newer than"
    anything; it is written fresh each run, which is the guarantee.

The file existed as a hand-run dump once: someone pasted stdout into a file and
two weeks later it looked authoritative while being stale. It is generated so
that cannot recur.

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
SNAP = (HERE.parent / "findings") / "07-09am_scan.json"
OUT = (HERE.parent / "findings") / "pre_london_latest.json"
TOOL = HERE.parent / "tools" / "event_french_market_v4.py"

SCHEMA = "miniend.pre_london/1.0"


def newest_session() -> str | None:
    pop = json.loads(SNAP.read_text(encoding="utf-8")).get("population", {})
    dates = pop.get("dates") or []
    return dates[-1] if dates else None


def main() -> int:
    ap = argparse.ArgumentParser(
        description="raw pre-London tool output -> findings/pre_london_latest.json")
    ap.add_argument("--date", help="session to dump; default is the newest scanned day")
    a = ap.parse_args()

    day = a.date or newest_session()
    if not day:
        print("ERROR: no session available; run scan_07_09am.py first")
        return 1

    r = subprocess.run([sys.executable, str(TOOL), "--date", day],
                       cwd=str(TOOL.parent), capture_output=True, text=True)
    body = (r.stdout or r.stderr or "").strip()

    if r.returncode != 0 or not body:
        print(f"ERROR: {TOOL.name} --date {day} exited {r.returncode}")
        print(body[:800])
        return 2

    # keep the payload parseable if the tool emitted valid JSON, otherwise
    # store it as text — a raw dump must never be silently discarded
    try:
        payload = json.loads(body)
        parse_ok = True
    except json.JSONDecodeError:
        payload = body
        parse_ok = False

    record = {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source": {
            "tool": TOOL.name,
            "session_date": day,
            "exit_code": r.returncode,
        },
        "payload_is_json": parse_ok,
        # run_section.py --check requires every evidence record to be able to
        # state WHICH sessions it measured. This one measures a single session,
        # so say so explicitly rather than leaving the check to infer it.
        "population": {
            "sessions": 1,
            "dates": [day],
            "first": day,
            "last": day,
            "scope": "single session; the newest scanned day unless --date is given",
        },
        "tool_output": payload,
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=2, default=str), encoding="utf-8")
    kind = "parsed JSON" if parse_ok else "raw text"
    print(f"[report] render_pre_london -> {OUT} "
          f"(session {day}, {len(body)} chars, {kind})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())