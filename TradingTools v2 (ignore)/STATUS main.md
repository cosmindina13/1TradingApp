# STATUS — Root Project Manifest and Venv Bootstrap

**Last updated:** 2026-09-18 (UTC)  
**Workspace:** `E:/1TradingApp`  
**Runtime:** Python 3.11.15 in `E:/1TradingApp/.venv`

## Current Step

Phase 0 of the sectional restructure is complete:

- created the root `pyproject.toml`;
- bootstrapped `pip` and `setuptools` into the existing project virtual environment;
- validated the manifest by parsing it and building a wheel;
- removed temporary build artifacts;
- paused before moving or wrapping application code.

No application source, data, Streamlit configuration, or skill files were changed.

## Files and Environment Modified

| Item | State |
|---|---|
| `PLAN.md` | Existing architecture plan; being kept current |
| `pyproject.toml` | New root project manifest |
| `.venv/` | Added `pip 24.0` and `setuptools 79.0.1` |
| Application source/data | Untouched |

## Verified Success

### Root TOML

`E:/1TradingApp/pyproject.toml` was created and validated.

Checks passed:

- Python 3.11 parsed the TOML successfully.
- Project metadata resolved as `tradingtools@0.1.0`.
- Python constraint resolved as `>=3.11,<3.12`.
- Six runtime dependencies were declared.
- Optional `dev` group was declared.
- Setuptools accepted the manifest.
- `uv build` successfully produced:
  - `tradingtools-0.1.0-py3-none-any.whl`
- Temporary `build/` and `tradingtools.egg-info/` directories were removed.

The wheel is a validation artifact in the system temporary directory, not a project deliverable.

### Virtual Environment

Before bootstrap:

- project Python existed and worked;
- `ensurepip` was available;
- `pip` was missing;
- `setuptools` was missing;
- isolated wheel builds could not run.

Bootstrap command used:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -m ensurepip --upgrade
```

Result:

- `pip 24.0` installed successfully;
- `setuptools 79.0.1` installed successfully;
- `python -m pip` works;
- `pip3.exe` and `pip3.11.exe` shims work;
- no `pip.exe` shim was created on this Windows venv;
- a no-build-isolation wheel build now succeeds.

Canonical venv invocation for this project:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -m pip <command>
```

Do not rely on `pip.exe` or bare `pip` in documentation.

## Open Issue: Existing Venv Dependency Drift

`python -m pip check` currently exits with code 1 because the already-installed `huggingface-hub 1.30.0` is missing:

- `httpx`
- `pyyaml`
- `tqdm`

This predates the manifest/bootstrap and is not caused by `pyproject.toml`. The wheel build still succeeds because its build path does not require those packages.

Recommended repair, after deciding whether `huggingface-hub` remains part of the canonical project environment:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" -m pip install --dry-run httpx PyYAML tqdm
"E:/1TradingApp/.venv/Scripts/python.exe" -m pip install httpx PyYAML tqdm
"E:/1TradingApp/.venv/Scripts/python.exe" -m pip check
```

Do not install the repair packages blindly until ownership is decided: if Hugging Face tooling is only an occasional model-management utility, it may belong in a separate utility environment rather than the live trading environment.

## TOML Recommendations

1. **Keep `pyproject.toml` at the project root.** It is the correct canonical location.
2. **Keep `TradingTools/.streamlit/config.toml` where it is.** It is application-specific Streamlit configuration, not a replacement for the project manifest.
3. **Treat the current manifest as phase 0.** `[tool.setuptools].packages = []` intentionally prevents accidental publication of today’s fragmented directories.
4. **Do not add `[project.scripts]` yet.** Add stable CLI entry points only after the first package boundary and compatibility wrapper exist.
5. **Choose one dependency manager.** Recommended direction: use `uv` for the lockfile and reproducible sync, while retaining `python -m pip` as the venv-compatible fallback.
6. **Create `uv.lock` after dependency ownership is settled.** Do not lock a manifest that still omits known runtime tools or includes dependencies that no longer belong.
7. **Replace or retire `TradingTools/requirements.txt` later.** It currently duplicates part of the manifest and incorrectly lists the built-in `sqlite3` module as a dependency.
8. **Install `pytest` and Ruff only when the first test/lint phase starts.** They are declared under `dev` but are not currently installed in the live venv.
9. **Do not upgrade pip immediately.** Pip 24.0 works; the available 26.2.1 upgrade is optional and should be tested separately.

## Venv Recommendations

1. Always invoke the project interpreter by absolute path in commands and documentation.
2. Prefer `python -m pip` over console-shim names because this venv has `pip3.exe` but no `pip.exe`.
3. Avoid unbounded dependency installs into the live trading/vision environment.
4. Consider a separate development or model-management environment if Hugging Face tooling is not required by the trading application itself.
5. Once the package layout exists, verify it from a clean temporary environment rather than relying only on the already-populated `.venv`.

## Next Decision

Choose one:

1. **Repair the existing venv and lock it with `uv`** — recommended if `.venv` is the canonical live environment.
2. **Create a clean replacement venv from `pyproject.toml`** — safer for proving reproducibility, but temporarily disrupts the current environment.
3. **Leave dependency repair for the first migrated package section** — lowest immediate churn, but `pip check` remains red.

## Next Steps

1. Decide the dependency-manager and venv strategy above.
2. Resolve ownership of `huggingface-hub` and its missing dependencies.
3. Update `pyproject.toml` if additional canonical runtime dependencies are confirmed.
4. Generate the lockfile.
5. Select the first application section to migrate behind a compatibility boundary.

## Completion Criterion for This Phase

- [x] Root `pyproject.toml` exists.
- [x] TOML parses under Python 3.11.
- [x] Wheel builds successfully.
- [x] Pip is installed in the project venv.
- [x] Setuptools is installed in the project venv.
- [x] Temporary build artifacts are removed.
- [ ] Existing venv dependency drift is resolved.
- [ ] Lockfile strategy is selected.
- [ ] First application section is selected.

The shiny manifest is real, the venv can now build, and the raccoon has swept the egg-info crumbs out of the den. 🦝✨
