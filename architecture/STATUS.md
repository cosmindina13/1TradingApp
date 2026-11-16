# STATUS — artifact contract layer

**2026-11-16 · verified, not assumed.**

| Gate | Result |
|---|---|
| `contract_status.py` | exit 0 · 3 ids · 3 schemas · 0 orphans · 19/19 valid · `row_hash persisted: yes` |
| `validate_artifact.py --section 1-230pm` | 17/17 valid |
| `validate_artifact.py --section 12-1pm` | 2/2 valid |
| `orchestrator/run_all.py --check` | 6/6 sections OK |
| tool + contract tests | all pass (only the 2 pre-existing navigation failures excluded) |
| `core.parity --all` / `--check-idempotent` | 34/34 · 0 new rows |

Adopted sections: **1-230pm** (schema + gate + write path + content baseline) · **12-1pm** (2 shapes + gate).
Not adopted: `07-09am`, `09-10am`, `10-11am`, `11-12am` — `--section` reports "not adopted yet".

Open work and closed decisions: `architecture/PLAN.md`. Tools: `architecture/contracts/CONTRACT_TOOLS.md`.
