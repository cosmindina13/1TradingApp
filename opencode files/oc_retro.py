#!/usr/bin/env python
"""oc_retro.py - deterministic "what did the workers struggle with" report from opencode.db.

WHY: the supervisor's REVIEW only reports what it CHOSE to report. The friction (failed tool
calls, retry loops, step-cap truncation, BLOCKED, empty answers) is already recorded in
`session_message` - so measure it instead of asking a model to remember it.

No LLM, no network, read-only. Every number is counted from the DB.

USAGE
  python "opencode files/oc_retro.py" --latest            # newest supervisor session + its children
  python "opencode files/oc_retro.py" --session ses_xxx
  python "opencode files/oc_retro.py" --since-hours 6     # every root session in the window
  python "opencode files/oc_retro.py" --latest --out .opencode/team/runs/<id>/retro.md
  python "opencode files/oc_retro.py" --latest --index-row   # one pipe-joined index row

SIGNALS (all counted, never inferred)
  tool_fail   state.status != completed, or output text matches an error marker
  retry       the SAME tool + SAME input hash issued more than once in one session
  blocked     assistant text contains 'BLOCKED:'
  no_review   final assistant message lacks DONE:/PARTIAL:/BLOCKED:
  empty       assistant message with no text and no tool call
  cap         no_review AND the session ended without an idle 'succeeded' outcome
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone

DB = os.path.expanduser("~/.local/share/opencode/opencode.db")
# SPECIFIC phrases only. Generic "not found" / "error:" produced false positives (a grep hit
# or a report line contains them mid-sentence), while these cannot appear by accident.
ERROR_RE = re.compile(
    r"(?i)(?:no such file or directory|cannot access|can't open file|syntaxerror|"
    r"traceback \(most recent call last\)|command not found|permission denied|"
    r"model unavailable|upstream request failed|endpoint is unavailable|timed out|"
    r"is not recognized as an internal or external command)")
REVIEW_RE = re.compile(r"\b(DONE|PARTIAL|BLOCKED):")


def connect() -> sqlite3.Connection:
    if not os.path.exists(DB):
        sys.exit(f"FATAL: opencode db not found at {DB}")
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def sessions(con, args) -> list[sqlite3.Row]:
    if args.session:
        rows = con.execute("SELECT * FROM session_v2 WHERE id=?", (args.session,)).fetchall()
        if not rows:
            sys.exit(f"FATAL: no session {args.session}")
        root = rows[0]
    elif args.since_hours:
        cut = int((time.time() - args.since_hours * 3600) * 1000)
        return con.execute(
            "SELECT * FROM session_v2 WHERE parent_id IS NULL AND time_updated>=? "
            "ORDER BY time_updated", (cut,)).fetchall()
    else:
        root = con.execute(
            "SELECT * FROM session_v2 WHERE parent_id IS NULL ORDER BY time_updated DESC LIMIT 1"
        ).fetchone()
    kids = con.execute("SELECT * FROM session_v2 WHERE parent_id=? ORDER BY time_created",
                       (root["id"],)).fetchall()
    return [root, *kids]


def analyse(con, sid: str) -> dict:
    out = {"tools": Counter(), "fail": [], "retry": [], "blocked": 0, "empty": 0,
           "texts": [], "tool_calls": 0}
    seen: dict[str, int] = defaultdict(int)
    for row in con.execute(
            "SELECT type, data FROM session_message WHERE session_id=? ORDER BY time_created", (sid,)):
        try:
            data = json.loads(row["data"] or "{}")
        except ValueError:
            continue
        for item in data.get("content", []):
            kind = item.get("type")
            if kind == "tool":
                name = item.get("name", "?")
                state = item.get("state") or {}
                inp = state.get("input") or {}
                out["tools"][name] += 1
                out["tool_calls"] += 1
                key = name + "|" + hashlib.sha1(
                    json.dumps(inp, sort_keys=True, default=str).encode()).hexdigest()[:12]
                seen[key] += 1
                if seen[key] == 2:
                    out["retry"].append((name, json.dumps(inp, default=str)[:110]))
                text = " ".join(c.get("text", "") for c in (state.get("content") or [])
                                if isinstance(c, dict))
                status = (state.get("status") or "").lower()
                # Only the HEAD of the output: a file's CONTENT can legitimately contain
                # "not found" / "error:" and would otherwise be counted as a tool failure.
                low = text[:300].lower()
                if status and status != "completed":
                    out["fail"].append((name, f"status={status}", text[:110]))
                else:
                    m = ERROR_RE.search(text[:400])
                    if m:
                        out["fail"].append((name, m.group(0).strip().lower(), text[:110]))
            elif kind == "text":
                t = item.get("text", "")
                if t.strip():
                    out["texts"].append(t)
                    if "BLOCKED:" in t:
                        out["blocked"] += 1
                elif not any(i.get("type") == "tool" for i in data.get("content", [])):
                    out["empty"] += 1
    out["final"] = out["texts"][-1] if out["texts"] else ""
    out["has_review"] = bool(REVIEW_RE.search(out["final"]))
    return out


def fmt_ts(ms: int | None) -> str:
    if not ms:
        return "?"
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%H:%M:%SZ")


def report(con, rows: list[sqlite3.Row]) -> str:
    lines = ["# opencode retro — measured friction", "",
             f"generated {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} · "
             f"{len(rows)} session(s) · source `session_message` (read-only)", ""]
    totals = Counter()
    for s in rows:
        a = analyse(con, s["id"])
        dur = (s["time_updated"] - s["time_created"]) / 1000 if s["time_updated"] else 0
        cap = (not a["has_review"]) and (s["idle_outcome"] != "succeeded")
        totals["tool_calls"] += a["tool_calls"]
        totals["fail"] += len(a["fail"])
        totals["retry"] += len(a["retry"])
        totals["blocked"] += a["blocked"]
        totals["no_review"] += 0 if a["has_review"] else 1
        lines += [
            f"## {s['agent']} · `{s['id']}`",
            "",
            f"- window: {fmt_ts(s['time_created'])} → {fmt_ts(s['time_updated'])} ({dur:.0f}s) · "
            f"idle={s['idle_outcome'] or 'running'} · model={s['model'] or '?'}",
            f"- tokens: in={s['tokens_input']} out={s['tokens_output']} "
            f"reasoning={s['tokens_reasoning']} cache_read={s['tokens_cache_read']} · cost={s['cost']}",
            f"- tool calls: {a['tool_calls']} " + (
                "(" + ", ".join(f"{k}×{v}" for k, v in a["tools"].most_common(6)) + ")" if a["tools"] else ""),
            f"- **failures: {len(a['fail'])}** · **retry loops: {len(a['retry'])}** · "
            f"BLOCKED: {a['blocked']} · empty answers: {a['empty']} · "
            f"REVIEW: {'yes' if a['has_review'] else 'NO'}" + (" · **STEP-CAP SIGNATURE**" if cap else ""),
        ]
        for name, why, snippet in a["fail"][:6]:
            lines.append(f"  - FAIL `{name}` ({why}): {snippet}")
        for name, inp in a["retry"][:4]:
            lines.append(f"  - RETRY `{name}` {inp}")
        if a["final"]:
            lines.append(f"  - final: {a['final'].strip().splitlines()[0][:160]}")
        lines.append("")
    lines += ["## Totals", "",
              f"- tool calls {totals['tool_calls']} · failures {totals['fail']} · "
              f"retry loops {totals['retry']} · BLOCKED {totals['blocked']} · "
              f"sessions without REVIEW {totals['no_review']}", ""]
    return "\n".join(lines)


def index_row(con, rows: list[sqlite3.Row], out_path: str | None) -> str:
    """One line for RETRO_INDEX.md — same family and the same counts as report()."""
    root = rows[0]
    family = [root, *con.execute(
        "SELECT * FROM session_v2 WHERE parent_id=? ORDER BY time_created",
        (root["id"],)).fetchall()]
    totals = Counter()
    for s in family:
        a = analyse(con, s["id"])
        totals["tool_calls"] += a["tool_calls"]
        totals["fail"] += len(a["fail"])
        totals["retry"] += len(a["retry"])
        totals["no_review"] += 0 if a["has_review"] else 1

    task = (root["title"] or "").strip()
    if not task:
        row = con.execute(
            "SELECT data FROM session_message WHERE session_id=? AND type='user' "
            "ORDER BY time_created LIMIT 1", (root["id"],)).fetchone()
        if row:
            try:
                task = (json.loads(row["data"] or "{}").get("text") or "").strip()
            except ValueError:
                task = ""
    # Collapse whitespace, kill pipes, then truncate: the field count can never break.
    task = (re.sub(r"\s+", " ", task).replace("|", "/").strip()[:60] or "?")

    date = (datetime.fromtimestamp(root["time_created"] / 1000, timezone.utc).strftime("%Y-%m-%d")
            if root["time_created"] else "?")
    return " | ".join([date, task, root["agent"] or "?",
                       str(totals["tool_calls"]), str(totals["fail"]), str(totals["retry"]),
                       str(totals["no_review"]), out_path or "-"])


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="measured opencode friction report")
    ap.add_argument("--session")
    ap.add_argument("--latest", action="store_true")
    ap.add_argument("--since-hours", type=float)
    ap.add_argument("--out")
    ap.add_argument("--index-row", action="store_true")
    args = ap.parse_args(argv)
    con = connect()
    rows = sessions(con, args)
    if args.index_row:
        # stdout is the row ONLY; --out still writes the full report, minus the "wrote" line.
        if args.out:
            text = report(con, rows)
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
        # Binary write: no CRLF translation — this line lands in a LF-only index file.
        sys.stdout.buffer.write((index_row(con, rows, args.out) + "\n").encode("utf-8"))
        return 0
    text = report(con, rows)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
