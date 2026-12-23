#!/usr/bin/env python3
"""Write the END-OF-DAY block for one trading session (read-only, stdlib only).

Emits exactly two files and never touches a DB for writing:

  miniend/rules/EOD-<session>.csv            (1 row, cols per end-of-day-template.md §2)
  miniend/trading_sessions/<session>/eod.md  (the rendered block, template §2/§4 shape)

The trader's review is taken VERBATIM from the seed narrative
(`miniend/rules/lessons-<session>.md`, the line
`- END OF DAY — trader's own review: "..."`). Everything else is derived:
perf.db (sqlite, `mode=ro`) for net/trades/blocks, INSTANCE-TABLE-v1.csv for the
verdict tally and the rule check, LESSON-TEXT-<session>.csv for the lesson count.

Spec: .opencode/team/runs/20261219-eod-1126/spec.md
Shape: miniend/docs/rules/end-of-day-template.md (§2 block, §4 worked example).
"""

from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from collections import Counter
from pathlib import Path

# Bootstrap the v2 root so `_paths` resolves (script lives at <root>/scripts/core/).
V2 = Path(__file__).resolve().parents[2]
if str(V2) not in sys.path:
    sys.path.insert(0, str(V2))
from _paths import PERF_DB  # noqa: E402

RULES = V2 / "miniend" / "rules"
SESSIONS = V2 / "miniend" / "trading_sessions"

EOD_COLUMNS = [
    "session_id",
    "review_verbatim",
    "day_net",
    "n_trades",
    "n_blocks",
    "verdicts",
    "n_lessons",
    "rule_check",
    "lesson_of_day",
    "verdict",
]

# The seed line the quote is read from — byte-exact (em dash included).
QUOTE_PREFIX = '- END OF DAY — trader\'s own review: "'
# Guard: the 11-26 review must be the recorded one, not a placeholder.
QUOTE_START = "A win, but it was by rule violation."

DEFAULT_LESSON_OF_DAY = (
    "A win by rule violation is still a violation — holding past the time stop ahead of "
    "a visible turn is not validated by the result."
)

# Display labels for the MD parenthetical notes (the counts are derived).
RULE_LABELS = {"R-ENTRY-02": "counter-trend entries"}


# ── the quote (verbatim, never normalised) ───────────────────────────────────
def parse_quote(session: str) -> str:
    """The trader's own review, verbatim, from lessons-<session>.md."""
    path = RULES / f"lessons-{session}.md"
    if not path.exists():
        raise SystemExit(f"missing seed narrative: {path}")
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith(QUOTE_PREFIX):
            continue
        body = line[len(QUOTE_PREFIX):]
        quote = body.rsplit('"', 1)[0]  # up to the LAST quote on the line
        if not quote:
            raise SystemExit(f"empty END OF DAY quote in {path}")
        if not quote.startswith(QUOTE_START):
            raise SystemExit(
                f"unexpected END OF DAY quote in {path}: {quote[:60]!r}"
            )
        return quote
    raise SystemExit(f"no END OF DAY line in {path}")


# ── derived facts ────────────────────────────────────────────────────────────
def load_facts(session: str) -> dict:
    """day_net / n_trades from `trades`, n_blocks from `session_blocks` (read-only)."""
    sid = f"{session}_NQ"
    conn = sqlite3.connect(f"file:{PERF_DB}?mode=ro", uri=True)
    try:
        day_net, n_trades = conn.execute(
            "SELECT SUM(pnl_usd), COUNT(*) FROM trades WHERE session_id = ?", (sid,)
        ).fetchone()
        n_blocks = conn.execute(
            "SELECT COUNT(*) FROM session_blocks WHERE session_id = ?", (sid,)
        ).fetchone()[0]
    finally:
        conn.close()
    if not n_trades or day_net is None:
        raise SystemExit(f"no trades for session {sid}")
    return {"day_net": float(day_net), "n_trades": int(n_trades), "n_blocks": int(n_blocks)}


def load_instance_rows() -> list[dict]:
    path = RULES / "INSTANCE-TABLE-v1.csv"
    if not path.exists():
        raise SystemExit(f"missing instance table: {path}")
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def count_lessons(session: str) -> int:
    path = RULES / f"LESSON-TEXT-{session}.csv"
    if not path.exists():
        raise SystemExit(f"missing lesson side file: {path}")
    with path.open(encoding="utf-8") as fh:
        return sum(1 for _ in csv.DictReader(fh))


