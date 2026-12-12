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
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

# v2 strip (S7 Step 1): this file now lives at TradingTools v2/scripts/live/scribe/,
# so parents[3] is the v2 root. ROOT is the app root (it holds agents/bonsai/), taken
# from _paths.py which is the single anchor for the v2 tree.
_V2_ROOT = Path(__file__).resolve().parents[3]
if str(_V2_ROOT) not in sys.path:
    sys.path.insert(0, str(_V2_ROOT))
from _paths import APP_ROOT as ROOT  # noqa: E402
WRAPPER = ROOT / "agents/bonsai/dispatch_bonsai.py"
HERMES = Path("C:/Users/cosmin/AppData/Local/hermes/hermes-agent/.hermes/bin/hermes.EXE")
URL = "http://127.0.0.1:8080/v1/chat/completions"
MODEL = "bonsai-2.5-27b"
FP = "b12178"
HERE = Path(__file__).resolve().parent
PROMPT = HERE / "scribe_pro_prompt.md"


def session_date(session: Path) -> str:
    """Derive YYYY-MM-DD from a session filename like 2026-11-26_NQ_EU.md."""
    import re
    m = re.match(r"(\d{4}-\d{2}-\d{2})", session.name)
    if not m:
        raise RuntimeError(f"cannot derive date from session filename: {session.name}")
    return m.group(1)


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
    raw = body.get("choices", [{}])[0].get("message", {}).get("content", "")
    # Thinking-off profile still emits an empty think block from the chat template
    # (#186) — strip it before the exact-OK check so probe works in both profiles.
    content = re.sub(r"</?think>", "", raw).strip()
    ok = content == "OK"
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


STATE = HERE / ".scribe_state.json"


def fragment_dir(session: Path) -> Path:
    """Append-only fragment directory for a session (S2 N1).

    Fragments live beside the session doc under journal/<date>/ — the day file
    is *generated* from them at block close, never patched live. This prevents
    the silent overwrite of a live prediction by a later in-place render.
    """
    return session.parent / "journal" / session_date(session)


def fragment_path(session: Path, kind: str, stamp: str) -> Path:
    """Deterministic, collision-free fragment filename: <HHMMSS>_<kind>.md."""
    d = fragment_dir(session)
    d.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^0-9A-Za-z]", "", stamp.replace(":", "")) or "NOTE"
    return d / f"{safe}_{kind}.md"


def fragment_directive(session: Path) -> str:
    """STEP-3 body: write ONE fragment file, never patch the session doc.

    The block text is unchanged (same templates); only the destination moves.
    A fragment is a NEW file each time, so appends can never overwrite a live
    prediction and no .bak-pre-* chain is produced.
    """
    d = fragment_dir(session)
    return (
        f"write ONE new fragment file under {d} using the exact template in {PROMPT}. "
        f"Filename: <HHMMSS>_<kind>.md (kind = observation|prediction|trade|lesson; "
        f"HHMMSS = the note's UTC lock time, colon-free). CREATE it — never edit {session.name}, "
        f"never edit an existing fragment. If the file already exists, suffix -2, -3. The block text "
        f"is the same template as before; only the destination changed. Do NOT patch the session doc."
    )


