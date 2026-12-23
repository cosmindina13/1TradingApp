#!/usr/bin/env python3
"""
loop_state.py — the Trading PRODUCTION build queue.

Reads the gate table out of BUILD_STRATEGY.md (source of truth), tracks which
gates are done, and emits the NEXT gate as a self-contained brief for a worker.

Usage:
    py loop_state.py --list          # show all gates + status
    py loop_state.py --next          # print the next gate id
    py loop_state.py --brief <GATE>  # print a full worker brief to stdout
    py loop_state.py --done <GATE>   # mark a gate done (records evidence)
    py loop_state.py --status        # json status

State lives in loop_state.json next to this file.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent
PLANS = V2 / "Plans" / "Approved plan (not started)" / "Trading PRODUCTION"
STATE = HERE / "loop_state.json"

# The gate queue, in canonical order, from BUILD_STRATEGY.md §3 and MANIFEST.md.
# (id, phase, plan_report, one-line goal, verifier)
GATES = [
    ("P0.1", "FREEZE", "S1_FINAL.md",
     "Pin the DB root by sha256 + object count; arm the forbidden-root hard error.",
     "06_datasource.tsv has 1 ACTIVE + 1 FORBIDDEN; a query against E:/1TradingApp/data RAISES."),
    ("P0.2", "FREEZE", "S4_FINAL.md",
     "One CSV parser only (csv_to_index_md). Settle the --session-md sink and the session_id fingerprint.",
     "grep for a second DictReader = 0; fingerprint includes session_id; --dry-run prints a fragment block."),
    ("P0.3", "FREEZE", "BUILD_STRATEGY.md",
     "Apply the 6 blocking plan-drift corrections from BUILD_STRATEGY §6.",
     "Edits landed in Trading PRODUCTION/*.md; MANIFEST sha256 table re-headered."),
    ("P1.1", "MATERIAL", "S5_FINAL.md",
     "Copy scripts/ + etl/ keepers + query-ai-scripts/ into the v2 tree; strip __pycache__.",
     "find counts equal source; compileall exits 0."),
    ("P1.2", "MATERIAL", "S5_FINAL.md",
     "Path sweep: every absolute literal confined to _paths.py; remove the hardcoded sys.path.insert.",
     "grep 'TradingTools[/\\\\]data' = EMPTY; run_section.py --check exit 0."),
    ("P1.3", "MATERIAL", "S5_FINAL.md",
     "Legacy proof-of-equivalence: 3 dates v1 vs v2 evidence JSON byte-diff.",
     "0 diffs on 07-31/08-05/08-11 excluded rollover dates."),
    ("P2.1", "STRUCTURE", "S1_FINAL.md",
     "Sky build: every directory + .role marker + root_manifest.json from S1 §2 verbatim.",
     "Every path has .role; 0 nodes outside the frozen listing."),
    ("P2.2", "STRUCTURE", "S6_FINAL.md",
     "Pointer audit before freeze: 12 dead rename-intents; skill descriptions <= 60 chars.",
     "Pointer map has 12 rows with intent; awk desc-length gate = 0 over cap."),
    ("P2.3", "STRUCTURE", "S4_FINAL.md",
     "Corpus migration: 20-file corpus into 6 day containers (needs S3-G9 evidence->DB first).",
     "6 day files; md5 survivor map; grep -ri sessons = 0 in new paths."),
    ("P2.4", "STRUCTURE", "S1_FINAL.md",
     "Tree freeze: freeze paths, record_class + source_layer on every row schema.",
     "04_verbatim-packages.tsv child-for-child = 493 non-pyc."),
    ("P3.1", "RECORDS", "S4_FINAL.md",
     "Fills census 504/$22,374.36 via parse_grid_csv. NOT a new parser.",
     "count(distinct fill_id)=504; 07-27=111/$5,852.24; no row dated 12-07/08."),
    ("P3.2", "RECORDS", "S3_FINAL.md",
     "Evidence->DB before archive: 8 dated rules + trade evidence, read_only=False here only.",
     "Evidence rows queryable; DB hash changed only here and re-pinned."),
    ("P3.3", "RECORDS", "S1_FINAL.md",
     "Template + schema freeze: 32-rule namespace, ONE frozen 8-section template.",
     "0 unresolved R-IDs; 8 sections; no '___'."),
    ("P3.4", "RECORDS", "S2_FINAL.md",
     "Day-file render prototype: fragments -> day file, one way.",
     "Second render byte-identical; day-net = sum block-net diff 0.00."),
    ("P4.1", "HARDEN", "S6_FINAL.md",
     "Skills: 7 constant columns + spread; sell-gate two owners two windows; desc gate green.",
     "Per-window recorded with baselines; skill desc gate green."),
    ("P4.2", "HARDEN", "S1_FINAL.md",
     "Delete gate: old folders + 21 plan docs. Requires rollback proof.",
     "Rollback proven from the P0 snapshot; manifest sign-off."),
    # ── LOOP-* gates — Rules → Lessons → Report loop, 2026-11-26_NQ only ──────
    # Added 2026-12-19. Each verifier is a reproducing command (run by supervisor).
    ("LOOP-P1", "LOOP", "loop-rules-lessons/PLAN.md",
     "facet_query — read-only facet query on perf.db (6 SOURCED facets).",
     'python "TradingTools v2/scripts/core/facet_query.py" --facet D.mae_mfe_ratio '
     "--session 2026-11-26 | wc -l -> 40; same | tail -1 -> sum(pnl)=3518.60; "
     "--list -> 6 facet names"),
    ("LOOP-P2", "LOOP", "loop-rules-lessons/PLAN.md",
     "measure_facets — clocked facets A1-A4 from bars_1min, 40 rows.",
     'python "TradingTools v2/scripts/core/measure_facets.py" --session 2026-11-26 '
     "| wc -l -> 40; pytest \"TradingTools v2/tests/test_measure_facets.py\" -q -> 6 passed; "
     "two runs --out tmp -> cmp identical"),
    ("LOOP-P3", "LOOP", "loop-rules-lessons/PLAN.md",
     "B1-B4 — facets from replaydata obv_mfi_1min / bars_1min.",
     'python "TradingTools v2/scripts/core/measure_facets.py" --session 2026-11-26 '
     "--out <tmp> -> header has trade_num...A1..A4,B1,B2,B3,B4 (40 rows); "
     'pytest "TradingTools v2/tests/test_measure_facets.py" -q -> 6 passed (5-bar fixture)'),
    ("LOOP-P4", "LOOP", "loop-rules-lessons/PLAN.md",
     "t4_write + commit_lessons — 57 rows x 34 cols instance table.",
     'python "TradingTools v2/scripts/core/t4_write.py" --session 2026-11-26 --out <tmp> '
     "-> rows=57 trades=40 blocks=17; cmp <tmp> "
     '"TradingTools v2/miniend/rules/INSTANCE-TABLE-v1.csv" -> identical; '
     'pytest "TradingTools v2/tests/test_t4_write.py" -q -> passed'),
    ("LOOP-P4-apply", "LOOP", "loop-rules-lessons/PLAN.md",
     "STAMP GATE: commit_lessons --apply -> perf.db.lessons.",
     'python "TradingTools v2/scripts/core/commit_lessons.py" --csv '
     '"TradingTools v2/miniend/rules/INSTANCE-TABLE-v1.csv" --apply --db '
     '"TradingTools v2/data/duckdb/perf.db" -> "refusing to write the live perf.db" exit 3; '
     "owner stamp pending"),
    ("LOOP-P4b", "LOOP", "loop-rules-lessons/PLAN.md",
     "lesson sheets v2 — 34-col rows rendered to lessons_sheets.md.",
     'python "TradingTools v2/scripts/core/lessons_sheets.py" --date 2026-11-26 --out <tmp> '
     '-> cmp <tmp> "TradingTools v2/miniend/trading_sessions/2026-11-26/lessons_sheets.md" '
     "-> identical; INSTANCE-TABLE-v1.csv = 57 rows x 34 cols"),
    ("LOOP-P4c", "LOOP", "loop-rules-lessons/PLAN.md",
     "EOD + upload pair — EOD csv/md, LESSON-EOD row, UPLOAD doc.",
     'python "TradingTools v2/scripts/core/eod_write.py" --session 2026-11-26 --out <tmp> '
     "--md <tmp> --lesson-out <tmp> -> day_net=3518.60 trades=40 blocks=17 "
     "verdicts=25/17/15 lessons=57; cmp with EOD-2026-11-26.csv, eod.md, "
     "LESSON-EOD-2026-11-26.csv -> identical; UPLOAD-2026-11-26.md lists sha256"),
    ("LOOP-P4c-live", "LOOP", "loop-rules-lessons/PLAN.md",
     "STAMP GATE: --target live --stamp upload of 11-26 session data.",
     "not run: --target live --stamp requires the owner stamp; live perf.db untouched "
     "(mtime 2026-12-12 02:00:08.694562700 +0000)"),
    ("LOOP-P5", "LOOP", "loop-rules-lessons/PLAN.md",
     "violation detector — read-only VIOLATIONS-2026-11-26.csv.",
     'python "TradingTools v2/scripts/core/violation_detector.py" -> 9 rows / 5 rule_ids, '
     "catalogue-only ids, trade_id in trades.id; re-run --out tmp -> cmp identical; "
     "live rule_violations 11-26 still 0"),
    ("LOOP-P6", "LOOP", "loop-rules-lessons/PLAN.md",
     "fact_store findings + LOOP-* gates on the board.",
     'python "TradingTools v2/_loop/loop_state.py" --list -> LOOP-P1..P6 DONE, '
     "LOOP-P4-apply/LOOP-P4c-live HOLD; "
     '"TradingTools v2/miniend/rules/LOOP-FINDINGS-2026-11-26.md" <=3 facts, '
     "each with a reproducing query"),
]

BRIEF = """\
# WORKER BRIEF — gate {gate} ({phase})

