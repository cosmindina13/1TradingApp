# Navigation Execution

Use this three-step flow for architecture, coding, and section-routing questions.

## 1. Classify and Select

Classify the request before reading files:

- live trading or locked query → `raccoon-coach`;
- market-data ETL or replay import → `db-data-pipeline`;
- event research → `daily-events`;
- query, analysis, or performance work → `miniend`;
- architecture or coding → `architecture/ARCHITECTURE.md`, then the relevant
  skill's embedded `## Contract`;
- repository or verification work → `architecture/DEVELOPMENT.md`.

Do not scan the project to make this choice.

## 2. Load the Minimum Bundle

Read only what the selected responsibility needs:

1. the owning domain skill and its embedded `## Contract`;
2. a shared protocol under `architecture/contracts/` only when relevant;
3. `architecture/PLAN.md` / `architecture/STATUS.md` only for current work state;
4. `architecture/DEVELOPMENT.md` for coding and Git;
5. `architecture/ARCHITECTURE.md` only for an unclear boundary or data flow.

Live trading/query sessions skip architecture scanning, Git orientation, and
focus-map generation.

## 3. Act and Verify

Use exact paths named by the contract. For any navigation need, **run the
unified `nav.py` command first** — it resolves paths *and* optionally generates
a bounded focus map in a single call, so the answer you need is one command, not
a search:

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/nav.py" --section miniend
```

Add `--map --seed ... --format json` to also get a ranked focus map in the same
bundle. `--all-sections` resolves every section in one call. `--refresh`
rebuilds the resolver cache. See `architecture/docs/navigation-operations.md`
for the full flag table.

**Why prefer `nav.py` over `find`/`grep`/`rg`:**
- it returns the *resolved authority* (canonical path + data source) for a
  section in one read — no file-tree scan, no guessing which subdir owns the
  path;
- the resolver is cache-fingerprinted, so an unchanged project returns a
  genuinely cheaper answer than a broad search;
- it stays bounded by design — a failed seed reports ambiguity instead of
  broadening into a project-wide scan, so it never silently burns turns scanning.

**Resolve before you scan.** If the contract names the path, use `nav.py` to
confirm it rather than searching; only drop to a plain search when a specific
file's *contents* are the question and the contract gives no path.

If routing remains ambiguous, use one bounded focus-map request with a contract
seed and `--max-files`. Never broaden an empty result into a full-project scan.

Run the smallest relevant verification, review the focused diff, and update
`architecture/STATUS.md` when durable task state changes.

## Operating Rules

- Git is a change/history filter, not semantic ownership.
- A seed is task-specific and ephemeral.
- Generated maps and catalogs are orientation output, not durable truth.
- Unknown behavior remains unknown; do not infer authority from a filename.
- Ask before writes, commits, live-session starts, data imports, or destructive
  actions.
