# Dead doc-reference decision table

Generated 2026-11-28 22:03Z from `close_audit --layer 2 --json` + `doc-ref-provenance.json`.

**retired** = git proves the file existed and names the commit that deleted it.
**phantom** = the name never existed in any commit — the doc claim was never true.

| doc | class | refs | retired | phantom | proposed action |
|---|---|---:|---:|---:|---|
| `docs/archive/09-10am/V2_DESIGN.md` | ARCHIVE | 8 | 2 | 6 | banner: historical document |
| `docs/archive/09-10am/GAP_ANALYSIS_vs_07-09am.md` | ARCHIVE | 4 | 4 | 0 | banner: historical document |
| `10-11am_open/docs/PHASE1_TOOL_VERDICTS.md` | DECISION RECORD | 18 | 9 | 9 | banner: historical document |
| `11-12am_open/docs/PHASE1_TOOL_VERDICTS.md` | DECISION RECORD | 17 | 12 | 5 | banner: historical document |
| `12-1pm_open/docs/PHASE1_TOOL_VERDICTS.md` | DECISION RECORD | 6 | 0 | 6 | banner: historical document |
| `docs/SECTION_BLUEPRINT.md` | LIVE | 20 | 20 | 0 | edit: remove/retire the claim |
| `07-09am_open/docs/REPORT_INDEX.md` | LIVE | 6 | 3 | 3 | edit: remove/retire the claim |
| `docs/SECTION_SHARED_TOOL_USAGE_07-09am.md` | LIVE | 6 | 2 | 4 | edit: remove/retire the claim |
| `docs/FEATURE_MATRIX.md` | LIVE | 3 | 3 | 0 | edit: remove/retire the claim |
| `docs/INVENTORY.md` | LIVE | 3 | 3 | 0 | edit: remove/retire the claim |
| `docs/SECTION_FILE_STRUCTURE.md` | LIVE | 3 | 1 | 2 | edit: remove/retire the claim |
| `07-09am_open/README.md` | LIVE | 2 | 1 | 1 | edit: remove/retire the claim |
| `12-1pm_open/docs/FEATURE_MATRIX.md` | LIVE | 2 | 2 | 0 | edit: remove/retire the claim |
| `README.md` | LIVE | 2 | 1 | 1 | edit: remove/retire the claim |
| `09-10am_open/reports/09-10am Explained.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `09-10am_open/reports/09-10am.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `1-230pm_open/docs/FEATURE_MATRIX.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `10-11am_open/docs/FEATURE_MATRIX.md` | LIVE | 1 | 0 | 1 | edit: remove/retire the claim |
| `10-11am_open/docs/STATUS.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `11-12am_open/docs/11-12AM_FEATURE_MATRIX.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `11-12am_open/docs/EVENT_INVENTORY.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `11-12am_open/docs/KNOWN_ISSUES.md` | LIVE | 1 | 0 | 1 | edit: remove/retire the claim |
| `11-12am_open/docs/RETIRED_REPORTS.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `11-12am_open/docs/SPIKE_COMPETITION_CHECK.md` | LIVE | 1 | 0 | 1 | edit: remove/retire the claim |
| `11-12am_open/event_1100_ladder/HOW_IT_WORKS.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `12-1pm_open/README.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `12-1pm_open/docs/EVENT_INVENTORY.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `12-1pm_open/docs/SECTION_HANDOFF.md` | LIVE | 1 | 1 | 0 | edit: remove/retire the claim |
| `charttools-old/dev/ARCHITECTURE_long_term.md` | LIVE | 1 | 0 | 1 | edit: remove/retire the claim |
| `charttools/dev/ARCHITECTURE_long_term.md` | LIVE | 1 | 0 | 1 | edit: remove/retire the claim |

## Totals

- ARCHIVE 12 refs · DECISION RECORD 41 refs · LIVE 63 refs
- retired (git-proven) 74 refs · phantom (never existed) 42 refs