def auto_grid(session: Path, count: int, review_every: int, dry_run: bool = False) -> str | None:
    """File Grid rows whose ENTRY TIME is not already in the session doc.

    Dedupe key is entry date+time (not the trade number): exports can renumber
    or repeat a tag for a genuinely new trade. The doc stores HH:MM:SS in its
    Time column; the CSV stores 'M/D/YYYY H:MM:SS AM/PM' — normalise both.
    """
    import csv
    g = latest_grid(session)
    key = str(g)

    def rows_of(path: Path) -> dict[str, dict]:
        with path.open(newline="", encoding="utf-8-sig") as fh:
            return {entry_key(r.get("Entry time", "")): r for r in csv.DictReader(fh)
                    if r.get("Entry time", "").strip()}

    def entry_key(raw: str) -> str:
        """'11/26/2026 7:58:48 AM' -> '11/26/2026 07:58:48'."""
        raw = raw.strip()
        try:
            from datetime import datetime
            return datetime.strptime(raw, "%m/%d/%Y %I:%M:%S %p").strftime("%m/%d/%Y %H:%M:%S")
        except ValueError:
            return raw

    current = rows_of(g)
    # Entry times already in the session doc: Time column is 'HH:MM:SS→HH:MM:SS'.
    # Entry times already filed: read the session doc AND every fragment in
    # journal/<date>/ (fragments are the live write in S2 N1 fragment mode).
    doc_parts = [session.read_text(encoding="utf-8")] if session.exists() else []
    fdir = fragment_dir(session)
    if fdir.exists():
        doc_parts += [p.read_text(encoding="utf-8") for p in sorted(fdir.glob("*.md"))]
    doc = "\n".join(doc_parts)
    import re
    sdate = session_date(session)  # YYYY-MM-DD from filename
    mm, dd = sdate[5:7], sdate[8:10]
    filed_times = set(re.findall(r"^\|\s*\d+\s*\|[^|]*\|[^|]*\|\s*(\d{2}:\d{2}:\d{2})→", doc, re.M))
    # Fragments may also carry a plain "Entry→Exit HH:MM:SS→HH:MM:SS" cell.
    filed_times |= set(re.findall(r"\b(\d{2}:\d{2}:\d{2})→\d{2}:\d{2}:\d{2}\b", doc))
    filed = {f"{mm}/{dd}/{sdate[:4]} {t}" for t in filed_times}
    new_keys = [k for k in current if k not in filed]
    if not new_keys:
        print(f"auto-grid: no NEW trades in {g.name} (all {len(current)} rows already filed)")
        return None
    print(f"auto-grid: {len(new_keys)} new trade(s) by ENTRY TIME in {g.name}: "
          f"{', '.join(current[k]['Trade number'].strip() + '@' + k for k in new_keys)}")

    # Staging files live in the session's .scribe/ dir, never beside the module
    # (LIMITATIONS §3) and never in a day container.
    SDIR = session.parent / ".scribe"
    SDIR.mkdir(parents=True, exist_ok=True)
    seen_path = SDIR / ".scribe_state.json"
    if not dry_run:
        seen = set()
        if seen_path.exists():
            seen = set(json.loads(seen_path.read_text(encoding="utf-8")).get("seen_files", []))
        seen.add(key)
        seen_path.write_text(json.dumps({"seen_files": sorted(seen), "count": count}, indent=1), encoding="utf-8")

    # Write a filtered CSV with ONLY the new rows — Bonsai never sees already-filed trades.
    filtered = SDIR / ".auto_grid_new_trades.csv"
    with filtered.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(next(iter(current.values())).keys()))
        w.writeheader()
        for k in new_keys:
            w.writerow(current[k])
    print(f"auto-grid: staged {filtered.name} ({len(new_keys)} rows)")
    new_nums = [current[k]['Trade number'].strip() for k in new_keys]

    inbox = SDIR / ".auto_grid_inbox.md"
    inbox.write_text(f"""LATEST_GRID: {filtered}
DATE_FILTER: 2026-11-26 (only file rows whose Entry time date is 11/26/2026)
kind: trade_report_update
lock: POST-SESSION
Grid source of truth: read the CSV named LATEST_GRID; P&L = Profit column exactly, net = sum of Profit.
File a kind=trade fragment containing ONLY these NEW ENTRY TIMES: {', '.join(new_keys)}.
The trade number on this export may be reused from an older trade — identify rows by Entry time, never by trade number. Use the NEXT unused number across the session doc and all existing fragments.
Do NOT edit the session doc; the renderer rolls up trades/summary at block close.
Hermes feedback: none supplied — do NOT invent feedback. File fills only.
""", encoding="utf-8")
    b = brief(inbox, session, "POST-SESSION", count, review_every)
    sdate = session_date(session)
    b = b.replace("2026-11-26", sdate).replace("11/26/2026", sdate[5:7] + "/" + sdate[8:10] + "/" + sdate[:4])
    return b.replace(
        "The inbox is the AUTHORITATIVE source. Hermes' feedback there is already verified by scripts. DO NOT question it, DO NOT recompute it, DO NOT cross-check it against the bars. Copy its numbers verbatim.",
        "The CSV named LATEST_GRID is the source of truth for fills: copy ONLY the listed ENTRY TIMES' rows, Profit verbatim. The CSV trade number may be reused — identify by Entry time and append with the NEXT unused number in the doc. No Hermes feedback was supplied — do NOT invent any.")


