# hy4 S6 Proposal — SKILLS v2

> Author: hy4-flash (opencode worker) · Date: 2026-12-07 · Section: S6 SKILLS
> Basis: P2_S6_FINAL.md, P3_S6_DATA.md, PROPOSAL_FORMAT.md, the three S6 proposals (ban lists A/B/C), `.hermes/skills/daily-events/SKILL.md` read in full, plus greps/executions against the live pipelines, the rulebook and the canonical DuckDB.
> Rule: **plans only** — no file moved, no skill edited. (One query example wrote its own tool cache; see §8 R5.)

---

## 0. One-line finding (Y1 priority)

**The skill's algorithm is not dead — it is alive, byte-for-byte in its thresholds, under a filename no proposal names.** Tinsel proved the four *script names* in `daily-events` are missing (ban B.3). The hypothesis left open by Y1 was the opposite: that the *algorithm* described a dead v4 while `pipelines/` runs a v5. I checked the computation. `TradingTools/miniend/scripts/07-09am_open/tools/event_french_market_v4.py` implements the skill's two-pass resistance detection, buildup and sell-off with the exact same constants (0.40 / 1.3 / 4t / 1.3 / 20t) and the exact price-unit percentage fix the skill teaches — and its own docstring still calls itself `pre_london_scanner_v4.py`, the dead name. **The name died; the algorithm did not.** What *has* drifted is the publication contract and the under-specified gates (§2 D1-D4), plus the window authority (Y2).

---

## 1. The skill census (measured; procedure vs preamble)

The line/preamble/procedure census is **ban A.1–A.4, A.7, A.8** and the broken-pointer census is **ban B.1, B.4, B.5** and **ban C.1–C.6**. I accept all of it as baseline and **do not re-propose a single number from it**. My contribution is a new census axis: *is the described procedure true and executable now?*

| Skill | Algorithm status (Y1) | Query-example status (Y6) | Window authority (Y2) | Frontmatter (Y3/Y5) |
|---|---|---|---|---|
| `daily-events` (235 SKILL / 477 dir) | **LIVE_MATCH on all 3 steps** — different file, same constants | n/a (no query examples) | **SPLIT_UNLABELLED** — skill vs `Daily_Events_UTC.md` | 225 chars; 0 provenance fields |
| `miniend` (244 SKILL) | n/a (query runner, not event algorithm) | **1 of 2 tested fails** (`time_region` exit 1; `spike` 62 rows) | n/a | 140 chars; 0 provenance fields |
| `raccoon-coach` (372 SKILL) | n/a (coaching protocol) | `--help` runs (tinsel B.6) | n/a | 219 chars; 0 provenance fields |

Preamble/procedure totals quoted in parentheses are raccoon's (ban A) and seaglass's (ban C) measurements, cited only as baseline.

---

## 2. What dies / merges / moves (deltas only — all plans, no writes)

