#!/usr/bin/env python3
"""Scribe PRO: Bonsai owns the whole note cycle — query, deduce, file.

Instead of Hermes writing a handoff JSON, Bonsai runs as a Hermes agent with
file+terminal tools and a fixed brief. It:
  1. locks the clock (--lock HH:MM) — read-only replaydata query, NO future bars
  2. reads the user's words + Hermes deductions from one small INBOX file
  3. formats the block with the exact template
  4. files it into the right session section (or writes a REVIEW_NEEDED block)
Only one file is writable: the named session .md. No .duckdb writes, no deletes.

Usage:
  python scribe_pro.py --start-only                 # ensure server (thinking profile)
  python scribe_pro.py --inbox <file.md> --session <session.md> --lock 06:55 --count 1
  python scribe_pro.py --probe
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path("E:/1TradingApp")
WRAPPER = ROOT / "agents/bonsai/dispatch_bonsai.py"
HERMES = Path("C:/Users/cosmin/AppData/Local/hermes/hermes-agent/.hermes/bin/hermes.EXE")
URL = "http://127.0.0.1:8080/v1/chat/completions"
MODEL = "bonsai-2.5-27b"
FP = "b12178"
PROMPT = ROOT / "TradingTools/miniend/scripts/testing_trading-11_26/scribe_pro_prompt.md"


def probe() -> bool:
    req = urllib.request.Request(
        URL,
        data=json.dumps({"model": MODEL,
                         "messages": [{"role": "user", "content": "say OK"}],
                         "max_tokens": 8, "temperature": 0.2}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        body = json.load(r)
    ok = body.get("choices", [{}])[0].get("message", {}).get("content", "").strip() == "OK"
    fp = body.get("system_fingerprint", "")
    print(f"probe: ok={ok} fingerprint={fp} ({'correct fork' if fp.startswith(FP) else 'WRONG BINARY'})")
    return ok and fp.startswith(FP)


def ensure_server() -> bool:
    if probe():
        return True
    print("server down — starting with dispatch_bonsai.py --start-only", file=sys.stderr)
    r = subprocess.run([sys.executable, str(WRAPPER), "--start-only", "--server-profile", "thinking"],
                       cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    return r.returncode == 0 and probe()


STATE = ROOT / "TradingTools/miniend/scripts/testing_trading-11_26/.scribe_state.json"


def auto_grid(session: Path, count: int, review_every: int, dry_run: bool = False) -> str | None:
    """If the latest Grid CSV has NEW trade numbers, file only those; else no-op."""
    import csv
    g = latest_grid(session)
    key = str(g)

    def rows_of(path: Path) -> dict[str, list[str]]:
        with path.open(newline="", encoding="utf-8-sig") as fh:
            return {r["Trade number"].strip(): r for r in csv.DictReader(fh) if r.get("Trade number", "").strip()}

    current = rows_of(g)
    # Trade numbers already in the session doc (filed rows start with "| <n> |")
    doc = session.read_text(encoding="utf-8") if session.exists() else ""
    import re
    filed = set(re.findall(r"^\|\s*(\d+)\s*\|", doc, re.M))
    new_nums = sorted(set(current) - filed, key=int)
    if not new_nums:
        print(f"auto-grid: no NEW trades in {g.name} (all {len(current)} rows already filed)")
        return None
    print(f"auto-grid: {len(new_nums)} new trade(s): {', '.join(new_nums)} of {len(current)} rows in {g.name}")

    if not dry_run:
        seen_path = STATE
        seen = set()
        if seen_path.exists():
            seen = set(json.loads(seen_path.read_text(encoding="utf-8")).get("seen_files", []))
        seen.add(key)
        seen_path.write_text(json.dumps({"seen_files": sorted(seen), "count": count}, indent=1), encoding="utf-8")

    # Write a filtered CSV with ONLY the new rows — Bonsai never sees already-filed trades.
    filtered = g.parent / ".auto_grid_new_trades.csv"
    with filtered.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(next(iter(current.values())).keys()))
        w.writeheader()
        for n in new_nums:
            w.writerow(current[n])
    print(f"auto-grid: staged {filtered.name} ({len(new_nums)} rows)")

    inbox = Path(ROOT / "TradingTools/miniend/scripts/testing_trading-11_26/.auto_grid_inbox.md")
    inbox.write_text(f"""LATEST_GRID: {filtered}
