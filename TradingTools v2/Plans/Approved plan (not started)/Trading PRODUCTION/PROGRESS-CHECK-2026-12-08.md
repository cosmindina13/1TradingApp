# PROGRESS CHECK vs THE PLANS — 2026-12-08 (evening)

> Measured live, not recalled. Every number below was produced by a command run in this
> session. Where a number moved since the last check, the movement is stated.
> Supersedes the figures in `PLAN_RELATIONSHIP.md`, which was written before the
> import-root findings and the 544 anchor decision.

---

## 1. Gate order — 9 steps from MANIFEST.md

| # | Gate step | Status | Evidence |
|---|---|---|---|
| 1 | **S5-G0** scripts extract | ✅ **DONE** | `scripts/live/` — query-ai (3 files) + event-classifier (4 files), sha256 MATCH |
| 2 | **S4** fills census | ✅ **DONE, anchor CHANGED** | 544 fills / $25,892.96 across 18 CSVs, 6 dates. Independently reproduced to the cent |
| 3 | **S3-G9** evidence → DB | ⬜ not started | — |
| 4 | **S1-G0** datasource pin | ✅ **DONE** | 18 tables verified live this turn; decoy raises |
| 5 | **S6-G0a** pointer audit | ✅ **DONE** | `pointer-audit.md`, 10 dead targets; gate command corrected (8 of 9, not 7) |
| 6 | **S1-G1** tree freeze | 🟡 **blocked** | tree exists but 23 of 44 role dirs are empty; 320 copied files not wired |
| 7 | **S4-G5d/G7** corpus migration | ⬜ not started | — |
| 8 | **S2** day-file render | ⬜ not started | `miniend/reports/` has no product |
| 9 | **S5-G3** + **S6** sell gate | ⬜ not started | — |

**Closed: 4 of 9** (was 3). Step 2 moved from "in flight" to "done" — **and its target
number changed**, which is why step 6 is now blocked rather than merely unstarted.

---

## 2. The v2 tree — measured

```
role dirs:          44        (was reported 45, then 46; 44 is correct now —
                               two role dirs disappeared with the off-plan
                               miniend/scripts removal)
empty (only .role): 23
populated:          21
```

**More than half the tree is still an empty marker file.**

| node | files | note |
|---|---:|---|
| `scripts/` | **513** | 320 sections + 193 sibling packages (new this session) |
| `miniend/` | 35 | `_paths.py`, etl, tests, `_foundation` |
| `miniend/` | 8 | still no report product |
| `miniend/evidence/` | 6 | |
| `reference/` | 4 | |
| `_plan/` | 4 | |
| `guidance/` | 3 | |
| `miniend/rules/` | 1 | plan expects 7 |
| `index/` | 1 | plan expects 2 |
| `observations/` | 1 | |

`scripts/` went 325 → **513 files** this session: the four sibling packages
(`shared` 38, `shared_features` 21, `core` 5, `_shared` 2 .py plus docs/tests) were copied
and the shim added. `charttools` (76 files) is still NOT copied.

---

## 3. Fixed and proven vs found and not fixed

### Fixed, each with a proof

| fix | proof |
|---|---|
| Dead `CSV_DIR` in 4 ETL scripts | every `_paths` anchor resolves on disk |
| Guard blind spot | 2 new tests; **negative control** — reinjecting the bug turns the suite red |
| Off-plan `miniend/scripts/` tree | removed; files relocated to root `scripts/` per S1 §2 |
| Import-root problem | `scripts/_bootstrap.py`; **8/8 real modules import**, incl. `core.tool_registry` which failed the probe |
| Windows can be wired | verified: a file inside `sections/07-09am_open` imports `shared.population` via the shim |
| Fills duplicate scare | the 31 "duplicate" rows are real scaled entries — `sum(Profit) == CumNet[0]`, 18/18 |

**Test suite: 9 passed, exit 0.**

### Found but NOT fixed

| finding | consequence |
|---|---|
| 320 window files copied, not wired | they import only with the shim on the path; nothing edits them yet |
| `charttools` (76 files) not copied | declared in `SIBLING_PACKAGES`, absent on disk |
| G4 "VERBATIM" gate now FALSE | must be re-scoped in writing before it runs |
| `scripts/pipeline`, `tests`, `docs` | plan gives no source/count → build nodes, not copy (R2) |
| `13_STRUCTURE_CONTRACT.md` ghost | S1-G10 says keep 13; file exists nowhere |
| `run_daily.py` uninventoried | S5-G3 archiving 19 files would break it |
| `bars_1min` rebuild owner | unassigned |

---

## 4. Phase view

```
PHASE 0  FREEZE        [########## ] 85%   DB pin done; formatting split NOT done
PHASE 1  MATERIAL      [#########  ] 80%   copy done; equivalence proof NOT done
PHASE 2  STRUCTURE     [#######    ] 65%   tree+roles+audit+import-root done; NOT wired
PHASE 3  RECORDS+REPORT[#          ] 10%   census done; NO report exists
PHASE 4  HARDEN        [           ]  0%
```

Phase 2 rose 45% → 65%, but **not because more was copied** — because the import root was
diagnosed, decided and proven. The copy itself is still blocked.

---

## 5. Are we progressing?

**Yes — and the last two sessions changed the KIND of progress.**

Early progress was additive: copy files, count dirs, tick gates. That produced a tree that
looked 45/45 complete and was **a scaffold** — 23 of 44 dirs empty, 320 files that could
not import, 194 plan-numbered files absent.

Recent progress is **subtractive and diagnostic**: it keeps finding that earlier green
ticks measured the wrong thing.

- sha256 MATCH proved bytes, not behaviour → 320 files dead on import
- `compileall` proved syntax, not resolution → dead `CSV_DIR`
- the desc-cap `awk` proved the command ran, not that the skill complied → 8 of 9, not 7
- the fills census proved a number whose scope was wrong → 544, not 504

**Four gates this build "passed" and then retreated from.** That is not failure — it is
the reason a second attempt is worth doing. But it does mean the honest completion figure
is lower than the tick count.

**Straight answer:** about **one third through**. The infrastructure is now genuinely
trustworthy (tested, not assumed). The remaining work — WIRE the 320, copy + shim
`charttools`, then S3-G9 and the first report — is the part never yet attempted.

---

## 6. The one blocker to clear first

**Wire the 320 already-copied window files to the shim.** They are the largest body of
already-paid-for work in the tree and currently do nothing. Everything after them (corpus
migration, reports) assumes they run.

Until an import test passes **from inside a window package's entry point**, no gate after
step 5 should be counted as closed.
