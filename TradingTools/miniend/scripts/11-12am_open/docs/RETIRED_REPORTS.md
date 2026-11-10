# Retired reports

Kept so a reader who finds an old reference knows why the file is gone.

| report | retired | reason | replacement |
|---|---|---|---|
| `reports/event_1100_ladder_BASELINE.md` | 2026-11-10 | frozen 2026-09-28 snapshot, no script ever rebuilt it, and its numbers duplicated `event_1100_ladder.md` with no unique content (user verdict: "identical ... what's the point?"). Not referenced by `run_section.py` STAGES/EVIDENCE/REPORTS. | `reports/event_1100_ladder.md` + `findings/event_1100_ladder_<date>.json` |

A retired report is deleted, not archived — the JSON evidence is the durable record, and git
history holds the old Markdown if anyone truly needs it. Re-adding a snapshot means re-adding the
file to `run_section.py` and to `--check` in the same commit, so it can never rot silently again.