DATE_FILTER: 2026-11-26 (only file rows whose Entry time date is 11/26/2026)
kind: trade_report_update
lock: POST-SESSION
Grid source of truth: read the CSV named LATEST_GRID; P&L = Profit column exactly, net = sum of Profit.
Copy ONLY these trade numbers verbatim into ## 📊 Trades: {', '.join(new_nums)}.
Update ## 📦 Session Summary: Trades committed = total data rows in the doc's Trades table; P&L = sum of ALL rows' P&L; Win rate from all rows.
Hermes feedback: none supplied — do NOT invent feedback. File fills only.
""", encoding="utf-8")
    b = brief(inbox, session, "POST-SESSION", count, review_every)
    return b.replace(
        "The inbox is the AUTHORITATIVE source. Hermes' feedback there is already verified by scripts. DO NOT question it, DO NOT recompute it, DO NOT cross-check it against the bars. Copy its numbers verbatim.",
        "The CSV named LATEST_GRID is the source of truth for fills: copy ONLY the listed trade numbers, Profit verbatim. No Hermes feedback was supplied — do NOT invent any.")


def raw_brief(raw_text: str, session: Path, lock: str, count: int, review_every: int) -> str:
    """Your words only — Bonsai queries, deduces the template fields, and files. No Hermes inbox."""
    template = PROMPT.read_text(encoding="utf-8") if PROMPT.exists() else ""
    return f"""FILE THE USER'S PREDICTION. HARD BUDGET: 3 tool calls total. STOP when filed. Never restate steps.

STEP 1 (1 call) — locked query (READ-ONLY, no future bars):
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"
E:/1TradingApp/.venv/Scripts/python.exe _raccoon_query.py --date 2026-11-26 --from 06:30 --lock {lock} --compact
Also read obv_mfi_1min for the last 10 minutes before {lock} with the project venv.
Use ONLY bars at or before {lock}. No --to.

STEP 2 (1 call) — fill the prediction template from {PROMPT} using:
  (a) the user's words below, copied VERBATIM as the user's read, and
  (b) the locked query output for every price/time/volume number.
Never invent a number; if a value is not in the query or the user's words, write N/A.
Map the user's plan into: Status=PENDING, Prediction (≤10 words), Entry rationale, Key levels, Scenario (A/B/C), Outcome=PENDING.
Mark your interpretation [subjective-unproven].

STEP 3 (1 call) — patch {session}: insert under '## 🎯 Predictions' AFTER the last existing '### Prediction #' block (append at end of section, never above an earlier prediction); set 'Predictions recorded' = count of '### Prediction #' headers. If {count} % {review_every} == 0 prepend '🔍 REVIEW DUE — handoff #{count}'. Footer stays LAST.

FINISH: one line only — "filed prediction #<N> into ## 🎯 Predictions". No narrative, no command dump, no advice, no emoji.
HARD LIMITS: one write to {session}. No .duckdb, no delete, no commit, no extra reads.
USER'S WORDS (verbatim):
---
{raw_text}
---
{template}"""


def latest_grid(session: Path) -> Path:
    """Find the newest NinjaTrader Grid CSV in the session folder."""
    cands = sorted(session.parent.glob("NinjaTrader Grid *.csv"), key=lambda p: p.stat().st_mtime)
    if not cands:
        raise RuntimeError(f"no Grid CSV under {session.parent}")
    print(f"latest grid: {cands[-1].name}")
    return cands[-1]


def brief(inbox: Path, session: Path, lock: str, count: int, review_every: int) -> str:
    template = PROMPT.read_text(encoding="utf-8") if PROMPT.exists() else ""
    return f"""FILE THE NOTE. Your first tool call is Step 1. HARD BUDGET: 3 tool calls total. When done, STOP. Never restate these steps.

