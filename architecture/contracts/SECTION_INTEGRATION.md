# Section integration template — one section at a time

**Purpose:** add schema validation to `TradingTools/miniend/scripts` **one section per unit of work**,
so no change touches more than one section. Derived from the working pilot at
`architecture/contracts/schemas/event_data.schema.json` + `architecture/tools/validate_artifact.py`
(verified 2026-11-16 against the 17 real 1-230pm artifacts: 17/17 valid, 7/8 injected defects caught).

**Where it lives (root, not inside the sections):**

```
architecture/contracts/schemas/<shape>.schema.json   <- the registry (tracked; NOT git-ignored)
architecture/tools/validate_artifact.py              <- one validator for every section
architecture/contracts/SECTION_INTEGRATION.md         <- this file
pytest (pyproject.toml testpaths=architecture/tests)  <- the gate already exists
```

Nothing is added under `TradingTools/miniend/`. Nothing is added to `.gitignore`. The schema is
outside `TradingTools/miniend/**` so `gitignore:53` cannot swallow it.

---

## 0. Is this section ready? (score it, don't guess)

| Section | distinct shapes | `--check` exists | tests | verdict |
|---|---|---|---|---|
| `1-230pm_open` | 1 | yes (`run_section.py:261`) | 1 | **DONE — pilot, 17/17 valid** |
| `12-1pm_open` | 1 | yes, strictest (`:170-228`) | 1 | next (its rules convert almost 1:1) |
| `09-10am_open` | 7 (1 findings shape + 5 event_data) | yes (`:253`) | 5 | third |
| `11-12am_open` | 5 | yes (`:194`) | 2 | later |
| `07-09am_open` | 9 | yes (`:220`) | 2 | **IN PROGRESS — restructuring 2026-11-18** (report set being consolidated; evidence registration is the next session's task, not part of the report sweep) |
| `10-11am_open` | 10 | yes (`:149`) | 5 | later — `schema_version` is `"1.0"` in some files, `1` in others |

**Rule: integrate only sections that are actively being worked on.** Six half-adopted schemas is
worse than two real ones.

---

## 1. Fingerprint the shapes (read, never assume)

```bash
cd TradingTools/miniend/scripts
python -c "import json,glob,sys; [print(f, sorted(json.load(open(f)))) for f in sorted(glob.glob('<SECTION>/findings/*.json'))]"
```
Group by key-set. If a section has >2 shapes, **stop** — either pick the dominant shape and mark the
rest `unvalidated` in the schema's `description`, or skip the section. Never invent one schema for
nine shapes.

## 2. Derive the schema from the data, not from prose

Required fields = the **intersection** of keys across that shape's real files (the pilot used
`set.intersection` over 17 files → 19 common keys). Then add what the data cannot tell you:

- `const` for invariants: `time_basis: "UTC"`, `instrument: "NQ"`, `half_open: true`
- `pattern` for formats: `^\d{4}-\d{2}-\d{2}$`, `Z`-suffixed timestamps, `^[0-9a-f]{8,64}$` for hashes
- `additionalProperties: false` on **small stable objects** only (`provenance`, `window`) — this is
  what catches a key typo (`sourceTool`), and it is the single highest-value rule in the pilot
- `additionalProperties: true` at the top level, so a new field never breaks an old artifact
- `description` on every field (this is what replaces prose for the agents — `docs/SCHEMA.md` is generated from it)

Do **not** encode thresholds as schema constraints. A threshold is a config value with a provenance
hash, not a contract.

## 3. Rules JSON Schema cannot express → semantic pass

`count <= denominator`, `observed_bars <= expected_bars`, `excluded_minutes ⊆ window`. These live in
`semantic_errors()` in the validator and are what make the gate honest about *rate* claims.
(Pilot receipts: `count 90 > denominator 85` caught, `observed_bars 85 > 90` caught.)

## 4. Register the identifier

One line in `REGISTRY` in `validate_artifact.py`:

```python
REGISTRY = {"miniend.event_data/": "event_data.schema.json",
            "miniend.events/":     "events.schema.json"}   # <- new section's shape
```
The artifact's own `schema`/`schema_version` key selects the file. Unknown identifier = INVALID,
never "skipped" (a silent skip is how a gate rots).

## 5. Gate sequence

```bash
# a) every real artifact must pass — no exceptions, no --force
python architecture/tools/validate_artifact.py --section 1-230pm     # expect N/N valid

# b) mutation test: inject the 8 canonical defects, expect >=7 caught
#    (a defect NOT caught must be named in the schema description as known-open)

# c) the section's own gate must still be green
cd TradingTools/miniend/scripts/<SECTION> && python run_section.py --check   # exit 0

# d) repo tests
cd E:/1TradingApp && pytest -q
```

## 6. Wire it into `--check` (the only edit inside a section)

```python
# at the end of check_consistency(), after the existing assertions
import sys; sys.path.insert(0, str(HERE.parents[2]))
from architecture.tools.validate_artifact import validate_file
for path in sorted((HERE / "findings").glob("*_event_data.json")):
    problems += [f"{path.name}: {e}" for e in validate_file(path)]
```
That is ~4 lines and it does not touch a detector, a threshold, or a rendered report.

## 7. Provenance parity (optional, Phase 3 — needs the DB)

File `provenance.{source_tool,tool_version,config_hash,derived_at_utc}` must equal the
`section_findings` row for the same `(section_id, tool, session_date)`. Same four names, one
vocabulary. A parity test here is what stops file and DB drifting apart.

## 8. Point the agents at it (once, not per section)

Add to `.hermes.md` **and** `AGENTS.md` (Hermes cannot read the latter, DSH reads only the latter):

> Evidence artifacts validate against `architecture/contracts/schemas/` via
> `python architecture/tools/validate_artifact.py`. `--check` runs it. Unknown schema id = invalid.

No third copy of the rules, no `.dsh/skills` fork.

---

## Definition of done (per section)

- [ ] one schema file, `description` on every field, derived from the intersection of real files
- [ ] `--section <name>` → **N/N valid** on every real artifact
- [ ] mutation study ≥7/8, with any miss named in the schema
- [ ] `<SECTION>/run_section.py --check` exit 0, and exit 2 after injecting one defect
- [ ] `pytest -q` green
- [ ] schema tracked by git (`git check-ignore -v` returns nothing)
- [ ] no detector, threshold, or frozen scanner file edited

## Rollback

Everything is additive: delete the schema entry from `REGISTRY`, delete the file, remove the 4 lines
from `--check`. No artifact is rewritten, no evidence file is migrated, no scanner is touched.
