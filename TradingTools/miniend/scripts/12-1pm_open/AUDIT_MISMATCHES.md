# AUDIT — documentation vs code, `12-1pm_open`

**Scope:** this section's own docs (`README.md`, `docs/SECTION_HANDOFF.md`,
`docs/EVENT_INVENTORY.md`, `docs/FEATURE_MATRIX.md`, `STATUS.md`,
`FUTURE_UPDATES.md`) against its own code (`run_section.py`,
`pipelines/*.py`, `renderers/*.py`, `tests/test_events.py`) and the
artifacts on disk.
**Mode:** report-only. Nothing was fixed. Verified 2026-11-12.

Evidence used: `wc -l`, `ls -R`, `pytest --collect-only`, and line-by-line
reads of every file named above. Line numbers are 1-based as `read_file`
reports them.

---

## MISMATCHES

Most serious first. Severity is about what breaks for a reader *now*,
not about how wrong the sentence is.

| # | Doc : line | Claim | Reality |
|---|---|---|---|
| 1 | `README.md:131` | `cd "$D/event_1200_major_moves" && "$V" run_major_moves.py` | No such directory. `ls -d event_1200*` → *No such file or directory*. The live code is `pipelines/run_major_moves.py`. The documented command fails. |
| 2 | `docs/EVENT_INVENTORY.md:159` | `cd "$D/event_1200_events" && "$V" run_events.py` | No such directory. Live code is `pipelines/run_events.py`. Documented command fails. |
| 3 | `docs/EVENT_INVENTORY.md:163` | `cd "$D/event_1200_major_moves" && "$V" run_major_moves.py` | Same dead path. (Third occurrence of the retired-folder pattern inside this doc.) |
| 4 | `README.md:31-34` | `orchestrator/run_reports.py --list` / `--section 12-1pm --section 12-1pm-moves` runs this section | `orchestrator/run_reports.py:75-76` registers `12-1pm_open/event_1200_events/run_events.py` and `12-1pm_open/event_1200_major_moves/run_major_moves.py`. Both paths no longer exist, so the documented orchestrated run cannot execute this section. |
| 5 | `README.md:164-167` | Layout lists `archive/.retired/run_events.py` and `archive/.retired/tests/test_events.py` (pre-split copies, "moved, not deleted") | `archive/` is **empty** — `ls -R archive` returns the directory and nothing else. No `.retired/`, no pre-split copies anywhere in the section. |
| 6 | `STATUS.md:19` | Step 5 DONE: "old folders at `archive/.retired/event_1200_events` and `archive/.retired/event_1200_major_moves`" | Neither exists. `archive/` is empty. The migration is recorded as complete against directories that are not there. |
| 7 | `STATUS.md:56-58` | Layout block lists `archive/.retired/event_1200_events/ (old folder; nested tests/ now empty)` and `…_major_moves/ (old folder)` | Same empty `archive/`. |
| 8 | `FUTURE_UPDATES.md:37` | Heading: ``### 2.1 `CLOSE_DELAY` answered 1/17`` | `CLOSE_DELAY` exists nowhere in the code. The field is `structural_break_delay_bars` (`pipelines/run_events.py:313`). This is the only surviving live `CLOSE_DELAY` citation in the section. |
| 9 | `docs/SECTION_HANDOFF.md:72` | "`README.md:189` and `docs/EVENT_INVENTORY.md:45,195` refer to an identifier **`CLOSE_DELAY`**" | False in all three places. `grep -rn CLOSE_DELAY` over the section finds only this handoff line and `FUTURE_UPDATES.md:37`. `EVENT_INVENTORY.md:45` already reads `structural_break_delay_bars`; `README.md:189` is the "What is NOT built yet" table. The handoff's own naming-defect section is misattributed and points at a defect that no longer exists there. |
| 10 | `STATUS.md:48` | `renderers/render_events.py` (430 lines) | `wc -l` → **448**. |
| 11 | `STATUS.md:49` | `renderers/render_major_moves.py` (294 lines) | `wc -l` → **322**. |
| 12 | `docs/EVENT_INVENTORY.md:155` | "tests — **104 passing** (93 shared + 11 section)" | `pytest shared/tests --collect-only -q` collects **120** shared tests (42+3+12+23+19+10+5+6), of which 2 fail; section is 11/11. Total is 131 collected / 129 passing, not 104. |
| 13 | `FUTURE_UPDATES.md:19` | "built, tested (**104 tests**)" | Same number, same wrong. |
| 14 | `docs/EVENT_INVENTORY.md:47` | `CONTAINMENT` calibration cell: "⚠️ **not yet day-relative**" | `renderers/render_events.py:424` computes a day-relative ladder (`frac * rng` → `containment(..., band_pts=...)`) and the generated report prints it (`12-1pm_events.md:347-358`, ±10/20/30% of own range). The doc's calibration cell is stale. |
| 15 | `docs/EVENT_INVENTORY.md:144` | §7 "Explicitly NOT tracked … **Day-relative containment** — §2 marks it ⚠️" | Same: the day-relative table is published. `README.md:199` and `FUTURE_UPDATES.md:52-55` both record it as built. The inventory contradicts both. |
| 16 | `12-1pm_events.md:374` (generated) / `renderers/render_events.py:446` | Known limits item 5: "**Containment is not yet day-relative.** Stated above, not hidden." | The same report's §6 (`:347-358`) is titled "Day-relative bands — the comparable ladder" and the renderer emits it at `:424`. The renderer contradicts itself inside one document; the stale line is hardcoded. |
| 17 | `docs/SECTION_HANDOFF.md:23` | "`run_section.py` is the only entrypoint (`run_section.py:160-166`)" | `main()` / `argparse` is at **279-310**; `:160-166` is inside `_has_measurement`. The reference lands on unrelated code. |
| 18 | `docs/SECTION_HANDOFF.md:24` | "it calls each stage's `main()` in process (`:76-106`)" | `run_stages()` is **91-125**. `:76-106` straddles a comment block and `find_output`. |
| 19 | `docs/SECTION_HANDOFF.md:24` | "then verifies evidence (`:109-156`)" | `check_consistency()` is **231-276**. `:109-156` is the `--date` forwarding block and `_status_token`. |
| 20 | `docs/SECTION_HANDOFF.md:39` | `run_events.py:62` = `710,790` | `:62` is `OUT = SECTION / "12-1pm_events.md"`. `SCAN_LO, SCAN_HI = 710, 790` is at **:64** (values correct, line wrong). |
| 21 | `docs/SECTION_HANDOFF.md:39` | `:64` `720,780` (section gate) | `:64` is the scan constants. `MID_LO, MID_HI = 720, 780` is at **:66**. |
| 22 | `docs/SECTION_HANDOFF.md:40` | `run_major_moves.py:59` = `700,780`, `:60` `720,780` | Both wrong. `:59` is a line of the `shared.smc_events` import; the windows live in the `WINDOW` dict at **:77-78** (`scan_lo: 700, scan_hi: 780` / `major_lo: 720, major_hi: 780`). The handoff's claim that "the constants are unrelated literals" is also no longer true — `run_major_moves.py` has both a `WINDOW` dict **and** an unused-looking `SCAN_LO/MAJOR_LO` pair at `:117-118`. |
| 23 | `docs/SECTION_HANDOFF.md:46` | "selects **5 columns, no volume** (`run_major_moves.py:93`)" | The 5-column fact is right (`SELECT bucket, open, high, low, close`, **:126**). `:93` is a comment line in the conclusion-rule block. |
| 24 | `docs/SECTION_HANDOFF.md:47` | says so "(`:472` \"Pure price geometry\")" | `run_major_moves.py` is **360 lines** — there is no `:472`. The sentence lives in `renderers/render_major_moves.py:312`. |
| 25 | `docs/SECTION_HANDOFF.md:66` | "`HOLD_MIN = 15` is a user decision (`run_events.py:75`)" | `HOLD_MIN = 15` is at **:77**. `:75` is a comment line. |
| 26 | `docs/SECTION_HANDOFF.md:73` | the field is `structural_break_delay_bars` "(`run_events.py:322`)" | Emitted at **:313**. `:322` is blank/near the driver header. |
| 27 | `docs/SECTION_HANDOFF.md:75` | "the only hit is the prose sentence at `run_major_moves.py:468`" | No line 468 in a 360-line file. The prose hit is `renderers/render_major_moves.py:312`. Wrong file *and* wrong line. |
| 28 | `docs/SECTION_HANDOFF.md:81` | "Volume is a displayed census column only (`run_events.py:97,624-640`)" | `run_events.py` is **423 lines**; `:624-640` cannot exist. Volume is read in the SELECT at **:88** and attached to the payload as the census at **:411** (`minute_census`). |
| 29 | `docs/SECTION_HANDOFF.md:87` | "the section's consumption equivalent is the local `_conclude` (`:104`)" | `_conclude` is at `pipelines/run_major_moves.py:137`. `:104` is inside the `CONSUMED_PCT` comment block. |
| 30 | `docs/EVENT_INVENTORY.md:179` | Threshold row: `ONE_BAR_SHARE` \| `run_events.py` \| 50% of window range | No `ONE_BAR_SHARE` identifier exists. The gate is an inline expression: `bool((sub[biggest][2]-sub[biggest][3]) >= 0.5 * rng)` at `run_events.py:141`. Same class of defect the handoff warns about (`CLARIFY`-name drift): a parameter table naming constants the code never defines. |
| 31 | `README.md:111` | "Direction splits **8 UP / 9 DOWN** by leg points" | The report's own direction column (`12-1pm_moves.md:63-80`) reads **10 UP / 7 DOWN**. |
| 32 | `README.md:112` | "`net over hour` reads positive on **11 of 17** sessions" | 10 of 17 (`net over hour` > 0 on 07-30, 08-04, 08-07, 08-12, 08-14, 08-18, 08-19, 08-21, 09-02, 09-15). The two worked examples quoted in the same sentence are correct. |
| 33 | `README.md:163` | Layout: `renderers/` contains `└── run_major_moves.py` | `renderers/` holds `render_events.py` **and** `render_major_moves.py`, and both are named `render_*.py` rather than `run_*.py`. The layout tree also omits `pipelines/` and `tests/` entirely — the two directories that contain every line of live code. |
| 34 | `README.md:170-172` | "Per-section convention … `event_<name>/` for code" | Zero `event_<name>/` directories remain; code is `pipelines/` + `renderers/` as the README's own tool table (`:20-21`) says. The stated convention describes the retired layout. |
| 35 | `docs/EVENT_INVENTORY.md:112` | Results table row "Sessions with a complete section — **17/20**" | Every other statement of this number (README `:92`, report `:8`, `:14`) is **17/17** of the usable population. 17/20 is the population rate, quoted in a table headed "n=17" where the denominator is the 17. |
| 36 | `run_section.py:281` | `--date` help: "single session, **passed to the events stage**" | The runner passes it to **both** stages (`:109-110`, `sys.argv.extend(["--date", session])`), and both pipelines define `--date` (`run_events.py:332`, `run_major_moves.py:282`). The help text contradicts the code it documents. Note: `SECTION_HANDOFF.md:51-52` gets this **right** ("both stages narrow together") — this is the one place the doc is correct and the code's own wording is not. |
| 37 | `STATUS.md:1` | Title: "`12-1pm_open` (**restructure in progress**)" | The same file's migration table (`:12-20`) marks steps 0-6 all ✅ DONE and `:145` says "All of steps 2 / 4 / 5 / 6 are **DONE**". |

