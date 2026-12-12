# Scribe v1 — known limitations (deferred to v2 trading section)

These were **identified, not patched**. The v2 trading section's scripts are the
intended owner; do not add half-measures here. Listed so they are not lost.

## 1. Date filter is prose, not enforced in Python
`auto_grid()` stages rows by **trade number** only. The brief tells Bonsai
"only file rows whose Entry time date matches the session", but if a CSV mixes
dates, enforcement depends on the model. v2 should parse `Entry time` in Python
and hold mismatched rows with `HELD: date mismatch`.

## 2. Dedupe key is the trade number
If a future export **renumbers** trades (e.g. fresh `1,2` per file), the dedupe
would treat them as new and file duplicates. v2 should key on the
`(Entry time, Entry price)` tuple instead of `Trade number`.

## 3. State and staging files live beside the module
`.scribe_state.json`, `.auto_grid_inbox.md`, and staged `.auto_grid_new_trades.csv`
are hidden dotfiles in this folder. They must not be copied into a new session
template with the visible files. v2 should relocate them to scratch or `.scribe/`.

## 4. No DB integration
Trades are documented in the session Markdown only. Import into `perf.db` stays
the governed pipeline (`migrate_index_md.py --commit`), deliberately out of
Bonsai's trust tier. v2 may connect the report check to that pipeline.

## 5. Model-level quoting
The 3-tool-call budget and "one-line finish" are prompt constraints, not
enforced by the harness. Observed compliance has been good, but a 27B can drift;
the verification ladder in README.md is the backstop. v2 should enforce via the
harness (`-t` surface / wrapper) if possible.

## 6. Review cadence is manual
`--count N` is passed by the caller; the script does not track cumulative handoffs
across dispatches (`.scribe_state.json` stores `count` but does not auto-increment
it). v2 should derive `N` from the session file itself (count of filed blocks).

---

**v1 verdict:** safe for current use — every guarantee that matters (dedupe,
no future bars, one-file write, no-op on repeat) is enforced in Python. The six
items above are hardening, not blockers.