def _verdict(row: dict) -> str:
    return (row.get("verdict") or "").strip().upper()


def verdict_tally(rows: list[dict]) -> str:
    """`COMPLIED/VIOLATED/UNKNOWN` counts, in that order."""
    tally = Counter(_verdict(r) for r in rows)
    return (
        f"{tally.get('COMPLIED', 0)}/{tally.get('VIOLATED', 0)}/"
        f"{tally.get('UNKNOWN', 0)}"
    )


def top_entry_rule(rows: list[dict]) -> tuple[str | None, int]:
    """Most frequent R-ENTRY-* id on VIOLATED rows; ties by earliest time_utc then lesson_id."""
    counts: Counter = Counter()
    first_seen: dict[str, tuple[str, str]] = {}
    for row in rows:
        if _verdict(row) != "VIOLATED":
            continue
        seen = ((row.get("time_utc") or "").strip(), (row.get("lesson_id") or "").strip())
        for rid in (row.get("rule_ids") or "").split("|"):
            rid = rid.strip()
            if not rid.startswith("R-ENTRY-"):
                continue
            counts[rid] += 1
            if rid not in first_seen or seen < first_seen[rid]:
                first_seen[rid] = seen
    if not counts:
        return None, 0
    rid = min(counts, key=lambda r: (-counts[r], first_seen[r]))
    return rid, counts[rid]


def rule_check(rows: list[dict]) -> tuple[str, list[tuple[str, int]]]:
    """`R-MGMT-01|R-ENTRY-xx` (or '-'), plus the (id, count) pairs for the MD notes.

    R-MGMT-01's condition is MAE>=MFE, which is exactly the VIOLATED verdict rule,
    so it is flagged whenever any row is VIOLATED.
    """
    n_violated = sum(1 for r in rows if _verdict(r) == "VIOLATED")
    parts: list[tuple[str, int]] = []
    if n_violated:
        parts.append(("R-MGMT-01", n_violated))
    entry, count = top_entry_rule(rows)
    if entry:
        parts.append((entry, count))
    return ("|".join(rid for rid, _ in parts) if parts else "-"), parts


def _rule_note(rule_id: str, count: int) -> str:
    if rule_id == "R-MGMT-01":
        return f"MAE>=MFE diagnostic on all {count} VIOLATED trades"
    return f"{RULE_LABELS.get(rule_id, 'entry-rule violation')}, {count} violated trades"


# ── build / render / write ───────────────────────────────────────────────────
def build_row(session: str, lesson_of_day: str) -> tuple[dict, list[tuple[str, int]]]:
    facts = load_facts(session)
    rows = load_instance_rows()
    rule_text, notes = rule_check(rows)
    row = {
        "session_id": f"{session}_NQ",
        "review_verbatim": parse_quote(session),
        "day_net": f"{facts['day_net']:.2f}",
        "n_trades": facts["n_trades"],
        "n_blocks": facts["n_blocks"],
        "verdicts": verdict_tally(rows),
        "n_lessons": count_lessons(session),
        "rule_check": rule_text,
        "lesson_of_day": lesson_of_day,
        "verdict": "VIOLATED" if rule_text not in ("", "-") else "CLEAN",
    }
    return row, notes