| # | Item | Disposition | Evidence |
|---|---|---|---|
| **D1** | `daily-events` Usage/entry-point name `scripts/pre_london_scanner_v4.py` | **REPOINT** to `TradingTools/miniend/scripts/07-09am_open/tools/event_french_market_v4.py` — and fix that file's own stale docstring title | Y1: live file exists under new name; docstring line 1 still says `pre_london_scanner_v4.py`. **Different from ban B.3**, which names four *other* missing scripts. |
| **D2** | Skill's `Output Structure` publishes `resistance_07_17_18.zone.detected` | **ADD a publication-contract note: do NOT publish `resistance_zone_detected`** (pipeline decided 2026-10-02); use `resistance_detected` / `len(hits)` for cross-day tables | Y1: `reference.py:169-175` — "deliberately NOT published … counts momentum bars as well as rejections … no cross-day denominator". |
| **D3** | `best_ts` / `best_vol_ratio` (skill: `best_vol_ratio`, `best_body_pct`) | **ADD a one-line caveat**: `loudest_bar_*` is the volume argmax only, **NOT** a resistance candidate — it ignores body and wick | Y1: `study_tools.py:145` comment. Skill currently gives no warning. |
| **D4** | Three Components table (skill L147-149) — names only resistance thresholds | **MOVE gates to a compact reference pointer**, not inline bloat: `BUILDUP_MIN_TICKS=40`, `SELL_BAR_RANGE_RATIO_MIN=1.5`, `SELL_BAR_VOL_RATIO_MIN=1.5`, `MIN_DROP_TICKS=10`, `WINDOW_MIN=6` | Y1: live constants. Skill's sell row has no gate at all, so an agent cannot reproduce the sell detector from the skill. |
| **D5** | Skill event windows vs `Daily_Events_UTC.md` | **DECLARE the rulebook authoritative (P2 §2)**; keep minute-level windows in the skill labelled *measurement window, not rule window* | Y2: rulebook Pre-London 07:00–08:00 / London Open 08:00 vs skill 06:45–07:50 / 09:00. |
| **D6** | All 3 frontmatter `description:` lines | **TRIM to ≤60 chars** (keep the trigger verb) | Y3: 219 / 140 / 225 chars measured. |
| **D7** | All 3 frontmatters | **ADD a 3-line provenance block** (owner / last-verified UTC / verify command) | Y5: `grep` for owner/author/last_verified/verify_command/version returned exit 1 (zero matches). |
| **D8** | `miniend` Query Example 3 `time_region` | **MARK BROKEN / block with G0f** until `src/time_region_analysis.py:241` is fixed | Y6: exit 1, `KeyError: 'win_rate'`, zero rows. |

Nothing is deleted; no file moves or edits are performed by this proposal.

---

## 3. The label vocabulary (PROCESS / REFERENCE / CONTENT / POINTER / RESOLVES-BROKEN)

I cite the locked four labels (PROCESS / REFERENCE / CONTENT / POINTER) and tinsel's `RESOLVES/BROKEN/WRONG_PATH/ORPHAN` status axis as baselines (ban A.3/A.6 context, ban B.1/B.7). **I add no new vocabulary label and do not invent `CONTENT.LIBRARY` (ban A.6) or `dir_total_lines` (ban A.7).**

I add two **measurement axes**, not labels:

- `algorithm_status`: `LIVE_MATCH` | `LIVE_DRIFT` | `DEAD` | `UNVERIFIED` — for each procedure step, does the live code compute what the skill says?
- `example_status`: `RETURNS_ROWS` | `CRASHES` | `EMPTY` | `UNVERIFIED` — did following the documented example produce data?

These are S6 audit columns; they replace no existing label and change no field downstream.

---

## 4. Migration order with gates

All existing gates are inherited and unmodified: raccoon S6-G0..G5 (ban A), tinsel S6-G0a/G0b (ban B.7), seaglass S6-G0c/G0d (ban C). **My four new gates are all pre-move**, consistent with "measure before you delete":

| Gate | Step (NEW) | Pass condition | Current state |
|---|---|---|---|
| **S6-G0e (Y1)** | Algorithm-equivalence check: for each of the 3 `daily-events` steps, compare skill-stated thresholds/semantics to the live script's constants and comments | 0 mismatches, or every mismatch recorded as intentional drift with a date | **FAILS**: zone-detected publication and loudest-bar semantics drift (D2/D3); sell gates absent from skill (D4) |
| **S6-G0f (Y6)** | Execute 2 documented `miniend` query examples against `TradingTools/data/replaydata.duckdb` | Both exit 0 **and** return ≥1 row | **FAILS**: 1 pass / 1 crash |
| **S6-G0g (Y2)** | Diff skill event windows against `Daily_Events_UTC.md` | Zero unlabelled disagreements | **FAILS**: Pre-London and London Open disagree |
| **S6-G0h (Y3/Y5)** | Frontmatter gate: description ≤60 chars, trigger named, provenance block present | 3/3 pass | **FAILS**: 0/3 on length, 0/3 on provenance |

