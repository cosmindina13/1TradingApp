# SECTION HANDOFF — `11-12am_open`

**What a new maintainer must not break.** Two traps are structural: they are properties of
`run_section.py`, not of any single tool, and both make the section look healthy when it is not.

---

## Trap 1 — `event_1100_ladder_BASELINE.md` is an orphan output

`run_section.py:73` declares it as the `ladder` stage's output. **No script writes it.**
`run_pilot.py:56-58` writes `reports/event_1100_ladder_<date>.json` and prints a timeline; nothing
emits that Markdown. The file is dated 2026-09-28 and precedes the pivot work.

**Why it survives every check:** `check_consistency` tests existence only (`:218-222`) and the file
exists. It is also invisible to the freshness guard, for the reason in Trap 2.

**Do not:**
- delete it — `--check` would report it missing at `:218-222` and nothing could rebuild it;
- point a new stage at it — it is a frozen snapshot, not a generated report;
- "regenerate" it by hand — a hand-written report is not evidence (`docs/SECTION_TEMPLATE.md:157-159`).

**If you fix the declaration:** change `:73` to the JSON the tool actually writes, and move the
snapshot to `reports/` labelled *provenance, not rebuildable*. One commit, both halves.

---

## Trap 2 — the freshness check silently skips reports it cannot match to evidence

`run_section.py:236-237` selects the evidence a report quotes by filename:

```python
quoted = [find_output(f) for f in EVIDENCE if f.startswith(stem) or stem in f]
...
if not quoted:
    continue          # :239-240 — silent
```

If no evidence filename contains the report's stem, the report is **never** freshness-checked and
`--check` says nothing. Today that covers `event_1100_ladder_BASELINE.md` and
`event_1100_ladder_vs_pivots.md` (whose evidence is `pivot_depth_ladder.json`).

A third instance is the composed report: `event_1100_ladder.md` is not in `REPORTS` at all, because
`REPORTS` is derived from `STAGES` only (`:84-85`).

**Do not** trust a green `--check` as proof that a report is current. Ask instead:
*which evidence file does this report's stem match?* If the answer is "none", the check never looked.

**If you fix it:** replace the `continue` with a problem, and add an explicit report → evidence map
beside `STAGES`. A skip is not a pass.

---

## Other things that look wrong but are deliberate

| thing | why it is correct |
|---|---|
| Four different scan windows (`630/780`, `640/750`, `640/720`, `660/667`) | Four different questions: Event 7 search, section scan, in-frame breaks, the 11:07 hard cap. Do not "unify" them. |
| `detect_atoms.py` not merged into `shared/structure.py` | The census partitions **every** bar and discards nothing; `detect_legs` skips and filters. The census is the record. |
| `measure_four_directions.py` not replaced by `shared/event_phase` | Different denominator (whole 10:40–11:27 span vs pre-range) and a multi-bar SPIKE. 0/17 SPIKE agreement is the *reason*, not a bug. |
| `event_1100_ladder_BASELINE.md` older than every other artifact | It is a snapshot, not a build product (Trap 1). |
| Rollover dates 2026-07-31 / 08-05 / 08-11 absent from every table | `NO_DATA` by data, not "missing". Excluded from denominators, never counted as zero-fire days. |

---

## Run order that cannot lie

```bash
cd TradingTools/miniend/scripts/11-12am_open
"E:/1TradingApp/.venv/Scripts/python.exe" run_section.py --check   # exit 0 expected, exit 2 on drift
```

A full rebuild writes the stage Markdown **before** its JSON; the check forgives 2 seconds of that
ordering (`:242-252`) and nothing else. A report older than its evidence by more than two seconds
fails.

---

## Where the state lives

| question | file |
|---|---|
| what is broken, and the fix | `docs/KNOWN_ISSUES.md` |
| what is measured, by what, over what window | `docs/EVENT_INVENTORY.md` |
| what can be reused, and from where | `docs/11-12AM_FEATURE_MATRIX.md` |
| why each tool got its verdict | `docs/PHASE1_TOOL_VERDICTS.md` |
| how the section got here | `docs/PHASE0_LOCAL_TOOL_AUDIT.md` |
| retired planning docs | `.retired/20261109_193420_*` |