STEP 1 (1 call) — read ONLY the inbox: {inbox}
The inbox is the AUTHORITATIVE source. Hermes' feedback there is already verified by scripts. DO NOT question it, DO NOT recompute it, DO NOT cross-check it against the bars. Copy its numbers verbatim.

STEP 2 (SKIP for post-session trade reports — the inbox marks lock POST-SESSION; otherwise 1 call) — locked read:
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"
E:/1TradingApp/.venv/Scripts/python.exe _raccoon_query.py --date 2026-11-26 --from 06:30 --lock {lock} --compact
Use the printed QUICK READ line only. No --to, no bars after {lock}. DO NOT write a DISAGREEMENT line — scripts own verification.

STEP 3 (1 call) — patch {session}: format with the EXACT template in {PROMPT}, fill placeholders from the inbox, insert by marker:
  observation -> before '## 📊 Trades'
  prediction  -> under '## 🎯 Predictions'; set 'Predictions recorded' = count of '### Prediction #' headers
  trade       -> inside '## 📊 Trades' table; set 'Trades committed', 'P&L' and 'Win rate' from the inbox's Grid totals
  lesson      -> before the '*Session ...*' footer (stays LAST)
  If {count} % {review_every} == 0, prepend '🔍 REVIEW DUE — handoff #{count}'.

FINISH: one line only — "filed <kind> into <section>". No verification narrative, no command dump, no advice, no emoji.
HARD LIMITS: one write to {session}. Never touch .duckdb, no delete, no commit, no extra reads.
DO NOT DO ANYTHING ELSE.
{template}"""


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--inbox")
    p.add_argument("--session")
    p.add_argument("--lock")
    p.add_argument("--count", type=int, default=1)
    p.add_argument("--review-every", type=int, default=5)
    p.add_argument("--probe", action="store_true")
    p.add_argument("--start-only", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--stamp", action="store_true", help="inject the latest Grid CSV path into the inbox as LATEST_GRID")
    p.add_argument("--raw", help="user's raw prediction words — Bonsai queries and formats everything")
    p.add_argument("--auto-grid", action="store_true", help="silently detect a new Grid CSV; file it or no-op")
    a = p.parse_args()
    if a.probe:
        return 0 if probe() else 1
    if a.start_only:
        return 0 if ensure_server() else 1
    if not a.session:
        p.error("--session is required")
    if not (a.inbox or a.lock or a.raw or a.auto_grid):
        p.error("one of --inbox, --raw or --auto-grid is required")
    if a.auto_grid:
        text = auto_grid(Path(a.session), a.count, a.review_every, a.dry_run)
        if text is None:
            return 0
    elif a.raw:
        text = raw_brief(a.raw, Path(a.session), a.lock or "06:55", a.count, a.review_every)
    else:
        if not (a.inbox and a.lock):
            p.error("--inbox and --lock are required")
        if a.stamp:
            g = latest_grid(Path(a.session))
            inbox = Path(a.inbox)
            original = inbox.read_text(encoding="utf-8")
            line = f"LATEST_GRID: {g}\n"
            if line not in original:
                inbox.write_text(line + original, encoding="utf-8")
            print(f"stamped LATEST_GRID into {inbox.name}")
        text = brief(Path(a.inbox), Path(a.session), a.lock, a.count, a.review_every)
    if a.dry_run:
        print(text)
        return 0
    if not ensure_server():
        p.error("Bonsai server unavailable")
    cmd = [str(HERMES), "-z", text, "--provider", "bonsai", "-m", MODEL,
           "-t", "file,terminal", "--reasoning", "medium", "--in", str(ROOT), "--yolo"]
    print("dispatching Bonsai agent (one tool call per step)…")
    r = subprocess.run(cmd, cwd=ROOT)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