Hard rule: no rewrite of `daily-events` procedure until G0e passes — a "script names are dead" finding (ban B.3) is **not** sufficient grounds to delete an algorithm that is still running.

---

## 5. Field dictionary — YOUR DELTAS ONLY

**No field changes to the deliverable** (no schema, DB or report field is added or renamed). S6 audit columns only:

1. `algorithm_status` — `LIVE_MATCH` | `LIVE_DRIFT` | `DEAD` | `UNVERIFIED`, per procedure step (§3).
2. `example_status` + `example_rows` — execution outcome and row count per documented query example.
3. `window_authority` — `RULEBOOK` | `SKILL` | `SPLIT_UNLABELLED`, per event window.
4. `frontmatter.description_chars` (int) and `provenance_present` (bool).

---

## 6. Measurements — each with the exact command

All commands run from `E:/1TradingApp` unless a `cd` is shown.

### Y1 — does the skill's algorithm match the live pipeline? (PRIORITY)

| Claim | Command | Result |
|---|---|---|
| The live detector exists under a new name and still carries the dead name in its docstring | `ls -la "TradingTools/miniend/scripts/07-09am_open/pipelines/" "TradingTools/miniend/scripts/09-10am_open/tools/" "TradingTools/miniend/scripts/10-11am_open/tools/"` + `find TradingTools/miniend/scripts -type f -name '*.py' \| grep -iE 'event\|scanner\|london\|pre\|resist\|buildup\|sell'` | `pipelines/`: `scan_07_09am.py`, `study_tools.py`, `scan_start_of_hour.py`, … ; `09-10am_open/tools/`: `event_london_opening.py`, `event_0919_drop_scanner.py`, … ; `10-11am_open/tools/`: `event_length_measurer.py`; plus `07-09am_open/tools/event_french_market_v4.py`. Its docstring line 1: `pre_london_scanner_v4.py — HYBRID: 1-min trend + 15-sec resistance tag.` |
| Two-pass resistance constants match the skill exactly | `sed -n '1,90p' ".../event_french_market_v4.py"; sed -n '160,360p' ".../event_french_market_v4.py"` | `RESISTANCE_BODY_PCT_MAX = 0.40`, `RESISTANCE_VOL_RATIO_MIN = 1.3`, `RESISTANCE_WICK_MIN_TICKS = 4`, `MOMENTUM_VOL_RATIO_MIN = 1.3`, `MOMENTUM_RANGE_MIN_TICKS = 20`; comment `# === MOMENTUM BAR DETECTION (second pass) ===`; `zone_detected = len(all_significant) > 0`. Skill L147/L155-158 states 0.40 / 1.3 / 4t / 1.3 / 20t and "EITHER layer fires". **LIVE_MATCH.** |
| Buildup and sell-off match, including the unit-conversion pitfall | same `sed -n '160,360p'` + `grep -nE 'Two-Pass\|resistance\|buildup\|sell-off\|07:1[6-9]\|body\|wick\|momentum' ".hermes/skills/daily-events/SKILL.md"` | `find_peak_and_sell()` computes `buildup_avgvol`, `buildup_avgrange`, `sell_pct_of_buildup = (peak_high - sell_low) / max(peak_high - bars_1m[0][1], 0.25) * 100` — skill L193-213 says never divide price by ticks and use `max(..., 0.25)`. **LIVE_MATCH.** |
| `resistance_zone_detected` is deliberately suppressed by the pipeline but published by the skill | `grep -rniE 'resistance_zone_detected\|NOT published\|momentum bars' "TradingTools/miniend/scripts/07-09am_open/render_parts/report_parts/reference.py"` | lines 169-175: "**`resistance_zone_detected` is deliberately NOT published** (decided 2026-10-02) … counts momentum bars as well as rejections … no cross-day denominator". Skill L182-188 lists `zone.detected` as output. **LIVE_DRIFT.** |
| `loudest_bar_*` is not a resistance signal | `grep -rniE 'ignores body_pct\|loudest_bar\|resistance_base_vol' "TradingTools/miniend/scripts/07-09am_open/pipelines/study_tools.py"` | line 145: "`loudest_bar_*` is max(vol_ratio) — the volume argmax only, **NOT a resistance candidate: it ignores body_pct and wick entirely**". Skill has no such caveat. **LIVE_DRIFT.** |
| Sell/buildup gates are live but absent from the skill | `grep -rniE 'BUILDUP_MIN_TICKS\|SELL_BAR_RANGE_RATIO_MIN\|SELL_BAR_VOL_RATIO_MIN\|MIN_DROP_TICKS\|WINDOW_MIN\|THRESHOLDS' ".../event_french_market_v4.py"` | `BUILDUP_MIN_TICKS=40`, `SELL_BAR_RANGE_RATIO_MIN=1.5`, `SELL_BAR_VOL_RATIO_MIN=1.5`, `MIN_DROP_TICKS=10`, `WINDOW_MIN=6`; header comment: "SEVEN of them were never read … `SELL_BAR_VOL_RATIO_MIN: 2.0` reads like the sell gate, but the sell bar was gated by a bare `1.5`". Skill L147-149 gives no sell gate. **UNDER-SPECIFIED.** |

