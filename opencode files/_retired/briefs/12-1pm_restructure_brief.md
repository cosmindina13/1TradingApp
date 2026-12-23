> **RETIRED 2026-12-23** — moved into `_retired/briefs/` (superseded; references deleted `TradingTools/miniend` path; see TRIM_LOG-20261223.md).
Task: Continue restructuring the 12-1pm_open section per Phase 1 tool verdicts (§6d ordered migration steps 1–6). Make --check able to fail, modernize both stage tools (V1 MODERNISE + V2 ABSORB), split renderers, complete the docs pass. Do NOT change any threshold, window, clock, or published number.

Read first (in this order):
1. architecture/ARCHITECTURE.md — section contract convention, SECTION_ORG_ASSESSMENT.md reference
2. TradingTools/miniend/scripts/12-1pm_open/docs/SECTION_HANDOFF.md — current state, storage contract (JSON authority, Markdown generated), --help trap, --date reaches only events stage
3. TradingTools/miniend/scripts/12-1pm_open/docs/PHASE1_TOOL_VERDICTS.md — 9-criterion scorecard, verdicts V1/V2/V3, ordered steps §6d (steps 1–6), parity fingerprint method
4. TradingTools/miniend/scripts/12-1pm_open/run_section.py — current entrypoint (already has argparse, REPORT_EVIDENCE, check_consistency)
5. TradingTools/miniend/scripts/12-1pm_open/pipelines/run_events.py — V1 MODERNISE target (724 lines)
6. TradingTools/miniend/scripts/12-1pm_open/pipelines/run_major_moves.py — V2 ABSORB target (514 lines)

Do (in order, each with its parity gate):

STEP 0 — Baseline. Record: git rev-parse HEAD; fp() of both JSONs; sha256 of both .md; run_section.py --check exit; pytest summary. Write these down. No edits.

STEP 1 — Make --check real (V3 items 1+3). Must land first (§5.3).
- Confirm explicit report→evidence pairs exist in STAGES/REPORT_EVIDENCE (they do in current run_section.py).
- Strengthen check_consistency: require a population/session-count field (or len(payload)==17), require each date value to be a non-empty object, fail on COVERAGE-only payloads.
- Gate: exit 0 on clean tree AND observed exit 2 for (a) deleted JSON (restore from git), (b) JSON cut to one date, (c) .md mtime older than its JSON. Template §5.6 requires the failure to have been seen. Restore from git after each observation.

STEP 2 — CLI + date routing (V1 item 1, V2 item 5, V3 item 2).
- Both stage tools need real argparse (--date at minimum; --window/--size-pct/--min-minutes optional but good).
- --date propagation must write to DATED output paths so a single-day run cannot overwrite the 17-session artifact. Single-day overwrite hazard: both stages currently write to fixed root/reports/ paths.
- Gate: fp of both JSONs and sha256 of both .md identical to step 0 on full rebuild; --date 2026-08-18 writes only to the dated path and leaves section artifacts fp-identical.

STEP 3 — V2 ABSORB (run_major_moves.py). Ordered:
1. :430-439 guard empty population → emit header + COVERAGE + return 1 before median/min crash.
2. :171-177, :204 minimum section-bars gate → status="COVERAGE" below threshold; section_bars already measured.
3. :126-151 delete local adverse loop; call shared/smc_events.retrace(sub, lg, len(sub)-1). Keep :136-146 strict anchor local.
4. :179-182 decide one denominator: adopt lg["pct_of_window_range"] or keep all-bar span + document. Parity gate required.
5. :223 argparse (--dates, --window, --size-pct, --min-minutes).
6. :59-60 hoist clock constants into WINDOW mapping passed through main→fetch/in_major.
7. :177 replace `or 1.0` with explicit FLAT_SECTION coverage return.
8. :346, :375 renumber duplicate ## 6. headings to 6/7.
9. :282, :406 interpolate MIN_MINUTES into "≥5 min" headings; same for res[d]["2"] / w=2.
10. :231 pass _pop_prov into JSON; state 17/20 + 3 excluded rollover days in header + docstring.
11. :470-471 retract "shared/consumption.py already answers it" claim.
- Gate: fp identical for items 1/3/5–11. Items 2 and 4 may move per-session major counts — list every shifted count in commit message. --check exit 0.

