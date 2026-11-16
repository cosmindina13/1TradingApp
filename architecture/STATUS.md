# STATUS — artifact contract layer

**2026-11-16 · verified, not assumed.**

| Gate | Result |
|---|---|
| `contract_status.py` | **exit 0** · 6 ids · 6 schemas · 0 orphans · 0 unregistered · **176/176 valid** |
| `validate_artifact.py --section 09-10am` | **157/157 valid** (140 envelope + 17 outcomes) |
| `validate_artifact.py --section 1-230pm` | **17/17 valid** |
| `validate_artifact.py --section 12-1pm` | **2/2 valid** |
| `orchestrator/run_all.py --check` | **6/6 sections OK** |
| `pytest architecture/tests` | **120 passed, 0 failed** |
| `core.parity --all` / `--check-idempotent` | 34/34 · 0 new rows |

Adopted: **1-230pm** (schema + gate + write path + content baseline) · **12-1pm** (2 shapes + gate) ·
**09-10am** (2 shapes + gate; the 2 `findings/*.json` files are not covered).
Not adopted: `07-09am`, `10-11am`, `11-12am` — `--section` reports "not adopted yet".

Open work and closed decisions: `architecture/PLAN.md`. Tools: `architecture/contracts/CONTRACT_TOOLS.md`.
