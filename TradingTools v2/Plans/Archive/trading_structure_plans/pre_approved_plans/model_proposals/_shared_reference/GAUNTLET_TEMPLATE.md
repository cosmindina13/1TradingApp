# S1–S6 Multi-Model Gauntlet — Master Template

> **The process in one line:** 6 sections × 4 models, one section at a time, each model gets ONE run, each writes its own proposal in its own folder, originals stay untouched.

---

## The cast (4 models, 4 harnesses)

| # | Model | Harness | Provider | Reasoning | Folder |
|---|---|---|---|---|---|
| 1 | Raccoon | Hermes (me) | openrouter | on | `model_proposals/raccoon/` |
| 2 | Tinsel | opencode `run` | Zen free | **off** | `model_proposals/tinsel-alpha/` |
| 3 | Seaglass | opencode `run` | Zen free | on | `model_proposals/seaglass-alpha/` |
| 4 | hy4 | Hermes agent (`delegate_task`) | Orca | on | `model_proposals/hy4/` |

**Key difference per leg:** Tinsel/Seaglass go through opencode CLI; hy4 goes through Hermes `delegate_task` pinned to Orca. Same task, different harness — that's the test.

---

## The loop (repeat per section S1→S6)

```
FOR each section S (S1, S2, ... S6):
  1. Coordinator writes/updates the section BRIEF (one file, reused by all models)
  2. Dispatch model 2 (tinsel)  → wait REVIEW → verify file
  3. Dispatch model 3 (seaglass) with "find ONLY new vs prior" → wait → verify
  4. Dispatch model 4 (hy4)      with "find ONLY new vs all prior" → wait → verify
  5. Coordinator compares all 4, picks winners, moves to next section
```

**Rule:** never dispatch two models on the same section at once. One finishes, the next reads its output so it hunts NEW ground.

---

## The one brief that travels (copy → fill 3 blanks)

```
Task: Produce your OWN improved <SECTION> proposal — finding ONLY NEW improvements beyond prior proposals.

Read first (in order):
1. model_proposals/_shared_reference/BRIEF_<SECTION>.md
2. model_proposals/_shared_reference/SIMILAR_DATA_STRUCTURES.md
3. pre_approved_plans/P2_S< N >_FINAL.md
4. pre_approved_plans/P3_S< N >_DATA.md
5. pre_approved_plans/P2_POLISH.md
6. pre_approved_plans/P2_SECTION_MAP.md
7. model_proposals/raccoon/<SECTION>_v2.md        (ALREADY-PROPOSED — do NOT re-propose)
8. model_proposals/tinsel-alpha/<SECTION>_v2.md   (ALREADY-PROPOSED — do NOT re-propose)
9. model_proposals/seaglass-alpha/<SECTION>_v2.md (ALREADY-PROPOSED — do NOT re-propose)
   [add model_proposals/hy4/<SECTION>_v2.md once hy4 has run]

Write to: model_proposals/<YOUR_MODEL>/<SECTION>_v2.md

CRITICAL: Re-proposing a covered item = FAILURE. Find NEW ground only.
Follow the SAME 9-section structure as the prior proposals.
Plans only. No file moves. No DB writes. pre_approved_plans/ is read-only.
End with REVIEW block (DONE:/PARTIAL:/BLOCKED: + WORK/FILES/VERIFIED/UNCERTAIN/NEXT).
```

**The 3 blanks to fill each time:** `<SECTION>` (S1..S6), `< N >` (1..6), `<YOUR_MODEL>`.

---

## Per-run dispatch commands

**Opencode legs (tinsel, seaglass):**
```bash
unset PWD; cd "E:/1TradingApp"; ~/.opencode/bin/opencode.exe run --auto \
  --agent <agent> --model opencode/<slug> "<the brief above>"
# background=True, notify=True → STOP, wait for REVIEW
```

**Hermes leg (hy4):**
```
delegate_task(tasks=[{goal: "<the brief above>", context: "<covered-items list + constraints>"}])
# pinned to orcarouter/tencent/hy4-preview-free via provider
```

---

## What the coordinator does each cycle (YOU)

1. **Before dispatch:** make sure `model_proposals/<model>/` exists; update the brief's "already-covered" list with any new winner from the prior section.
2. **After REVIEW lands:** verify the file is REAL (`wc -l`, `grep '^## '`), read it, check the acceptance gate (≥3 new items), report what's new vs re-sniffed.
3. **After all 4 on a section:** pick the winners, note them in `model_proposals/README.md`, move to next section.

---

## Acceptance gate (same every time)

- File exists at `model_proposals/<model>/<SECTION>_v2.md`
- Covers all 8 sections + §9 comparison
- Contains ≥3 improvements NOT in any prior proposal (re-proposing = fail)

---

## Section order (S1 is the keystone)

S1 SKELETON → S2 NEW REPORT → S3 RULEBOOK → S4 OLD MODEL → S5 TEMPLATES+SCRIPTS → S6 SKILLS

---

## Status tracker (update as you go)

| Section | Raccoon | Tinsel | Seaglass | hy4 | Winner(s) |
|---|---|---|---|---|---|
| S1 | ✅ | ✅ 6 new | ✅ 16 new | ⏳ | TBD |
| S2 | — | — | — | — | — |
| S3 | — | — | — | — | — |
| S4 | — | — | — | — | — |
| S5 | — | — | — | — | — |
| S6 | — | — | — | — | — |