def write_csv(row: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
        writer.writerow(EOD_COLUMNS)
        writer.writerow([row[col] for col in EOD_COLUMNS])


def render_md(session: str, row: dict, notes: list[tuple[str, int]]) -> str:
    net = row["day_net"]
    net_txt = net if net.startswith("-") else f"+{net}"
    if notes:
        check = " · ".join(f"{rid} ({_rule_note(rid, n)})" for rid, n in notes)
    else:
        check = "-"
    lines = [
        f"# {session} — end of day",
        "",
        "## END OF DAY — trader's own review",
        "",
        f'**Review (verbatim):** "{row["review_verbatim"]}"',
        "",
        f"**Session facts:** net {net_txt} on {row['n_trades']} trades · "
        f"blocks {row['n_blocks']} · verdicts {row['verdicts']} "
        f"(COMPLIED/VIOLATED/UNKNOWN) · lessons {row['n_lessons']}",
        "",
        f"**Rule check:** {check}",
        "",
        f"**Lesson of the day:** {row['lesson_of_day']}",
        "",
        f"**Verdict:** {row['verdict']}",
    ]
    return "\n".join(lines) + "\n"


# ── the EOD lesson row (34-col, same schema as INSTANCE-TABLE-v1.csv) ────────
# Per lesson-template.md §1b: the day-close review is ONE MORE lesson row, so it
# lands in the same `lessons` table and rides the same upload path.
LESSON_COLUMNS = [
    "lesson_id", "date", "time_utc", "window", "verdict",
    "block_seq", "prediction_ref", "observation_ref", "trade_ref",
    "event_desc", "lesson_text", "rule_ids", "cluster",
    "A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4",
    "outcome", "mae_usd", "mfe_usd", "pnl_usd", "exit_type", "duration_sec",
    "recurrence_count", "escalation_state", "source",
]


def build_lesson_row(session: str, row: dict) -> dict:
    """Map the EOD row onto the 34-col lesson schema (one row, lesson_id ...-EOD)."""
    lesson_id = f"L-{session}-EOD"
    out = {c: "-" for c in LESSON_COLUMNS}
    out.update({
        "lesson_id": lesson_id,
        "date": session,
        "time_utc": "close",
        "window": "post-session",
        "verdict": row["verdict"],
        "block_seq": "-",
        "prediction_ref": "-",
        "observation_ref": "-",
        "trade_ref": "-",
        "event_desc": row["review_verbatim"],      # the trader's quote, verbatim
        "lesson_text": row["lesson_of_day"],
        "rule_ids": row["rule_check"] if row["rule_check"] not in ("", "-") else "-",
        "cluster": "-",
        "A1": "?", "A2": "?", "A3": "?", "A4": "?",
        "B1": "?", "B2": "?", "B3": "?", "B4": "?",
        "C1": "?", "C2": "?", "C3": "?", "C4": "?",
        "outcome": (
            f"net {row['day_net']} on {row['n_trades']} trades · "
            f"blocks {row['n_blocks']} · verdicts {row['verdicts']}"
        ),
        "mae_usd": "-", "mfe_usd": "-", "pnl_usd": "-",
        "exit_type": "-", "duration_sec": "-",
        "recurrence_count": "1",
        "escalation_state": "close",
        "source": "eod_write.py",
    })
    return out


def write_lesson_row_csv(lesson_row: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=LESSON_COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerow(lesson_row)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the END-OF-DAY CSV + MD for one trading session (read-only)."
    )
    parser.add_argument(
        "--session",
        metavar="DATE",
        default="2026-11-26",
        help="bare date, e.g. 2026-11-26 (session_id = <date>_NQ)",
    )
    parser.add_argument(
        "--out",
        metavar="CSV",
        default=None,
        help="output CSV (default: miniend/rules/EOD-<session>.csv)",
    )
    parser.add_argument(
        "--md",
        metavar="MD",
        default=None,
        help="output Markdown (default: miniend/trading_sessions/<session>/eod.md)",
    )
    parser.add_argument(
        "--lesson-out",
        metavar="CSV",
        default=None,
        help="output the 34-col EOD lesson row (default: miniend/rules/LESSON-EOD-<session>.csv)",
    )
    parser.add_argument(
        "--lesson-of-day",
        dest="lesson_of_day",
        default=DEFAULT_LESSON_OF_DAY,
        help="the one-sentence takeaway (default: the owner-authored 11-26 line)",
    )
    args = parser.parse_args(argv)

    session = args.session
    out_csv = Path(args.out) if args.out else RULES / f"EOD-{session}.csv"
    out_md = Path(args.md) if args.md else SESSIONS / session / "eod.md"

    row, notes = build_row(session, args.lesson_of_day)
    write_csv(row, out_csv)
    lesson_out = Path(args.lesson_out) if args.lesson_out else RULES / f"LESSON-EOD-{session}.csv"
    write_lesson_row_csv(build_lesson_row(session, row), lesson_out)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(render_md(session, row, notes), encoding="utf-8")

    print(f"csv={out_csv}")
    print(f"lesson_row={lesson_out}")
    print(f"md={out_md}")
    print(
        f"session_id={row['session_id']} day_net={row['day_net']} "
        f"trades={row['n_trades']} blocks={row['n_blocks']} "
        f"verdicts={row['verdicts']} lessons={row['n_lessons']} "
        f"rule_check={row['rule_check']} verdict={row['verdict']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