STEP 4 — V1 MODERNISE (run_events.py). Ordered:
1. :336-348 replace argv filter :337 with argparse (--date, --window, --db, --out). Today --only events leaks token "events" into :337.
2. :62-66 + :93-100, :122, :171, :267-268 thread all clocks in as one Windows structure with today's values as defaults.
3. :345, :367, :681-685 keep provenance dict instead of [0]; stamp with shared.population.stamp_population; print "17/20 (3 rollover days excluded)". JSON has no "population" key today.
4. :348 unstated >=60 bar floor is a silent population cut: emit excluded dates with reason + PARTIAL status.
5. :658-659 + :367-370 n/a for empty median + one aggregate INSUFFICIENT_DATA block when len(have)==0. docs/RESULT_CONTRACT.md:62-68 defines MISSING/PARTIAL.
6. :426-431, :564-566 guard statistics.median(bt) / max(sw) on empty lists → if bt: / if sw:.
7. :592-598 box axis inert: box_pct never passed into reversal(...) at :596 → sweep opening(box_pct=bp) or delete axis.
8. :596, :612 reversal(...)["held"] raises KeyError on COVERAGE/NO_LEGS → use .get("held", False).
9. :84-85, :90, :332-333 delete dead code: TURN_REPORT_MIN/MAX, RESIST_LEAD, _ladder().
10. :440-449 delete/regenerate baked historical claims; fix :20 "section 4" → 3.
11. :134-149 vs :309-325 biggest-bar range/share computed twice under two names → one helper.
- Gate: all 17 event_1200_events.json records fp-identical apart from added keys (population, aggregate status) and n/a substitutions. --check exit 0. No published number may move.

STEP 5 — Move into pipelines/ + tests/, split renderers.
- git mv old event_1200_events/ and event_1200_major_moves/ out of the way (do not delete — archive per template).
- Create renderers/render_events.py and renderers/render_major_moves.py — extract Markdown halves from pipelines.
- Update run_section.py STAGES/REPORT_EVIDENCE/find_output if paths change.
- Gate: --check exit 0; --only events and --only moves each reproduce step-0 fp; split renderer writes byte-identical .md.

STEP 6 — Docs pass.
- Add README.md storage-contract sentence ("Normalized per-session JSON is the authority. Markdown is generated output and must never be hand-edited.").
- git mv KNOWN_ISSUES.md docs/KNOWN_ISSUES.md + relink docs/FEATURE_MATRIX.md:131.
- Fix KNOWN_ISSUES.md:312 archive path to ../11-12am_open/reports/archive/…
- Update FUTURE_UPDATES.md 4.2/4.3 (both stale).
- Gate: --check exit 0; every docs/*.md link in README/EVENT_INVENTORY/FEATURE_MATRIX resolves to existing file; every moved .md still exists (nothing deleted).

STEP 7 — Spike report (D1). NOT approved. Do not create pipelines/, renderers/, tests/, findings/ for spikes. Add KI-7 to KNOWN_ISSUES only if step 6 is done and time permits.

Forbidden:
- Do NOT touch shared/, opencode.json, opencode files/, .opencode/team/*.md, or any other section.
- Do NOT change any threshold, window, clock, HOLD_MIN=15, or published number.
- Do NOT act on stale docs: PHASE0_LOCAL_TOOL_AUDIT.md was restored to HEAD this phase and must not be re-rewritten.
- Known-stale: SECTION_TEMPLATE.md §5.6 freshness requirement — the check must be able to fail; do not treat exit 0 as sufficient.

Acceptance (exact commands the worker must run and quote in VERIFIED):
```
V="E:/1TradingApp/.venv/Scripts/python.exe"
cd "E:/1TradingApp/TradingTools/miniend/scripts/12-1pm_open"
"$V" run_section.py --check                              # exit 0 on clean tree
# then observe exit 2 for: deleted JSON, cut-to-one-date JSON, stale .md (restore from git after each)
"$V" run_section.py --date 2026-08-18                    # writes only to dated path, section artifacts fp-identical
"$V" run_section.py                                      # full rebuild, fp identical to step 0
pytest tests -q                                          # passes
git status --porcelain -- 'TradingTools/miniend/scripts/12-1pm_open/*.py'  # intended changes only
```

Scope: may edit TradingTools/miniend/scripts/12-1pm_open/* — specifically pipelines/*.py, run_section.py, docs/*.md, README.md, KNOWN_ISSUES.md, FUTURE_UPDATES.md; may create renderers/*.py. Everything else off-limits.