### Verified as MATCH (no action)

Spot-list of the risky claims that came back clean, so the count below is
readable: `--date` is forwarded to **both** stages (`run_section.py:109-110`)
— the handoff no longer says one stage; both pipelines really do have
`argparse` (`run_events.py:328`, `run_major_moves.py:276`) and the old
`sys.argv` filter is gone; `run_section.py` 314 lines / `run_events.py` 423 /
`run_major_moves.py` 360 all match `wc -l`; 11 collected section tests, 11
passing; the moves-report numbers quoted in README (184, 56/184, 63/36/23
ladder rows) and the 40%/60% conclusion counts all match the report body and
`CONSUMED_PCT = 60.0` (`run_major_moves.py:111`); both AT A GLANCE blocks
agree with their report bodies on every figure they state; the five window
constants in `EVENT_INVENTORY.md:18-22` match `run_events.py:64-68`;
`shared/returns.py:187` is indeed the absolute-band comparison; and
`shared/smc_structure.py` is imported by no pipeline here.

---

checked 85 claims, 31 mismatches

**Uncertain:** `FUTURE_UPDATES.md:99` states `COUNTER_LEG_LADDER`
(0.40/0.50/0.60/0.75) lives in `shared/smc_events.py`; I did not open
`utils`/`smc_events.py` to confirm those four rungs, so it is neither
confirmed nor reported above. `FEATURE_MATRIX.md:26` labels session
population "❌ REMOVED" while `shared/population.py:39 usable_sessions()`
exists and is imported by both pipelines — probably meaning the hardcoded
date range was removed, but the status word reads as "the capability is
gone".
