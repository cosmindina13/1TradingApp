# STATUS — artifact contract layer

**2026-12-12 · measured, not assumed.** Supersedes the 2026-11-16 snapshot (349/349, exit 0):
since then 07-09am was adopted (2026-11-18), 09-10am evidence moved to DuckDB
`section_findings` and the section was retired to UNADOPTED (2026-11-27), and validity
regressed in two sections. Numbers below are from `contract_status.py` run 2026-12-12.

| Gate | Result |
|---|---|
| `contract_status.py` | **exit 1** · 19 ids · 19 schemas · 0 orphans · 0 unregistered · **162/183 valid, 21 invalid** |
| `--section 07-09am` | 7/11 valid (4 invalid: scan additional-prop + 3 unregistered shapes) |
| `--section 09-10am` | **NOT ADOPTED** (retired 2026-11-27; evidence in DuckDB `section_findings`, 673 rows, row_hash not persisted) |
| `--section 1-230pm` | 102/102 valid |
| `--section 10-11am` | 34/51 valid (17 `*_phase.json` invalid — producer emits fields the `phase_1011` schema forbids) |
| `--section 11-12am` | 17/17 valid (ladder family) |
| `--section 12-1pm` | 2/2 valid |
| `--section v2-miniend` | **NOT ADOPTED** (registered 2026-12-12; v2 evidence is DuckDB rows + rendered MD, no JSON artifacts) |
| `pytest architecture/tests` | navigation suite green (incl. Logical Components path guard) |

Adopted sections: **1-230pm**, **12-1pm**, **11-12am**, **10-11am** (partial), **07-09am** (partial).
Not adopted: **09-10am** (retired to DuckDB), **v2-miniend** (no JSON artifacts yet).
Uncovered/invalid shapes are listed per section by `contract_status.py` and in `contracts.toml`.

Open work and closed decisions: `architecture/PLAN.md`. Tools: `architecture/contracts/CONTRACT_TOOLS.md`.
