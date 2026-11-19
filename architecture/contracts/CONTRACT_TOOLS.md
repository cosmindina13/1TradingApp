# Artifact contract tools — what they are and how to use them

**Scope:** the evidence artifacts under `TradingTools/miniend/scripts/<section>/`. One registry, one
validator, one writer, one status command. **Status:** tools complete and tested (2026-11-16); section
adoption is deliberately partial — see `architecture/PLAN.md` §B8.

> Two rules that explain everything here:
> **the schema is the contract** (rules live in JSON Schema, never in prose or a skill), and
> **an unknown `schema` id is INVALID** — never "not applicable", never skipped.

---

## 1. The four tools

| Tool | One line | CLI |
|---|---|---|
| `architecture/tools/validate_artifact.py` | validates artifacts against the registry | `--list` · `--section NAME` · `--schema ID FILE` · `FILE...` |
| `architecture/tools/contract_version.py` | reads any version spelling, migrates in memory | `FILE...` |
| `architecture/tools/contract_writer.py` | the ONE write path: atomic, validates before publishing | Python API only |
| `architecture/tools/contract_status.py` | one-screen health: what exists, what is invalid | `[--json]` |

A section may point at **more than one evidence location** (`evidence = [ {dir, glob}, ... ]`), so
`--section 1-230pm` covers `findings/`, `event_data/normalized/` and `event_data/normalized_15s/` in one
command. `evidence_dir` + `glob` remain the first location and behave exactly as before.

Plus two configuration files: `architecture/config/contracts.toml` (section → evidence dir, glob, and
pinned ids) and `architecture/contracts/schemas/*.schema.json` (the registry itself).

### Exit codes (all tools)

| Code | Meaning |
|---|---|
| `0` | clean |
| `1` | artifact(s) failed validation |
| `2` | configuration problem: unknown section, section not adopted, no files matched |

Reading `1` vs `2` matters: **2 is an integration bug, not a data bug.**

---

## 2. Recipes

### Validate a whole section
```bash
python architecture/tools/validate_artifact.py --section 1-230pm     # 102/102 valid (3 evidence locations)
python architecture/tools/validate_artifact.py --section 12-1pm      # 2/2 valid   (ids pinned in contracts.toml)
python architecture/tools/validate_artifact.py --section 07-09am     # exit 2: "not adopted yet" — restructuring in progress (2026-11-18), adoption next session
```

### Validate one file, supplying the id
Needed when the artifact carries no `schema` key (every date-keyed `12-1pm` artifact):
```bash
python architecture/tools/validate_artifact.py   --schema miniend.events/1 TradingTools/miniend/scripts/12-1pm_open/reports/event_1200_events.json
```

### What is registered?
```bash
python architecture/tools/validate_artifact.py --list
# or, with live counts per section:
python architecture/tools/contract_status.py
```

### Health in one screen
```bash
python architecture/tools/contract_status.py
#   registered ids         : 3 (miniend.event_data/, miniend.events/, miniend.moves/)
#   schemas not in registry: 0
#   orphan schema files    : 0
#   sections configured    : 6
#   section 1-230pm        : 17 files, 17 valid, 0 invalid
#   section 12-1pm         : 2 files, 2 valid, 0 invalid
#   row_hash persisted     : yes
```
Exit `1` means something is actually wrong. `--json` gives the same fields for scripting.

### Write an artifact (never hand-roll `json.dump`)
```python
from contract_writer import write_artifact
write_artifact(
    out_path, payload,
    provenance={"source_tool": ..., "tool_version": ..., "config_hash": ..., "derived_at_utc": ...},
    schema_id="miniend.event_data/1",
)
```
It serialises to `<name>.tmp`, validates **there**, and only then `os.replace`s into place. An invalid
artifact therefore never lands: the previous file survives untouched. `validate=False` exists for shapes
that are deliberately unregistered (e.g. `event_data/manifest.json`, which still reuses the
`event_data` id for a different shape — a known violation, see `PLAN.md` §Phase 2.5).

