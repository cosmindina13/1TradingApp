# 11–12am Detector Index (T1–T6) — RETIRED

**Status: RETIRED 2026-09-29. The code this file indexed has been deleted.**

The T1–T6 detectors lived in `legacy_scaffold/detectors.py` and
`event_1100_opening/archive/`. Both were removed on 2026-09-29 after the
section reached 5 of 5 tools and tool 5 (`event_1100_structures`) became the
structure authority.

**Nothing in the current tool set imports any of it.** The three legacy test
modules were already dead before deletion — they could not resolve the
`shared` package and failed at collection with `ModuleNotFoundError`, so they
were never protecting anything.

### Why it was deleted rather than kept

| Reason | Detail |
|---|---|
| Superseded | `T1` → `STRUCT_LEG`, `T3` → `E7_*`, `T6` → `STRUCT_V` |
| Never implemented | `T2`, `T4`, `T5` existed on paper only |
| Not runnable | The archive scripts did `from detectors import ...`, so they died with the scaffold |
| Tests already broken | `test_spike_recurrence.py`, `test_structure.py`, `test_zigzag.py` all failed at collection |

**It is recoverable** from git if ever needed:

```bash
git log --all --oneline -- 11-12am_open/legacy_scaffold
git checkout <commit>^ -- TradingTools/miniend/scripts/11-12am_open/legacy_scaffold
```

The snapshot commit is the one immediately preceding the deletion.

---

## Where each retired detector lives now

| Retired | What it was | Replaced by |
|---|---|---|
| `T1` | zigzag legs | `STRUCT_LEG` — pivot legs via `shared/smc_events.py` |
| `T2` | 11:00 volume spike gate | **nothing** — never implemented in the current set |
| `T3` | consumption of the 11:00–11:30 move | `E7_MIDDLE_EVENT` / `E7_WIPE` / `E7_GRADE` |
| `T4` | 12:00 volume event | **nothing** — never implemented. Do not quote a 12:00 volume number from this section. |
| `T5` | per-slot displacement | **nothing** — never implemented |
| `T6` | V / reverse-V | `STRUCT_V` |

## What to use instead

**Start at `docs/EVENT_INVENTORY.md`.** It is the live index of every event
identifier in this section, with windows, definitions, and run commands, plus
an explicit "NOT tracked" table.

Then:

| You want | Read |
|---|---|
| The section overview | `README.md` |
| Every event tracked | `docs/EVENT_INVENTORY.md` |
| Ownership, thresholds, traps | `docs/11-12AM_FEATURE_MATRIX.md` |
| The technical stack | `event_1100_ladder/HOW_IT_WORKS.md` |
| Defects and their fixes | `docs/KNOWN_ISSUES.md` |
| Decisions and withdrawn numbers | `.retired/20261109_193420_PLAN.md` (retired 2026-11-09) |
| The original observations | `.retired/20261109_193420_what_i_noticed.md` — AUTHORITATIVE for intent |

## The one result that was never superseded

The legacy pilot on 2026-08-18 recorded these, and they remain the only
chart-verified findings in the section:

| Event | Verdict |
|---|---|
| 2026-08-18 11:19 BOS bear | ✅ confirmed by user |
| 2026-08-18 11:28 CHOCH bull | ✅ confirmed (user: 11:26) |

Plus Event 7's eight named days, all of which read `PARTIAL` or `FULL` after
the 2026-09-28 anchor fix. Everything else rests on internal consistency and
is labelled provisional.
