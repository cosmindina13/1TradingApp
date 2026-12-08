# RACCOON — S5 TEMPLATES + SCRIPTS PROPOSAL (v2)

> Author: Raccoon (coordinator) · Date: 2026-12-06 · Section: S5 TEMPLATES+SCRIPTS
> Basis: P2_S5_FINAL.md, P3_S5_DATA.md, plus my own corpus measurement
> Rule: **plans only** — no file moved, no DB written.

---

## 0. The one-line finding

**S5 is not a template section. It is the only section about RUNNING code — and every script it disposes of lives inside the archive folder that S4 is about to sweep.**

Both plans treat templates and scripts as documents to file. But 4 of the 4 scripts surveyed are **executable Python**, they run against the live DB, and **`_raccoon_query.py` is referenced 17 times by the `raccoon-coach` skill** — meaning the single most-used operational tool in this system is:
- stored in `Trading sessons/` (a **misspelled** folder S4 classifies as an archive),
- documented only by a skill file,
- and has **no caller anywhere in the `.py` tree**.

A disposition rule written for markdown will move it into the archive and break the coach.

---

## 1. Measured: where everything actually is

### M1. All four scripts live in one folder — inside the S4 archive

| Script | Path | Lines | md5 |
|---|---|---|---|
| `_raccoon_query.py` | `TradingWorkflow/Trading sessons/query-ai-scripts/` | **404** | 07cdc4b1 |
| `session_startup.py` | same | **278** | 0d55f9ca |
| `chunk_writer.py` | same | **223** | d39db8a3 |
| `benchmark_subagent.py` | same | **139** | 3d53137d |

**One folder. 1,044 lines of Python. Inside `Trading sessons/`** — the folder S4 measured as holding **11 of 20** old-model files and classified as archive-bound.

**P2_S5 says the disposition is "KEEP (improve) → query-ai-scripts/ (D-TOOLING)".** That is circular: the target is the folder they are already in, and that folder is being archived by another section. **P2 and S4 have directly contradictory dispositions for the same directory, and neither noticed.**

### M2. 🔴 The most-referenced script has zero code callers and 17 skill references

| Script | `.py`/`.md` callers inside the repo | Skill references |
|---|---|---|
| `_raccoon_query.py` | **0** (besides itself) | **`raccoon-coach`: 17**, `miniend`: 2, `session-continuity`: 3 |
| `session_startup.py` | **0** | `miniend`: 2 (shared count) |
| `chunk_writer.py` | **0** | 0 |
| `benchmark_subagent.py` | **0** | 0 |

**`_raccoon_query.py` is invoked by an agent following a skill, not by a program.** Every static call-graph analysis will conclude it is dead code. **It is the hottest path in the system.**

This is the single most dangerous disposition error available in S5: **a "no callers → remove" rule deletes the tool the coach runs on every session.**

### M3. `chunk_writer.py` and `benchmark_subagent.py` ARE genuinely dead — and P2 is right

| | Evidence |
|---|---|
| `chunk_writer.py` | 0 code callers, 0 skill refs; its own docstring calls it a workaround for one free model's ~8KB drop |
| `benchmark_subagent.py` | 0 code callers, 0 skill refs; 2 localhost models, hardcoded paths, one-off Sep-2026 benchmark |

**These two can be removed.** But the *same test* ("no callers") would condemn `_raccoon_query.py` too. **The discriminator is not call-graph — it is skill references.** That is the rule S5 is missing.

### M4. Templates: 6 real files, and the 08-03 triple is in this section too

| Template | Lines | md5 |
|---|---|---|
| `template_NQ_EU_session.md` | 167 | `dc7778c7` |
| `template_NQ_EU_patterns.md` | 368 | `d659ac7f` |
| `template_11_25_session.md` | 61 | `886f2b82` |
| `(-2026-08-03_NQ_template.md` | 148 | **`4a827785`** |
| `temp-2026-08-02_NQ_Session GenTemplate .md` | 132 | `2aa032d9` |
| `scripts/docs/SECTION_TEMPLATE.md` | 178 | `899ac382` |

**`template_NQ_EU_session.md` md5 `dc7778c7` = the 08-10 EU report.** It is not a template at all — it is a **filled report wearing a template name**, exactly as P2 §1 says. And `(-2026-08-03_NQ_template.md` is **`4a827785`, the triple** S4 resolved — so **the S5 disposition for that file is already decided by S4** and S5 must cite it, not re-decide it.

### M5. `SECTION_TEMPLATE.md` is a template *for sections*, not for sessions

`scripts/docs/SECTION_TEMPLATE.md` (178 l) is not in either plan's table. It is the **authoring template for architecture section docs** — a different species entirely. Disposing it as a "session template" would be a category error.

---

## 2. What dies / merges / moves

