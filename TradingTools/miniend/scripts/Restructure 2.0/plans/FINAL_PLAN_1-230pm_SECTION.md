# FINAL PLAN — the 1-2:30pm section (`1-230pm_open`)

**Status: PLAN — decisions made, ready to build.**
**Date: 2026-11-16. Supersedes all earlier drafts.**

**Decisions applied:**
- Directory: **`1-230pm_open`**
- Question: **Q1 — Does the afternoon extend or retrace the 12:00 move?** (71% continuation, 12/17 dates)
- Q2: **discarded** — no decay to measure; use shared tools, not new code
- Q3: **discarded** — US wakes at 14:30, not a section boundary
- Q4: **excluded** — 14:25–14:29 settlement ramp, not market
- Baseline: **cross-day hour-slot** (leave-one-out)
- Resolution: **1-minute basis** (15s as overlay, per blueprint)
- `event_phase.py`: **parameterized** — `decompose()` now requires explicit `windows=`
- AI-friendly additions: JSON Schema + provenance fields + Pydantic models

**Canonical contract:** `TradingTools/miniend/scripts/docs/SECTION_BLUEPRINT.md`.

---

## 1. Why this is safe to build — the kill test, run

| measurement | result |
|---|---|
| 1-min bars, 13:00–14:30, usable dates | **90 / 90 on 17/17** |
| mean daily range 13:00–14:30 | **140.8 pts** |
| mean daily range 09:00–10:00 (known-good section) | 97.3 pts |
| **13:00–14:30 as a share of the morning** | **145%** |
| volume spikes >3× trailing-30min baseline in window | **27** (07-09am had 742 → 1 clean signal) |

**The window is 45% MORE volatile than 09:00–10:00.** It is the loudest hour-and-a-half of the day by range.

---

## 2. Two traps the data contains

### Trap 1 — the last 5 minutes are settlement, not market

| segment | n | avg volume |
|---|---|---|
| body 13:00–14:24 | 1,445 | 8,904 |
| **ramp 14:25–14:29** | 85 | **16,111** |

**The ramp is 1.81× the body.** 14:25–14:29 is excluded from event rates (Q4 decision).

### Trap 2 — round-hour volume spikes are data artifacts, not events

| minute | vs median | |
|---|---|---|
| **13:30** | **2.34×** | round hour |
| **14:00** | **1.90×** | round hour |
| 14:29 | 2.20× | settlement ramp |

07-09am proved that 08:00 and 09:00 spikes were **data artifacts**. Use the **cross-day hour-slot baseline** — compare each minute to the same clock hour on other days, leave-one-out.

---

## 3. The window — settled, proven twice

| encoding | bars/date | dates at 90 |
|---|---|---|
| half-open `[13:00, 14:30)` | **90** | **17/17** |
| closed `[13:00, 14:30]` | 91 | 0/17 |

Two independent derivations agree:
- SQL time literals: 17/17 at 90 for half-open, 0/17 for closed.
- Minute-of-day integers: `BETWEEN 780 AND 870` → **1547 = 17 × 91**; `>= 780 AND < 870` → **1530 = 17 × 90**.

**Encoding:**
```
X0_MIN = 780    # 13:00 = 13*60
X1_MIN = 870    # 14:30 = 14*60 + 30      window = 90 min = 90 1-min bars = 360 15-sec bars
```

---

## 4. Build steps