You are building ONE gate of the Trading PRODUCTION v2 rebuild.

## Read these first (context, in this order)
1. `{plans}/BUILD_STRATEGY.md` — the phase/gate model; find your gate in §3.
2. `{plans}/{report}` — the section plan that owns this gate.
3. `{v2}/OPEN_ISSUES.md` — known defects already found. Do not "fix" these; they are deferred to the owner.
4. `{v2}/_paths.py` — the ONLY file allowed to hold an absolute path.

## Your goal
{goal}

## Done means (verify this yourself before you report)
{verifier}

## The 9-step procedure you must follow
1. Read the plan sections named above. Do not invent scope beyond the gate.
2. Find every file this gate needs, in the OLD tree under `E:/1TradingApp/TradingTools/`.
3. COPY code with `cp -a`. COPY docs with `cp -a`. **Never `mv`. Never `rm`. Never delete.**
4. Rebuild/import the scripts according to the plan.
5. Calibrate them to the v2 architecture: absolute paths ONLY in `_paths.py`; everything else imports from it.
6. Connect the script to its folder / DB. The only valid DB root is `TradingTools v2/data/`.
7. Write the documentation: **what it does, how it does it, what you should know about it**.
   Put it at `{v2}/docs/{gate_slug}.md`. This is REQUIRED — a gate without its doc is not done.
