# ARE WE PROGRESSING? — build vs plan assessment

> Written 2026-12-08 · coordinator (Hermes) · honest scorecard, not a highlight reel
> Authority: `MANIFEST.md` gate order + `HANDOVER_PHASE6.md:72` section order.
> Source of truth for "done" is an artifact on disk that was read back, never a green tick.

---

## Short answer

**Yes — but we have finished the *easy third*, and the hard third is still ahead.**

Concretely: of the 9 steps in the authoritative gate order, **3 are fully closed, 1 is
partly closed, and 5 have not started.** The work completed so far is almost entirely
*infrastructure* — paths, pins, roles, a test harness. No **trading record** has been
migrated yet, and no **report** has been built. Those are the two things the whole plan
exists to produce.

The good news is structural: the foundation we laid is exactly the part that, done wrong,
silently poisons everything downstream (wrong DB root, wrong paths, frozen-before-audit).
That risk is now retired, and it is *tested*.

---

## Scorecard against the 9-step gate order

| # | Gate order step | Status | Evidence on disk |
|---|---|---|---|
| 1 | **S5-G0** extract `query-ai-scripts/` + classifier → `scripts/live/` | ✅ **done** | `scripts/live/query-ai/` 2 live scripts + TOOL-ISSUES; `scripts/live/event-classifier/` 4 files, all sha256 MATCH. (Archive of the dropped 2 is S5-G2, a later gate.) |
| 2 | **S4** fills census — 504 fills / $22,374.36 | 🔵 **in flight** | Bonsai measuring now → `fills-census.md` |
| 3 | **S3-G9** evidence load to DB before archive | ⬜ not started | — |
| 4 | **S1-G0** `FORBIDDEN_DB` hard error + root pin | ✅ **done** | `06_datasource.tsv`, `root_manifest.json` |
| 5 | **S6-G0a** pointer audit before path freeze | ✅ **done** | `pointer-audit.md`, 10 dead targets, corrected gate command |
| 6 | **S1-G1** re-verify fills, freeze tree | ⬜ blocked on step 2 | 45 dirs + 45 `.role` ready |
| 7 | **S4-G5d/G7** corpus migration into day containers | ⬜ not started | — |
| 8 | **S2** day-file render prototype | ⬜ not started | — |
| 9 | **S5-G3** live fixes + **S6** sell-gate rewrite | ⬜ not started | — |

**Closed: 3 of 9.** In flight: 1. Not begun: 5.

---

## By phase (my own decomposition, `BUILD_STRATEGY.md`)

```
PHASE 0  FREEZE        [########## ] 80%   DB pin done, formatting split NOT done
PHASE 1  MATERIAL      [########   ] 75%   copy done, sweep done, equivalence NOT done
PHASE 2  STRUCTURE     [#####      ] 45%   tree+roles done, audit done, corpus NOT migrated
PHASE 3  RECORDS+REPORT[#          ] 10%   census in flight; no report exists
PHASE 4  HARDEN        [           ]  0%
```

Harshest number: **no day file exists, and no fill row has been parsed into the tree in a
form the plan accepts.** Everything so far is scaffolding around that.

---

## What we learned that the plan did not know

This is the part that makes the progress real rather than decorative. Four plan defects
were found by measurement, none by design review:

| # | Finding | Why it matters |
|---|---|---|
| 1 | **Description-cap gate is broken.** It measures `description: \|` as 1 char. `modern-web-guidance` is **855**, not 1. Real count is **8 of 9** over cap, not 7. | S1 §6 I4 and S6 F12 carry a wrong denominator. M7 ("malformed, out of scope") is not malformed — it is invisible to the gate. **Fixing the gate is a prerequisite for S6, and it was never on the list.** |
| 2 | **`chunk_writer.py` retired 2026-12-10 — not imported into v2** | No use in last 3 months (untouched since 2026-09-02; TOOL-ISSUES guidance last dated 2026-09-10; 0 callers). This ownership decision supersedes the earlier relocated-not-dead verdict. |
| 3 | **`13_STRUCTURE_CONTRACT.md` is a ghost** | S1-G10 says "keep 13" of the plan docs; that file exists nowhere. The delete gate cannot be satisfied as written. |
| 4 | **`event-list.md` lives inside the archive target** | The `daily-events` skill points at it. S1 already promises it at `scripts/live/`. Extraction is running now — this is R2 caught before it fired. |

Plus one the code found: **`compileall` + a grep gate both passed while a broken path was
live** (`miniend/miniend`). That is now a 6-assertion test with a proven negative control.

---

## What has NOT been done, stated plainly

- **No fill has been counted yet.** The 504 / $22,374.36 figure is still a *claim from the
  plan*, not a measurement this build produced. Bonsai is checking it right now. If it does
  not reproduce, the plan's own baseline is wrong and step 2 becomes a re-derivation, not a
  confirmation.
- **No miniend/report file exists.** `miniend/reports/` is an empty directory with a `.role`
  file. This is the actual product.
- **The formatting split (Step 0 / P0.2) never happened.** `auto_grid()` still parses CSVs in
  `scribe_v1`. That means the "one CSV parser" rule is still violated in the live tree. It is
  not urgent (nothing has run yet) but it is a prerequisite for the fills work landing cleanly.
- **No equivalence proof.** MIGRATION_PLAN §1.3 step 5 wants v1-vs-v2 byte-identical evidence
  JSON on 3 dates. Not run. Until it is, "the copy works" rests on `compileall` and `--help`,
  which we have already proven are insufficient.

---

## Honest risk read

| Risk | Status |
|---|---|
| Wrong DB root silently used | **retired** — pinned, TSV gate, test asserts the decoy raises |
| Frozen paths with dead pointers | **retired** — audit done before freeze (this was sequencing item 5 of 9, done 3rd — ahead of schedule) |
| Path segments silently broken | **retired** — tested, negative-controlled |
| Report built before the fill census | **still live** — nothing enforces the order yet except my sequencing |
| `run_daily.py` broken by archiving | **still live** — uninventoried, will break at S5-G3 |
| `bars_1min` rebuild owner unassigned | **still live** — documented, not ruled |

Two of the three load-bearing risks in the plan (R1 CSV-vs-md authority, R2 archive kills
live code) are untouched because their gates are steps 2 and 7.

---

## The straight answer to "are we progressing?"

**Structurally: yes, and faster than the gate order implies** — because we did the
cheap-to-verify, expensive-to-get-wrong work first (pin, roles, audit, paths, tests) and
those three gates will never need revisiting.

**Substantively: we are at the starting line of the real work.** The plan's whole point is
*the broker fill is the record*. **We have not yet read a single fill in a way this build
owns.** That is the next thing, and it is running.

If the census reproduces 504 / $22,374.36, the next wave is evidence→DB then corpus
migration, and the remaining steps get faster because the tree and the pins are settled.
If it does not reproduce, stop and re-derive before anything else — because every later
number inherits it.