### Y2 — do skill windows and the rulebook agree?

| Claim | Command | Result |
|---|---|---|
| Skill minute windows | `grep -oE '[0-9]{2}:[0-9]{2}[– -][0-9]{2}:[0-9]{2}' ".hermes/skills/daily-events/SKILL.md" \| sort -u` | `06:00–06:45`, `06:00–07:30`, `06:45–07:17`, `06:45-07:50`, `06:45–07:50`, `07:16–07:19`, `07:17–07:19`, `07:19–07:30` |
| Rulebook minute windows | `grep -oE '[0-9]{2}:[0-9]{2}[– -][0-9]{2}:[0-9]{2}' "TradingTools/miniend/TradingWorkflow/Daily_Events_UTC.md" \| sort -u \| head -40` | 21 windows, all hourly/quarter-hourly (`06:00-07:00`, `07:00-08:00`, `08:00-08:15`, …). **None** of `06:45`, `07:16`, `07:17`, `07:19`, `07:50`. |
| Direct rulebook text | `grep -niE 'pre.london\|06:45\|07:17\|07:19\|07:50\|resistance\|buildup\|liquidity.trap' ".../Daily_Events_UTC.md" \| head -40` | line 13: `07:00-08:00` = "France/Euro Cash Open — Pre-London"; line 14: `LONDON OPEN` at `08:00-08:15`; line 161: "London Open (08:00)". Skill L124/L130: Pre-London `06:45–07:50 UTC`, London Open `09:00 UTC`. **They do not agree** (15 min start / 10 min end / 60 min London Open offsets). |

### Y3 / Y5 — frontmatter

| Claim | Command | Result |
|---|---|---|
| All 3 trading-skill descriptions breach the 60-char cap (dispatch §4 Y3) | `for f in raccoon-coach miniend daily-events; do d=$(grep -m1 '^description:' ".hermes/skills/$f/SKILL.md" \| sed 's/^description: //; s/^"//; s/"$//'); printf '%-16s %3d chars \| %s\n' "$f" "${#d}" "$d"; done` | `raccoon-coach 219`, `miniend 140`, `daily-events 225` — all >60. |
| `daily-events` description window disagrees with its own body | read skill L3 vs L110 (the 7 permitted files) | frontmatter says `06:45-07:50 UTC`; body says "auto-activates … between 06:00 and 07:30". Load-time text ≠ activation text. |
| No provenance fields | `grep -niE '^(owner\|author\|last_verified\|verified_at\|verify_command\|version)[[:space:]]*:' ".hermes/skills/raccoon-coach/SKILL.md" ".hermes/skills/miniend/SKILL.md" ".hermes/skills/daily-events/SKILL.md"; echo GREP_EXIT=$?` | no output; `GREP_EXIT=1` → 0 matches in all 3. |

