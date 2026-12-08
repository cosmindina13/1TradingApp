# 2-FILE COPY PROBE — FAILED, and that is the point (2026-12-08)

Owner instruction: copy 2 files first, verify they fit, before adding hundreds.

## What was probed

Two files chosen specifically because they exercise path resolution — the thing that
just shipped broken:

    scripts/shared/anchors.py      -> tooling/shared/anchors.py       sha256 1b4587dcf46cc4be  MATCH
    scripts/charttools/shell.py    -> tooling/charttools/shell.py     sha256 875d4beaba8c0f70  MATCH

Both copies are byte-identical. **Copying is not the problem. Placement is.**

## The failure

`charttools/shell.py` line 18:

    SCRIPTS = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(SCRIPTS))
    from core import tool_registry      # line 22, "needs the sys.path insert above"

From `scripts/charttools/` that climbs to `scripts/`, where `core/` lives. Copied to
`tooling/charttools/` it climbs to `tooling/`, where there is no `core/`. Observed:

    parents[1] -> E:\1TradingApp\TradingTools v2\tooling
    core/ there? -> False
    IMPORT FAILS: ModuleNotFoundError No module named 'core'

**This is silent-breaking on import, not on syntax.** `compileall` passes. The file would
ship and fail the first time anything ran it.

## Scope — measured, not guessed

    shared           5 of 38 .py files do sibling imports (from core/shared/charttools/...)
    shared_features  5 of 21 .py files do sibling imports
    charttools       6 of 19 .py files do sibling imports
    ------------------------------------------------------------------
    16 files total depend on the scripts/ tree level existing as a parent

## Why this matters for the plan

S1_FINAL section 2 says `tooling/shared` = "41 files from scripts/shared/", `charttools` =
"76 files from scripts/charttools/" — it specifies the file COUNT but says nothing about
the **import root**. A verbatim copy changes the import root from `scripts/` to `tooling/`,
which breaks 16 files across the three packages.

So "VERBATIM" as written in the plan is not achievable by a plain `cp -r`. Two options:

1. **Add a shim**: give each package a `_bootstrap.py` (or a `.pth`/`sitecustomize` in the
   v2 tree) that inserts the v2 `tooling/` root, and rewrite the 16 `parents[n]` lines to
   import from `_paths.py`. This is an EDIT to vendored code — the plan's G4 gate checks
   "6 window packages child-for-child = 04_verbatim-packages.tsv", so edits would need that
   gate's meaning clarified for these three packages.
2. **Copy the whole `scripts/` shape**: place `tooling/` such that `parents[1]` still lands
   on a dir containing `core/`, `shared/`, `shared_features/`, `charttools/` as siblings.
   That means the three packages must remain SIBLINGS under one parent, and `core/` must be
   present there too. The plan's section 2 tree does have them as siblings under `tooling/`
   — but `core/` is not in the plan's `tooling/` listing.

Option 2 is closer to the plan's shape but needs `core/` accounted for (the plan does not
list it under `tooling/`). **This is an owner decision, not a coordinator one.**

## Consequence

**Do not bulk-copy the 194 files.** The probe proved a plain copy produces a tree that
imports nothing. The copy must be preceded by a decision on the import-root problem, or the
v2 tree will fill with 194 files that all fail at runtime while every static check stays
green — the same class of defect as the dead `CSV_DIR`, at 12x the scale.
