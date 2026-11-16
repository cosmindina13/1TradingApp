# STATUS — artifact contract layer

**2026-11-16 · verified, not assumed.**

| Gate | Result |
|---|---|
| `contract_status.py` | **exit 0** · 10 ids · 10 schemas · 0 orphans · 0 unregistered · **349/349 valid** |
| `--section 10-11am` | 51/51 (event_data 17 + phase 17 + start_of_hour 17, of 60 files; `start_of_hour_all.json` deliberately uncovered) |
| `--section 11-12am` | 17/17 (ladder family of 22) |
| `--section 09-10am` | 177/177 (envelope + outcomes + 15s overlay) |
| `--section 1-230pm` | 102/102 (findings + normalized + 15s overlay) |
| `--section 12-1pm` | 2/2 |
| `orchestrator/run_all.py --check` | 6/6 sections OK |
| `pytest architecture/tests` | all pass, 0 failed |
| `core.parity --all` / `--check-idempotent` | 34/34 · 0 new rows |

Adopted sections: **1-230pm**, **12-1pm**, **09-10am**, **11-12am**, **10-11am**.
Not adopted: **07-09am** (the last one). Uncovered shapes are listed per section in `contracts.toml`.

Open work and closed decisions: `architecture/PLAN.md`. Tools: `architecture/contracts/CONTRACT_TOOLS.md`.