| # | Item | Disposition | Why |
|---|---|---|---|
| 1 | `_raccoon_query.py` | **KEEP — `D-LIVE-TOOLING`**, fix in place | **17 skill references.** The coach's only DB access path |
| 2 | `session_startup.py` | **KEEP — `D-LIVE-TOOLING`** | Referenced by skills; produces the pre-session block |
| 3 | `chunk_writer.py` | **REMOVE** | 0 callers, 0 skill refs, self-declared obsolete workaround |
| 4 | `benchmark_subagent.py` | **REMOVE** | 0 callers, 0 skill refs, one-off |
| 5 | `template_NQ_EU_session.md` | **DELETE THE NAME**, content = 08-10 report | md5 `dc7778c7` = a filled report, not a template |
| 6 | `template_NQ_EU_patterns.md` | **KEEP schema, DB-only the rest** | 25-field schema + heuristics survive; aggregates recomputable |
| 7 | `template_11_25_session.md` | **CHANGE — input to the one 8-section template** | 4-doc skeleton + 6 standing-rule copies |
| 8 | `(-2026-08-03_NQ_template.md` | **S4-OWNED** — cite S4's triple resolution | md5 `4a827785` |
| 9 | `temp-2026-08-02_NQ_Session GenTemplate .md` | **MERGE → the one session template** | 132 l, richest per-trade field set |
| 10 | `SECTION_TEMPLATE.md` | **NOT A SESSION TEMPLATE** — `D-GUIDANCE` (section authoring) | Different species; both plans missed it |
| 11 | `TOOL-ISSUES.md` | **KEEP consolidated** | Issue ledger for the surviving tools only |
| 12 | `11-24_trading_prep_9_10am.md` | **KEEP → pre_session_prep.md** | Separate document type (S1 §5) |

**Net: 4 scripts → 2 live + 2 dead. 6 templates → 1 session template + 1 pattern schema + 1 prep + 1 section template (not a session template) + 2 name-deaths.**

---

## 3. Label vocabulary

S5 cites **only** locked destinations: `D-LIVE-TOOLING` · `D-GUIDANCE` · `D-SESSION-TEMPLATE` · `D-EVIDENCE-DB` · `D-RULES`.

**`D-LIVE-TOOLING` must exist as a first-class destination** (raccoon proposed it in S4 §3 for the classifier cluster; S5 is where it does the most work — 4 scripts, 1,044 lines).

---

## 4. Migration order with gates

| Gate | Step | Pass condition |
|---|---|---|
| **S5-G0** | **Resolve the folder collision** | S4 and S5 agree on ONE disposition for `Trading sessons/query-ai-scripts/` — it moves as a unit to `D-LIVE-TOOLING`, not into the archive |
| **S5-G1** | **Skill-reference census before any deletion** | Every script has its `.py` **and** skill reference count recorded; nothing removed on call-graph alone |
| **S5-G2** | **Remove the 2 dead scripts** | `chunk_writer`, `benchmark_subagent`; note in `TOOL-ISSUES.md` |
| **S5-G3** | **Fix the 2 live scripts in place** | `_raccoon_query.py`: parameterize `--levels`, `--mid-setup`, bind SQL. `session_startup.py`: real Wilder ADX, drop duplicate dashboard render |
| **S5-G4** | **Template merge** | ONE `session_template.md` from `temp-2026-08-02` + `template_11_25_session` skeleton; placeholders marked DB-derivable, **never free text** |
| **S5-G5** | **Pattern schema extracted** | 25-field schema + 5 heuristics survive; aggregates DB-only |
| **S5-G6** | **Name-deaths** | `template_NQ_EU_session` → 08-10 report; `(-2026…` → S4's canonical name |

**S5-G1 before S5-G2 is the hard rule.** Call-graph analysis says all four scripts are dead. Only the skill census separates the two that matter.

---

## 5. Field dictionary — deltas only

1. **`source_lines` / `source_path` for templates** — the same provenance rule S4 applies to reports. A merged template must be traceable to the 4 inputs it came from.
2. **`db_derivable: bool` on every placeholder.** P2 §5 says placeholders must be "marked DB-derivable, never free text" — make it a field, not a comment, so a session can assert *why* a cell is empty.
3. **`units` enum per numeric field** (`ticks`/`points`/`usd`). P3 §7 flags MAE/MFE/`Ticks` mixing all three; freeze one per field or the merged template inherits the ambiguity.

---

## 6. Measurements — each with the command

| # | Claim | Command |
|---|---|---|
| M1 | 4 scripts, 1,044 lines, in `Trading sessons/query-ai-scripts/` | `glob **/script.py` + `wc -l` |
| M1 | They sit inside the S4 archive folder | same glob; path is `Trading sessons/` |
| M2 | `_raccoon_query.py` = 17 skill refs, 0 code callers | `grep -c -i raccoon_query .hermes/skills/*/SKILL.md` → raccoon-coach **17** |
| M2 | 0 callers in the `.py`/`.md` tree | `search_files` for all 4 names → only self + `TOOL-ISSUES.md` |
| M3 | `chunk_writer`/`benchmark_subagent` = 0 callers, 0 skill refs | same two commands, both zero |
| M4 | `template_NQ_EU_session.md` md5 = `dc7778c7` | `md5sum` → matches the 08-10 EU report |
| M4 | `(-2026-08-03_NQ_template.md` md5 = `4a827785` | `md5sum` → the S4 triple |
| M5 | `SECTION_TEMPLATE.md` = 178 l, in `scripts/docs/` | `wc -l` |