def raw_brief(raw_text: str, session: Path, lock: str, count: int, review_every: int) -> str:
    """Your words only — Bonsai queries, deduces the template fields, and files. No Hermes inbox."""
    template = PROMPT.read_text(encoding="utf-8") if PROMPT.exists() else ""
    return f"""TRADING ROLE: You are a trading-session note clerk. File the user's prediction into the named session doc with the exact template. Do NOT trade, advise, or investigate data beyond the steps below.
FILE THE USER'S PREDICTION. HARD BUDGET: 3 tool calls total. STOP when filed. Never restate steps.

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

STEP 3 (1 call) — {fragment_directive(session)} Insert the prediction block (kind=prediction) exactly per the template; do not append it to any existing file's section. Pronounce nothing about '## 🎯 Predictions' ordering — the renderer sorts by filename. If {count} % {review_every} == 0 record the review marker inside the fragment.

FINISH: one line only — "filed prediction #<N> as a fragment". No narrative, no command dump, no advice, no emoji.
HARD LIMITS: one new fragment file only. Never edit {session.name}. No .duckdb, no delete, no commit, no extra reads.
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
    return f"""TRADING ROLE: You are a trading-session note clerk. File the note into the named session doc with the exact template. Do NOT trade, advise, re-analyse the market, or investigate the data beyond the steps below.
FILE THE NOTE. Your first tool call is Step 1. HARD BUDGET: 3 tool calls total. When done, STOP. Never restate these steps.

STEP 1 (1 call) — read ONLY the inbox: {inbox}
The inbox is the AUTHORITATIVE source. Hermes' feedback there is already verified by scripts. DO NOT question it, DO NOT recompute it, DO NOT cross-check it against the bars. Copy its numbers verbatim.

STEP 2 (SKIP for post-session trade reports — the inbox marks lock POST-SESSION; otherwise 1 call) — locked read:
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"
E:/1TradingApp/.venv/Scripts/python.exe _raccoon_query.py --date 2026-11-26 --from 06:30 --lock {lock} --compact
Use the printed QUICK READ line only. No --to, no bars after {lock}. DO NOT write a DISAGREEMENT line — scripts own verification.

STEP 3 (1 call) — {fragment_directive(session)} Write the note as a fragment; the block text is per-template regardless of kind:
  observation -> kind=observation
  prediction  -> kind=prediction
  trade       -> kind=trade (one row per fragment OR a small multi-row table fragment; next unused # per the inbox)
  lesson      -> kind=lesson
  The renderer merges fragments into the day file at block close; do not touch {session.name}.

FINISH: one line only — "filed <kind> as a fragment". No verification narrative, no command dump, no advice, no emoji.
HARD LIMITS: one new fragment file only. Never edit {session.name}. Never touch .duckdb, no delete, no commit, no extra reads.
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
    sdate = session_date(Path(a.session))
    def dated(t: str) -> str:
        return t.replace("2026-11-26", sdate)
    if a.auto_grid:
        text = auto_grid(Path(a.session), a.count, a.review_every, a.dry_run)
        if text is None:
            return 0
    elif a.raw:
        text = dated(raw_brief(a.raw, Path(a.session), a.lock or "06:55", a.count, a.review_every))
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
        text = dated(brief(Path(a.inbox), Path(a.session), a.lock, a.count, a.review_every))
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