| # | step | artifact | gate |
|---|---|---|---|
| **1** | **Answer the question** | `docs/QUESTION.md` | Q1 written with falsifier result (71% continuation) |
| **2** | **Create skeleton** | `1-230pm_open/` with all dirs + `run_section.py` + `renderers/compose_report.py` | `python run_section.py --check` → exit 2 (expected: no evidence yet) |
| **3** | **Prefix literals** | `REPORT`, `OUTCOMES_REPORT`, `ALL_REPORTS`, chart prefixes | `grep -rn "09-10am" 1-230pm_open/` → **0 hits** |
| **4** | **Window + anchor** | `X0_MIN, X1_MIN = 780, 870` in `pipelines/*` + `chart/*` | `grep -rn "780\|870"` → exactly one pair; `495\|615` → 0 hits |
| **5** | **Register stages** | `STAGES`, `RENDERERS`, `OPTIONAL_STAGES` in `run_section.py` | `--only <stage>` runs one stage; renderer keys rejected |
| **6** | **Evidence stage** | `pipelines/build_event_data.py` — cross-day hour-slot baseline, excludes 14:25–14:29 | `--all` exit 0; 17 day files; `manifest.json` has exactly 4 keys |
| **7** | **8 chapters** | `render_parts/report_parts_v2/c1..c8` | `grep -c '^## ' reports/1-230pm.md` → **8** |
| **8** | **Chart** | `chart/*` with payload budget | payload < 250 KB, hard fail at 400 KB |
| **9** | **Docs + AI schema** | `docs/INVENTORY.md`, `docs/FEATURE_MATRIX.md`, `schemas/1-230pm_findings.schema.json` | both docs exist, schema validates |
| **10** | **Prove green** | — | `--check` exit 0 **and** `pytest tests/ -q` all pass |

**Green = exactly two commands:**
```
python TradingTools/miniend/scripts/1-230pm_open/run_section.py --check    # exit 0
python -m pytest TradingTools/miniend/scripts/1-230pm_open/tests/ -q       # all pass
```

---

## 5. What the section must contain (the contract, applied)

| element | value |
|---|---|
| directory | `1-230pm_open` |
| window | `[780, 870)` minutes-of-day = 13:00–14:30 UTC |
| bars | 90 × 1-min × 17 dates; 360 × 15-sec × 17 dates |
| entrypoint | `run_section.py` (only root entrypoint) |
| chapters | **8**, in order; 7 and 8 mandatory even when empty |
| rates | every rate carries **count + denominator** in the same paragraph |
| population | **17** sessions with intraday data (not 20 dates; 07-31 / 08-05 / 08-11 are rollover, excluded) |
| ticks | `ticks = points / 0.25`; dollars annotation only |
| baseline | **cross-day hour-slot, leave-one-out** (not trailing) — or 13:30/14:00 report as fake events |
| settlement | 14:25–14:29 **excluded** from event rates (Q4) |
| shared files | `shared/anchors.py`, `shared/measurements.py` unchanged; `shared/event_phase.py` **parameterized** (done) |

---

## 6. AI-friendly additions (local to this section)

These are additive, non-breaking, and make the section machine-readable:

### 6.1 JSON Schema for findings

`schemas/1-230pm_findings.schema.json` — validates the evidence output.

### 6.2 Provenance fields in every artifact

Every JSON gets:
```json
{"source_tool": "...", "tool_version": "...", "config_hash": "...", "derived_at_utc": "..."}
```

### 6.3 Pydantic models for main tables

`pipelines/models.py` — `SpikeEvent`, `PhaseResult`, `ConsumptionResult`.

---

## 7. What this plan deliberately does NOT do

| deferred | why |
|---|---|
| global DB tables for this section | Phase 1b flattens first; this section is a consumer, not a schema author |
| the HTML analysis tool (Variant 1/2) | separate decision; separate plan |
| deleting anything | "only then delete" rule from the blueprint |
| migrating other sections | out of scope; this plan builds one section |
| 15-second basis as primary | `bars_15sec` is available but 1-min is the sections' standard |
| Q2 (trend decay) | measurably empty (−0%); use shared tools if needed later |
| Q3 (round-hour check) | US wakes at 14:30; not a section boundary |
| Q4 (settlement ramp) | excluded from event rates; can revisit if US hours are added later |

---

## 8. The one-line summary

Build `1-230pm_open` on `[780, 870)` half-open, 90 × 1-min × 17 dates, 8 chapters, cross-day hour-slot baseline, settlement ramp excluded from event rates. **The question is Q1: does the afternoon extend or retrace the 12:00 move?** (71% continuation). The data says the window is worth it (145% of the morning's range); the plan says the build is mechanical (blueprint steps 1–10).