### Y6 — do the documented query examples actually return rows?

| Claim | Command | Result |
|---|---|---|
| Example 3 `time_region` **crashes** | `cd "E:/1TradingApp/TradingTools" && "E:/1TradingApp/.venv/Scripts/python.exe" miniend/_run_query.py time_region --instrument CL --timeframe 1min --regions "07:00-08:00:Morning,12:00-13:00:Lunch" > "C:/Users/cosmin/AppData/Local/Temp/hy4_tr.out" 2>&1; echo "TIME_REGION_EXIT=$?"; cat ".../hy4_tr.out"` | `TIME_REGION_EXIT=1`; prints `Analyzing region: 07:00-08:00 (Morning)` then `KeyError: 'win_rate'` at `src/time_region_analysis.py:241`. **Zero rows.** |
| Example 5 `spike` **returns rows** on canonical DB | `cd "E:/1TradingApp/TradingTools" && "...python.exe" miniend/_run_query.py spike --db "E:/1TradingApp/TradingTools/data/replaydata.duckdb" --instrument NQ > ".../hy4_spike.json" 2>&1; echo "SPIKE_EXIT=$?"` then parse with `json.loads(s.split('[OK]')[0])` | `SPIKE_EXIT=0`; `data_rows=62`, first `2026-07-30 08:00:15`, last `2026-07-30 11:50:15`; runner logs `[OK] Cached to: ...miniend/spike/replaydata.json`. **1 pass / 1 fail.** |

---

## 7. Open decisions + recommendation (+ rejected alternative)

- **D1 — Y1 algorithm drift.** **Recommend:** keep the `daily-events` procedure and add a short "live implementation" section pinning it to `07-09am_open/tools/event_french_market_v4.py`, with G0e as the recurring equivalence check. **Rejected:** delete/replace the algorithm on the strength of ban B.3's dead script names — that would remove the only accurate description of a detector that is still running.
- **D2 — zone publication.** **Recommend:** skill must say "do not publish `resistance_zone_detected`; use `resistance_detected` / hit count" and carry the 2026-10-02 decision date. **Rejected:** add `zone.detected` to cross-day tables — that puts two tag definitions in one table, the exact failure `reference.py` warns about.
- **D3 — authority (Y2).** **Recommend:** rulebook wins (P2 §2); the skill keeps minute windows only as explicitly labelled *measurement windows*. **Rejected:** copy the skill's 06:45–07:50 / 09:00 into `Daily_Events_UTC.md` — that overwrites a different event taxonomy and creates a second authority instead of resolving the conflict.
- **D4 — frontmatter (Y3/Y5).** **Recommend:** ≤60-char description retaining the trigger verb, plus owner/last-verified/verify-command. **Rejected:** leave the long descriptions — a skill whose description does not match is silently never loaded, which produces no error to debug.
- **D5 — example health (Y6).** **Recommend:** G0f fails until example 3 is fixed; mark it BROKEN in the skill's troubleshooting table now. **Rejected:** treat "core commands run" (ban B.6, `--help` exit 0) as proof the examples work — entry-point liveness is not example execution.

---

## 8. Risks