---

## 7. Open decisions + recommendation

- **D1: The folder collision.** `Trading sessons/query-ai-scripts/` — S4 archives `Trading sessons/`, S5 keeps scripts in it. **Recommend: the `query-ai-scripts/` subfolder moves as a unit to `D-LIVE-TOOLING`; the rest of `Trading sessons/` follows S4.** Rejected: leave scripts where they are — a folder-level archive rule then takes them.
- **D2: Script removal test.** **Recommend: remove only when `.py` callers = 0 AND skill references = 0.** Rejected: call-graph only — would delete the coach's DB access.
- **D3: Template count.** **Recommend: ONE `session_template.md` + ONE pattern schema + ONE prep + section-authoring template kept separate.** Rejected: one template for everything — pattern log and prep are different document types.
- **D4: `template_NQ_EU_session.md`.** **Recommend: delete the name, keep the content as the 08-10 report.** Rejected: keep as template — it is a filled report (md5 matches).

---

## 8. Risks

- **R0 (load-bearing): the archive sweep kills the coach.** `_raccoon_query.py` is in the folder S4 archives and has **17 skill references**. A folder-level rule takes it; nothing else in the system can query the DB for a session.
- **R1: call-graph says all four scripts are dead.** Only the skill census separates the live two from the dead two. Any "no callers" rule applied without the census deletes the hottest tool.
- **R2: the two sections contradict each other on one folder.** S4 archives `Trading sessons/`; S5 keeps scripts in `Trading sessons/query-ai-scripts/`. Unresolved, whichever runs second wins silently.
- **R3: `template_NQ_EU_session.md` is a filled report wearing a template name** — merging it into the canonical template imports 08-10 data as if it were structure.
- **R4: the 4-doc split has no new-model fields.** The merged template will have empty mandatory sections (MAE/MFE, exit quality, violations) for every historical session; unmarked, the trader fills them with guesses.

---

## 9. What this version does differently

1. **The folder collision** — S4 archives `Trading sessons/` while S5 keeps 4 live scripts inside it. Neither plan saw it. **Two sections, one directory, opposite dispositions.**
2. **Skill references as the removal test** — `_raccoon_query.py`: **17 skill refs, 0 code callers**. A call-graph says dead; the coach says otherwise. This is a *new deletion criterion* no plan proposed.
3. **`SECTION_TEMPLATE.md` is not a session template** — both plans missed it; disposing it as one is a category error.
4. **`template_NQ_EU_session.md` confirmed by md5** (`dc7778c7`) as a filled report, not a template — S5 can settle this without S4's help.
5. **The 08-03 triple is S4-owned** — S5 must *cite* S4's resolution (`4a827785`), not re-decide it. Cross-section dependency made explicit.
6. **`D-LIVE-TOOLING` as a first-class destination** — 1,044 lines of running code have no home in either plan's vocabulary.
7. **`db_derivable` and `units` as fields**, not comments — P2/P3 state them as prose; fields make them enforceable.

---

## REVIEW

```
DONE: Full S5 proposal with 7 new items measured against the live tree.
WORK: Located all 4 scripts (1,044 lines) in Trading sessons/query-ai-scripts/.
      Measured skill-reference counts (raccoon-coach: 17 for _raccoon_query) vs
      code callers (0 for all four). Confirmed both dead scripts. Verified template
      md5s against S4's triple and the 08-10 report.
FILES: this proposal.
VERIFIED:
  - 4 scripts, 1,044 lines, one folder, inside the S4 archive          (glob + wc)
  - _raccoon_query.py: 0 code callers / 17 raccoon-coach skill refs     (grep -c + search_files)
  - chunk_writer, benchmark_subagent: 0 / 0                            (same)
  - template_NQ_EU_session.md md5 dc7778c7 = 08-10 EU report           (md5sum)
  - (-2026-08-03_NQ_template.md md5 4a827785 = S4 triple               (md5sum)
  - SECTION_TEMPLATE.md 178 l, scripts/docs/                            (wc -l)
UNCERTAIN:
  - Whether session_startup.py is still run by a human at session start or has
    been superseded by the coach skill; it has 0 code callers and appears in
    skill text only under a shared count.
  - Whether any script is invoked from outside the repo (a shell alias, a
    scheduled task, a Windows shortcut) - the static census cannot see that.
  - The exact rulebook lines D1 in P2 asks about (121-1080) were not re-read.
NEXT: Dispatch tinsel/seaglass/hy4 with this ban list; they get the script
      census + 2 template files, not the whole tree.
```