8. Sort your own simple bugs. Do not stop to ask about them. Iterate until the verifier passes.
9. Report only when the verifier passes or you are genuinely blocked.

## Hard rules (violating these fails the gate)
- NEVER `mv`, `rm`, or delete anything. Copy only.
- NEVER run any `git` command (the repo has a pending 10k-line phantom deletion).
- Never write outside `E:/1TradingApp/TradingTools v2/`.
- Never open `E:/1TradingApp/data/` — that is a 12,288-byte FORBIDDEN decoy.
- Use `py`, NOT `python` (bare python has no duckdb; scripts silently degrade and still exit 0).
- Pass ABSOLUTE paths to scripts that take a CSV or an index target.

## Report format (keep under 30 lines)
GATE: {gate}
GOAL: <one line>
FILES COPIED: <n> source=<n> target=<n>
CHANGES: <file:line — what — why>
DOC WRITTEN: {v2}/docs/{gate_slug}.md  (<lines> lines)
VERIFIER RUN: <the exact command> -> <exact output>
STATUS: PASS | BLOCKED
BLOCKERS: <none | description>
"""


def load():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"done": {}, "current": None}


def save(s):
    STATE.write_text(json.dumps(s, indent=2), encoding="utf-8")


def main():
    args = sys.argv[1:]
    st = load()
    ids = [g[0] for g in GATES]

    if "--list" in args or not args:
        blocked = st.get("blocked", {})
        for gid, phase, report, goal, _ in GATES:
            if gid in st["done"]:
                mark = "DONE"
            elif gid in blocked:
                mark = "HOLD"
            else:
                mark = "    "
            print(f"{mark}  {gid:<6} {phase:<10} {report:<16} {goal[:70]}")
        done = len(st["done"])
        if blocked:
            print(f"\n{done}/{len(GATES)} gates done, {len(blocked)} on hold:")
            for gid, why in blocked.items():
                print(f"  HOLD {gid}: {why}")
        else:
            print(f"\n{done}/{len(GATES)} gates done")
        return

    if "--next" in args:
        blocked = st.get("blocked", {})
        for gid, *_ in GATES:
            if gid not in st["done"] and gid not in blocked:
                print(gid)
                return
        print("ALL-DONE-OR-BLOCKED")
        return

    if "--brief" in args:
        gid = args[args.index("--brief") + 1]
        for g, phase, report, goal, verifier in GATES:
            if g == gid:
                print(BRIEF.format(
                    gate=g, phase=phase, report=report, goal=goal, verifier=verifier,
                    plans=PLANS.as_posix(), v2=V2.as_posix(),
                    gate_slug=g.replace(".", "_").lower(),
                ))
                return
        print(f"unknown gate: {gid}", file=sys.stderr)
        sys.exit(1)

    if "--done" in args:
        gid = args[args.index("--done") + 1]
        i = args.index("--done")
        evidence = args[i + 2] if len(args) > i + 2 else ""
        if gid not in ids:
            print(f"unknown gate: {gid}", file=sys.stderr)
            sys.exit(1)
        st["done"][gid] = {"evidence": evidence}
        save(st)
        print(f"marked done: {gid}")
        return

    if "--status" in args:
        print(json.dumps(st, indent=2))
        return

    print(__doc__)


if __name__ == "__main__":
    main()
