# STATUS — miniend Section Migration

**Last updated:** 2026-09-18 (UTC)  
**Section:** `E:/1TradingApp/TradingTools/miniend/`  
**Parent:** `E:/1TradingApp/architecture/PLAN.md`  
**Current mode:** planning and documentation only; no miniend code or data moved

## Current Step

The section contract, reusable section-plan template, and miniend migration plan are being established. The next execution step is a bounded baseline of current commands, inputs, outputs, and ownership before any file movement.

## Verified State

- Parent architecture plan exists at `E:/1TradingApp/PLAN.md`.
- `miniend` is designated as the future main application but is scheduled for reorganization after upstream data, performance, and analysis boundaries exist.
- The canonical data boundary is `E:/1TradingApp/TradingTools/data/`.
- Streamlit, HTML reporting, and vision are excluded from v2.
- The reusable template is `E:/1TradingApp/TradingTools/docs/templates/section-plan-template.md`.
- No miniend source, database, cache, journal, or playbook was modified in this planning pass.

## Known Issues

| Issue | Impact | Next Action |
|---|---|---|
| `_run_query.py` mixes command routing, cache writes, and direct database access | Hard to test and easy to tangle | Define a command/result contract first |
| Query results and pending signals are written inside the miniend code tree | Generated data is mixed with source | Move outputs to canonical data/cache paths |
| `TradingWorkflow` contains playbooks, records, findings, and executable helpers | Agents cannot tell code from reference data | Separate workflow, research, agent, and records boundaries |
| Several event variants and hardcoded date ranges exist | Duplicate behavior and stale outputs | Select one canonical detector per event and externalize configuration |
| Current instructions contain stale paths and duplicated references | Agents may follow contradictory rules | Update the section README, plan, status, and master index together |
| Existing miniend skill is in a read-only external skill directory | It cannot be the writable section source of truth | Keep the regular section docs canonical and update the master index |

## Context Protocol

For each task:

1. Read only `README.md`, the relevant part of `PLAN.md`, and the current `STATUS.md`.
2. Read one schema or playbook only if the task needs it.
3. Use bounded file searches and targeted reads; do not inventory the entire repository again.
4. Record the exact command, input, output, and result in this file.
5. Stop on a failing acceptance test; do not continue into the next task.

## Next Tasks

1. Freeze a miniend baseline: commands, files, data sources, outputs, and representative results.
2. Define the command registry and versioned result schemas.
3. Establish the path/data resolver and cache contract.
4. Separate agent tools, workflow helpers, research detectors, and generated records.
5. Integrate with v2 services and run section tests.

## Completion Gate

The section is not complete until:

- [ ] every active command has one owner and one result contract;
- [ ] no command depends on the caller's working directory;
- [ ] generated files live only under `E:/1TradingApp/TradingTools/data/`;
- [ ] `miniend` calls services rather than scattered scripts;
- [ ] unit, integration, migration, and operational tests pass;
- [ ] `INSTRUCTIONS.md` points to the current section documents;
- [ ] legacy compatibility and rollback are documented.