### Read an artifact regardless of its version dialect
```python
from contract_version import load_artifact
payload = load_artifact(path)      # 1, "1", "1.0", "miniend.event_data/1" all -> "1.0"
```
It never rewrites the file; an unmigratable version raises `ValueError` naming it.

### "What changed since the last run?"
```sql
SELECT section_id, tool, session_date, config_hash, row_hash
FROM section_findings ORDER BY session_date, tool;
```
`row_hash` is a content hash of the row **excluding** `derived_at_utc` (and itself), so a genuine content
change moves it and a re-run does not. Same `config_hash` + same `row_hash` = nothing changed.

---

## 3. Adding a new shape (the only workflow that should ever be used)

1. **Pick the artifact** and read it — never write a schema from prose.
2. **Fingerprint**: parse every file of that shape and take the **intersection** of their keys. That
   intersection is `required`; anything less than universal belongs in `properties` only.
3. **Write** `architecture/contracts/schemas/<shape>.schema.json` — draft 2020-12, a `description` on
   every field, `additionalProperties: false` on small stable objects (this is what catches key typos),
   `patternProperties` for date-keyed maps.
4. **Register** one line in `REGISTRY` in `validate_artifact.py`.
5. **Point the section at it** in `architecture/config/contracts.toml` (dir, glob, pinned ids).
6. **Prove it** — the real files must be 100 % valid, and a mutated copy must fail naming the field.
7. **Add the cross-section test** (two shapes must never be interchangeable) if a sibling shape exists.
8. **Register the files** in `architecture/INSTRUCTIONS.md` — `test_instruction_index` will fail otherwise.

Never encode a threshold in a schema. A threshold is a config value with a `config_hash`, not a contract.

---

## 4. Gates

| When | Run | Green means |
|---|---|---|
| after touching a schema | `python architecture/tools/contract_status.py` | 0 invalid, 0 orphans |
| after touching a section | `python architecture/tools/validate_artifact.py --section NAME` | N/N valid, exit 0 |
| repo-wide | `python TradingTools/miniend/scripts/orchestrator/run_all.py --check` | all 6 sections OK (~0.7 s) |
| the tool layer itself | `pytest architecture/tests -q -k "contract or registry or events or moves or orchestration or producers or baseline or section_cli or status"` | all pass |

---

## 5. Pitfalls (learned the hard way — do not relearn them)

1. **`pytest tests` inside a section is a WRITE.** `1-230pm_open/tests` includes CLI tests that rebuild
   evidence. Read-only verification is `run_section.py --check`. Any md5 baseline is stale after pytest.
2. **`import run_section` collides across sections** — Python caches the first module under that name and
   the second section's tests break with `AttributeError`. Load it by path under a unique alias, and give
   test files unique basenames (`test_contract_gate_1200.py`, not `test_contract_gate.py`).
3. **`row_hash` must exclude `derived_at_utc` and `row_hash`.** Including a timestamp makes every re-run
   look like a change; including the hash makes it uncomputable.
4. **Byte compatibility is not a preference.** The writer reproduces the historical producer exactly
   (`indent=2`, `ensure_ascii=True`, trailing newline, `clean()` for NaN/dates). Changing the formatting
   is a data migration across every artifact.
5. **`TradingTools/miniend/**` is git-ignored for `*.json`** and `1-230pm_open/` is untracked entirely, so
   `git status` proves nothing about evidence. Use `architecture/contract_baseline.json` (stable digests)
   or a byte/md5 comparison.
6. **`--section` reads `contracts.toml`.** Adding a section to that file is enough for the CLI; a section
   with `evidence_dir: null` reports "not adopted yet" rather than silently matching zero files.

---

## 6. What these tools do NOT guarantee

A green gate means artifacts are **well-formed and attributable** — not that the numbers are right.
They do not check report coverage, threshold calibration, or whether a rate is meaningful. Schema
conformance is necessary, not sufficient; never let a green gate replace reading the report.