- **R1 (load-bearing):** the ban-B.3 narrative ("v4 scripts don't exist") can be over-read as "v4 algorithm is gone." Y1 shows the algorithm is live under `event_french_market_v4.py` with the skill's exact constants. Deleting the procedure on that narrative destroys the only correct spec of a running detector.
- **R2 (load-bearing):** two authorities for the same named events (rulebook 07:00–08:00 / 08:00 vs skill 06:45–07:50 / 09:00). The agent follows whichever it loaded last; neither section states precedence.
- **R3:** frontmatter over-cap is a *silent* failure (skill never selected). All three trading skills breach it; no error is emitted.
- **R4:** the `time_region` crash is a Python traceback, not a missing-file error — the skill's Troubleshooting section gives no entry for it, so an agent may conclude the data is empty rather than the code is broken.
- **R5 (disclosure):** executing Y6 example 5 caused the runner to write its normal cache `TradingTools/miniend/spike/replaydata.json`. This is a tool cache, **not** a skill edit or a file move; no skill or rule file was changed by this run.
- **R6:** threshold values quoted from live code are current as of 2026-12-07; a future retune without G0e would silently invalidate the skill again.

---

## 9. What this version does differently vs P2_S6_FINAL, P3_S6_DATA, raccoon, tinsel AND seaglass — numbered, naming the ban item each is NOT

I re-propose **none** of A.1–A.8, B.1–B.8 or C.1–C.6. Each is accepted as baseline; the 8 items below are new and each names the ban item it is **not**:

