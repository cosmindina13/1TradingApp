Task: Finish the remaining 12-1pm_open restructure steps (2, 4, 5, 6) per docs/PHASE1_TOOL_VERDICTS.md §6d ordered steps.

CONTEXT (already done): Step 0 baseline recorded (git HEAD e6d7eae; fp events.json 361cd8c6c45dbf1d; fp major_moves.json 1092d319ef37cc60; sha256 events.md 9eea3431…; sha256 moves.md 2a0a6f6e…; --check exit 0; pytest 10/10 pass). Steps 1 (--check real) and 3 (V2 ABSORB run_major_moves.py) are DONE. Remaining: Step 2 (CLI + date routing), Step 4 (V1 MODERNISE run_events.py, 724 lines, 11 ordered items), Step 5 (split renderers + move old folders), Step 6 (docs pass).

WORKING DIR: E:/1TradingApp/TradingTools/miniend/scripts/12-1pm_open
PYTHON: V="E:/1TradingApp/.venv/Scripts/python.exe"

STEP 2 — CLI + date routing (V1 item 1, V2 item 5, V3 item 2):
- Both stage tools (pipelines/run_events.py, pipelines/run_major_moves.py) need real argparse: --date at minimum; --window/--size-pct/--min-minutes optional but good.
- --date propagation must write to DATED output paths so a single-day run cannot overwrite the 17-session artifact. Today both stages write to fixed root/reports/ paths.
- Gate: fp of both JSONs and sha256 of both .md identical to step 0 on a full rebuild; --date 2026-08-18 writes only to the dated path and leaves section artifacts fp-identical.

STEP 4 — V1 MODERNISE pipelines/run_events.py (ordered items 1-11, from §4 V1 "To ship"):
1. :336-348 replace argv filter :337 (args = [a for a in sys.argv[1:] if not a.startswith("--")]) with argparse (--date, --window, --db, --out). Today --only events leaks token "events" into :337.
2. :62-66 + :93-100, :122, :171, :267-268 thread all clocks in as one Windows structure with today's values as defaults (SCAN_LO/HI 710/790, OPEN 720/750, MID 720/780, CLOSE 765/790, DIR 735/765). Do not change any value.
3. :345, :367, :681-685 keep the provenance dict instead of [0]; stamp with shared.population.stamp_population; print "17/20 (3 rollover days excluded)". The JSON has no "population" key today.
4. :348 unstated >=60 bar floor is a silent population cut: emit excluded dates with reason + PARTIAL status instead of dropping the row.
5. :658-659 + :367-370 n/a for empty median plus one aggregate INSUFFICIENT_DATA block when len(have)==0. docs/RESULT_CONTRACT.md:62-68 defines MISSING/PARTIAL.
6. :426-431, :564-566 guard statistics.median(bt) / max(sw) on empty lists → if bt: / if sw:.
7. :592-598 box axis inert: box_pct never passed into reversal(...) at :596 → sweep opening(box_pct=bp) or delete the axis.
8. :596, :612 reversal(...)["held"] raises KeyError on COVERAGE/NO_LEGS → use .get("held", False).
9. :84-85, :90, :332-333 delete dead code: TURN_REPORT_MIN/MAX, RESIST_LEAD are never read; _ladder() is never called.
10. :440-449 delete or regenerate the baked historical claims; fix :20 "section 4" → 3.
11. :134-149 vs :309-325 biggest-bar range/share computed twice under two names → one helper.
- Gate: all 17 event_1200_events.json records fp-identical apart from added keys (population, aggregate status) and n/a substitutions; --check exit 0. No published number may move.

STEP 5 — Split renderers + move old folders:
- git mv event_1200_events/ and event_1200_major_moves/ out of the way (archive per template; do not delete).
- Create renderers/render_events.py and renderers/render_major_moves.py — extract the Markdown halves from the two pipeline tools.
- Update run_section.py STAGES / REPORT_EVIDENCE / find_output if paths change.
- Gate: --check exit 0; --only events and --only moves each reproduce step-0 fp; split renderer writes byte-identical .md.

STEP 6 — Docs pass:
- Add README.md storage-contract sentence: "Normalized per-session JSON is the authority. Markdown is generated output and must never be hand-edited."
- git mv KNOWN_ISSUES.md docs/KNOWN_ISSUES.md + relink docs/FEATURE_MATRIX.md:131.
- Fix KNOWN_ISSUES.md:312 archive path to ../11-12am_open/reports/archive/… (add the missing ../11-12am_open/ prefix).
- Update FUTURE_UPDATES.md 4.2/4.3 (both stale).
- Gate: --check exit 0; every docs/*.md link in README/EVENT_INVENTORY/FEATURE_MATRIX resolves to an existing file; every moved .md still exists (nothing deleted).

SCOPE: may edit TradingTools/miniend/scripts/12-1pm_open/* — specifically pipelines/*.py, run_section.py, docs/*.md, README.md, KNOWN_ISSUES.md, FUTURE_UPDATES.md; may create renderers/*.py. Everything else off-limits.

FORBIDDEN:
- Do NOT touch shared/, opencode.json, opencode files/, .opencode/team/*.md, or any other section.
- Do NOT change any threshold, window, clock, HOLD_MIN=15, or published number.
- Do NOT act on stale docs: docs/PHASE0_LOCAL_TOOL_AUDIT.md was restored to HEAD this phase and must not be re-rewritten.

DESTRUCTIVE EDIT PROTOCOL: require a pre-overwrite copy (cp "$f" "$f.orig") for untracked targets before editing.

ACCEPTANCE (run these exact commands and quote results in VERIFIED):
V="E:/1TradingApp/.venv/Scripts/python.exe"
cd "E:/1TradingApp/TradingTools/miniend/scripts/12-1pm_open"
"$V" run_section.py --check      # exit 0 on clean tree
# then observe exit 2 for: (a) deleted JSON, (b) JSON cut to one date, (c) .md older than its JSON (restore from git after each)
"$V" run_section.py --date 2026-08-18   # writes only to dated path, section artifacts fp-identical
"$V" run_section.py                             # full rebuild, fp identical to step 0
pytest tests -q                                 # passes
git status --porcelain -- 'TradingTools/miniend/scripts/12-1pm_open/*.py'  # intended changes only

DELIVERABLES: edited pipelines/run_events.py (step 4), pipelines/run_major_moves.py (if step 2 touches it), run_section.py, new renderers/render_events.py + renderers/render_major_moves.py, old event_1200_events/ and event_1200_major_moves/ moved out, KNOWN_ISSUES.md → docs/, edited README/FEATURE_MATRIX/FUTURE_UPDATES docs. Report which steps completed (DONE / PARTIAL / BLOCKED), exact acceptance command results, and any BLOCKED item with the question.