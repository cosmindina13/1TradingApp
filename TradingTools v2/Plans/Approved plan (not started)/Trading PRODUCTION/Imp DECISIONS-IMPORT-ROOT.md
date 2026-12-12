# DECISION RECORD — the import-root problem

> 2026-12-08 · written after the 2-file copy probe failed
> Status: **decisive for the rest of S1.** Nothing should be bulk-copied until this is read.

---

## The short version

The v2 tree cannot be built by copying files. The copied files are byte-perfect and
**dead on arrival**, because every script in the corpus finds its siblings by counting
`parents[]` up to `scripts/`. Change where a file sits, and every sibling import in it
breaks — silently, at runtime, while `compileall` and every grep gate stay green.

This is not a 2-file problem or a 16-file problem. **It is 110 files**, and it already
affects the 320 files that were copied, verified byte-identical, and reported as clean.

---

## 1. What was found, in order

### 1a. The 2-file probe (the trigger)

Copied two files that exercise path resolution:

| file | sha256 | static check | runtime |
|---|---|---|---|
| `shared/anchors.py` | MATCH | pass | ok |
| `charttools/shell.py` | MATCH | pass | **ModuleNotFoundError: No module named 'core'** |

`shell.py` line 18:

```python
SCRIPTS = Path(__file__).resolve().parents[1]   # expects scripts/
sys.path.insert(0, str(SCRIPTS))
from core import tool_registry                   # line 22
```

From `scripts/charttools/` that climbs to `scripts/` — which holds `core/`.
Copied to `scripts/charttools/` it climbs to `scripts/` — which does not.

### 1b. The blast radius (measured, not estimated)

Files containing a sibling import (`from core|shared|shared_features|charttools|orchestrator|scribe_v1 import ...`):

| package | files | package | files |
|---|---:|---|---:|
| `07-09am_open` | 25 | `shared_features` | 5 |
| `09-10am_open` | 24 | `charttools` | 6 |
| `10-11am_open` | 13 | `1-230pm_open` | 4 |
| `11-12am_open` | 7 | `core` | 1 |
| `12-1pm_open` | 5 | `shared` | 14 |

**110 files total.** The `core/` package itself is 5 modules (`store.py`, `parity.py`,
`flatten.py`, `tool_registry.py`, `__init__.py`) and is imported by 23 files.

### 1c. The damaging part: the already-copied sections are broken

The 6 window packages were copied earlier and verified **320 files, all sha256 MATCH**.
That verification was true and misleading. Running one:

```
$ cd "TradingTools v2/scripts/sections/07-09am_open"
$ python -c "sys.path.insert(0, ...parents[2]); from shared import population"
inserted root: E:\1TradingApp\TradingTools v2\scripts\sections
has shared/? False
IMPORT FAILS: ModuleNotFoundError No module named 'shared'
```

`build_0700_payload.py:36` does `sys.path.insert(0, parents[2])`, which lands on
`scripts/sections/` in v2 and `scripts/` in v1. One line, same text, different tree.

It also reaches for a package the plan does not mention:

```python
from _shared.payload_core import DB, PAYLOAD_WARN_KB, ...   # line 44
```

`scripts/_shared/` exists (`__init__.py`, `payload_core.py`). `scripts/_shared/` does not.
**The plan's tree has no `_shared/` node at all.**

### 1d. And the dead `CSV_DIR` was the same disease

The 4 scripts whose `dirname(dirname(dirname()))` climb landed on `TradingTools v2`
instead of `TradingTools` were the same class of error, found by a different route.
That one is fixed (commit `7b1b40b`). This one is systemic: it is how the whole corpus
locates itself.

---

## 2. Why the check that passed was the wrong check

| check | what it proves | why it missed this |
|---|---|---|
| `compileall` | syntax is valid | imports are not resolved at compile time |
| sha256 compare | bytes are identical | identical bytes in a new place behave differently |
| absolute-literal grep | no path spelling outside `_paths.py` | the paths are built from `parents[]`, not literals |
| doubled-segment canary | no `miniend/miniend` | this bug picks the wrong parent, it does not double |
| **import test** | **the module actually loads** | **nobody ran one** |

