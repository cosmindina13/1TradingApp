# Model Proposal Brief — S2 NEW REPORT

> **For:** Any model running this task (one run per model)
> **Your folder:** `model_proposals/Proposals_S2/<your_model_name>/` (create it)
> **Do NOT touch:** `pre_approved_plans/*.md` and `Proposals_S1/` (read-only)

## Your Task

Read the existing S2 plans and produce your OWN improved **NEW REPORT** (8-section session report) proposal.
You are competing with other models — make your version **find NEW ground**, not restate.

## Read These — and ONLY these (≈6 files, ~700 lines total)

1. `_shared_reference/BRIEF_S2.md` — this file
2. `pre_approved_plans/P2_S2_FINAL.md` (68 lines) — the previous design
3. `pre_approved_plans/P3_S2_DATA.md` (70 lines) — the data shape (**trust dispositions, re-measure counts**)
4. `Proposals_S2/raccoon/S2_REPORT_v2.md` — **what is already proposed. Do NOT re-propose §1–§9.**
5. `TradingTools/miniend/scripts/testing_trading-11_25/2026-11-25_NQ_0900-1000.md` (222 lines) — the richest prototype
6. `TradingTools/miniend/scripts/testing_trading-11_25/template_11_25_session.md` (60 lines) — the template that must die

## DO NOT read (they cost turns and add nothing)

- `template_NQ_EU_patterns.md` (367 lines) — it is event *data*, not a template shape.
- The other 4 prototype reports **in full** — they share an H2 fingerprint with #5. `grep -n '^## '` them instead (3 seconds, tells you every structural difference).
- `template_NQ_EU_session.md` (166 lines) — a stale copy of a dead format.
- `findings/*.json`, any CSV in full (`head -2` for the header).
- `P2_S1_FINAL.md` / `P3_S1_DATA.md` — S1 is closed.

## Fingerprint check before reading a second file

```bash
for f in "TradingTools/miniend/scripts/testing_trading-11_2"*/*.md; do echo "== $f"; grep -n '^## ' "$f"; done
grep -h -m1 '^| #' "TradingTools/miniend/scripts/testing_trading-11_2"*/*.md
```

If two files share an H2 list, read one. The differences you care about are always visible in the heading list.

## Format — read before you write

`_shared_reference/PROPOSAL_FORMAT.md` — section order, and how low-context models should query DuckDB with `read_csv` instead of writing pandas code.

## Write Your Output To

`model_proposals/Proposals_S2/<your_model_name>/S2_REPORT_v2.md`

## Rules

- **Plans only.** No file moves. No DB writes. Originals read-only.
- **Improve, don't restate.** Raccoon already covered: the 8 sections grounded per file, the field dictionary, exit-quality deprecation, 4 add-on trade groups, the `exit`-twice header, CSV re-export reality, D1–D6 decisions, R1–R4 risks, and the read-less protocol. Re-proposing any of these = FAIL.
- **Measured beats inherited.** Every count you quote must come from a command you ran this session, and you must name the command.

## What S2 must cover (9 sections)

1. The 8 sections — name, contents, stays-out
2. What the prototypes add/change
3. What dies (content / files / data-quality)
4. Migration order with gates
5. Field dictionary (the deliverable S5 consumes)
6. Measurements (with the exact commands)
7. Open decisions + your recommendation
8. Risks
9. What this version does differently vs P2_S2_FINAL and vs raccoon

## Acceptance

File exists at the path above; covers all 9 sections; **≥3 improvements not present in P2_S2_FINAL or raccoon's S2**; ends with:
`DONE:` or `PARTIAL:` or `BLOCKED:` + `WORK/DEFERRED/FILES/VERIFIED/UNCERTAIN/NEXT`.