1. **Y1-A — the algorithm is LIVE_MATCH, not dead.** Same three steps, same constants (0.40 / 1.3 / 4t / 1.3 / 20t), same price-unit percentage fix, in `07-09am_open/tools/event_french_market_v4.py` — a path no proposal names; its docstring still says `pre_london_scanner_v4.py`. **Not B.3** (B.3 proves the four *named scripts* missing; this proves the *algorithm* survives under a fifth path). **Not B.6** (that is `--help` liveness; this is computation equivalence).
2. **Y1-B — publication-contract drift.** Pipeline deliberately suppresses `resistance_zone_detected` (2026-10-02) because the zone counts momentum bars; skill publishes `zone.detected` as a first-class output. **Not A.1–A.8, not B.1–B.8, not C.1–C.6** (no prior proposal compares skill output fields to renderer policy).
3. **Y1-C — loudest-bar semantics.** `study_tools.py:145`: `loudest_bar_*` = volume argmax, ignores body/wick; skill defines resistance by body+wick+vol with no caveat. **Not B.1** (that counts broken paths; this is a live-field semantic mismatch).
4. **Y1-D — under-specified live gates.** `BUILDUP_MIN_TICKS=40`, sell gate 1.5× range AND 1.5× vol, `MIN_DROP_TICKS=10`, `WINDOW_MIN=6` are live; skill's Three Components table names only resistance thresholds, and the old 8-key THRESHOLDS dict had 7 unread keys (`2.0` looked like the sell gate but was dead). **Not A.3** (that identifies raccoon-coach's 4 non-procedure blocks; this is daily-events' missing algorithm parameters).
5. **Y2 — skill vs rulebook event windows disagree.** Measured against `Daily_Events_UTC.md`: Pre-London 07:00–08:00 vs 06:45–07:50; London Open 08:00 vs 09:00 UTC. P2 §7 asked for this overlap; nobody measured it. **Not A.4** (that is directory line count), **not P3 §5** (that is an *internal* skill inconsistency 06:00–07:30 vs 06:45–07:50).
6. **Y3 — frontmatter description cap and trigger.** 219 / 140 / 225 chars vs the 60-char cap; `daily-events`' description window (06:45–07:50) conflicts with its activation text (06:00–07:30). **Not A.5** (the 5-turn target), **not B.8** (path resolution) — this gates whether the skill is loaded at all.
7. **Y5 — zero provenance fields.** `owner`/`last_verified`/`verify_command`/`version` absent from all three frontmatters (grep exit 1); a 3-line provenance block is proposed. **Not B.7** (G0a pointer audit) — provenance records *when a step was last proven*, not whether a path resolves today.
8. **Y6 — one documented query example crashes.** `time_region` exits 1 with `KeyError: 'win_rate'` and zero rows; `spike` on canonical replaydata returns 62 rows. **Not B.6** (two scripts' `--help` exit 0), **not C.2** (that is a DB-path claim; this executes the examples and measures rows).

---

## REVIEW

```
DONE: All 5 hunted questions (Y1 priority, Y6, Y2, Y3, Y5) verified with commands; 8 novel items.
WORK:
- Read the 7 permitted files only; daily-events/SKILL.md read in full.
- Y1: proved the skill's 3-step algorithm is LIVE_MATCH in event_french_market_v4.py
  and found 3 live drifts (zone publication, loudest-bar semantics, missing sell gates).
- Y6: executed 2 query examples — time_region CRASHES (exit 1), spike returns 62 rows.
- Y2: measured skill windows vs Daily_Events_UTC.md — they disagree.
- Y3/Y5: measured 219/140/225-char descriptions; 0 provenance fields.
- Wrote 9-section plan + REVIEW; no skill/rule file edited or moved.
DEFERRED:
- Did not run all 6 miniend examples (only 2, per brief); examples 1/2/4 use perf.db,
  outside the replaydata.duckdb scope named in the brief.
- Did not recompute the London Open 6.2x / 64% figures from data — they are runtime
  aggregates and cannot be confirmed by static grep.
- Did not produce the corrected skill text or the G0e-G0h gate scripts (plans only).
FILES:
- TradingTools v2/pre_approved_plans/model_proposals/Proposals_S6/hy4/S6_SKILLS_v2.md
VERIFIED:
- Y1 algorithm: sed -n '1,90p' and '160,360p' on 07-09am_open/tools/event_french_market_v4.py
  => 0.40/1.3/4t/1.3/20t, second-pass momentum, price-unit pct; skill L147/L155-158/L193-213 agree.
- Y1 drift: grep on reference.py => "resistance_zone_detected is deliberately NOT published
  (decided 2026-10-02)"; grep on study_tools.py:145 => "ignores body_pct and wick entirely".
- Y2: grep -oE time windows on SKILL.md (8 values) vs Daily_Events_UTC.md (21 values, none
  at 06:45/07:17/07:19/07:50); grep -niE 'pre.london|06:45|...' => rulebook 07:00-08:00 / 08:00.
- Y3: frontmatter description loop => raccoon-coach 219, miniend 140, daily-events 225 chars.
- Y5: grep for owner|last_verified|verify_command|version over 3 SKILL.md => exit 1, 0 matches.
- Y6: _run_query.py time_region (CL) => TIME_REGION_EXIT=1, KeyError:'win_rate' at
  src/time_region_analysis.py:241; _run_query.py spike on canonical replaydata.duckdb =>
  SPIKE_EXIT=0, 62 data rows (2026-07-30 08:00:15 .. 11:50:15).
UNCERTAIN:
- event_french_market_v4.py is the only live carrier of the algorithm I found; I did not
  exhaustively rule out a second implementation under another unsearched filename.
- The 2026-10-02 "do not publish" decision is read from a renderer comment; the deciding
  document was not among the 7 permitted files.
- Executing Y6 example 5 wrote the runner's own cache (miniend/spike/replaydata.json);
  no skill or rule file was edited by this run. `git status` shows pre-existing modifications
  to 6 skill files (db-data-pipeline, project-structure, raccoon-coach, run-daily) that were
  already present and were not touched here.
NEXT:
- Run S6-G0e/G0f/G0g/G0h as scripted gates BEFORE any daily-events or frontmatter edit;
  fix src/time_region_analysis.py:241 so example 3 returns rows, then re-run G0f.
FRICTION:
- Initial glob with relative paths returned no files; absolute paths from ls were required.
- Bash brace expansion and /tmp paths did not resolve consistently; explicit file lists and
  C:/Users/cosmin/AppData/Local/Temp were used for the measurements.
```