The general lesson, stated once so it does not have to be relearned:
**an artifact that is copied correctly is not an artifact that runs.**

---

## 3. The two options, and why one is safer

### Option A — SHIM (CHOSEN)

Keep the plan's target tree. Add a bootstrap that makes the sibling packages importable
from the new location, and repoint the `parents[]` climbs through `_paths.py`.

**How it would work**

1. `scripts/` gains the sibling packages the imports need: `shared/`, `shared_features/`,
   `charttools/`, `core/`, `_shared/` — all direct children of `scripts/`.
2. One bootstrap module, imported first by every entry point, inserts the `scripts/` root
   onto `sys.path` **once** instead of each file counting its own hops.
3. The 110 `parents[n]` lines are replaced by that bootstrap import, or by
   `from _paths import TOOLING_ROOT`.

**Why this is the safer option**

- **It does not depend on a node the plan lacks.** Option B requires `core/` to exist under
  `scripts/`; the plan does not list it. Option A adds what is *actually imported*, which
  is knowable by measurement (`grep`), not by trusting the tree spec.
- **It is discoverable and permanent.** After the shim, a future move changes one bootstrap
  line, not 110 files.
- **It makes the failure loud.** A missing sibling becomes an ImportError at a single
  known place, instead of `glob()` returning empty somewhere deep.
- **It is testable.** One test can assert every sibling package imports from its new home —
  the check that was missing all along.

**What it costs**

- It **edits vendored code** (the 110 `parents[]` lines). The plan's G4 gate checks
  "6 window packages child-for-child = `04_verbatim-packages.tsv`" — that gate must be
  renegotiated to mean *content-preserved with import-root edits declared*, or the sections
  must be excluded from it. **This is the real cost: a documented gate change.**
- It contradicts the word "VERBATIM" used in S1 section 2 for `sections/`.

### Option B — PRESERVE THE `scripts/` SHAPE (rejected as primary)

Place the copied packages so `parents[n]` still lands on a directory that holds `core/`,
`shared/`, `shared_features/`, `charttools/`, `_shared/` as siblings — i.e. reproduce the
`scripts/` container shape inside `scripts/`.

**Why it is less safe**

- **It needs nodes the plan does not have.** `core/` and `_shared/` are not in S1 section 2.
  Option B therefore requires the same plan amendment as A — but *implicitly*, by
  reproducing a container shape rather than declaring the dependencies.
- **It silently depends on a shape, not a contract.** Nothing would state that `core/` must
  be a sibling. The next person to reorganise the tree breaks all 110 files again with no
  warning — exactly how this happened the first time.
- **It preserves a layout (`scripts/`) that the project is deliberately leaving behind.**
  The v2 tree is a rename of the concept, not a copy of the container.

**What Option B gets right, and should be kept**

Its instinct — *do not edit vendored code* — is correct and is why it was a serious
candidate. It is rejected only because it preserves the coupling instead of removing it.

### Decision: **Option A**, with one borrowing from B

Adopt the shim. **But do not let it become a licence to edit freely**: every vendored
package gets an `IMPORT-ROOT.md` noting the exact lines changed and why, so the edits stay
auditable and G4 can be re-scoped honestly rather than quietly waived.

---

## 4. What must happen before any more files are copied

1. **Revert-or-fix the 320 already-copied window files.** They are byte-perfect and they do
   not import. Either apply the shim to them, or mark them explicitly as "copied, not yet
   wired" so no gate counts them as done.
2. **Amend the plan tree** to include `core/` and `_shared/` (measured dependencies, not
   guesses) — or state explicitly that they stay in v1 and are imported from there.
3. **Renegotiate G4** for the verbatim gate, in writing, before it is run.
4. **Add the missing test**: assert each sibling package imports from the new location.
   This is the check that would have caught all of it.
5. **Then** bulk-copy, in packages, verifying by **import**, not by sha256.

---

## 5. The one-line lesson

Every gate run so far measured whether files were *in the right place*.
None measured whether they *worked there*. The probe cost two files and found that
320 of them do not.
