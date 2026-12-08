# SCRIBE FRAGMENT PATCH — S2 N1 alignment (implemented 2026-12-08)

**Status: PATCHED + verified.** `scribe_v1/scribe_pro.py` no longer patches the session doc
in place. It writes append-only fragment files under `journal/<date>/`. Backup of the pre-patch
file: `scribe_v1/scribe_pro.py.bak-pre-fragment` (and the older `scribe_pro.py.bak-pre-timekey`).

**No new template required.** This change is *write-model only* — the block text stays the same
template; only the destination moves. S2's renderer will consume these fragments unchanged.

---

## What changed (5 edits, one file)

| # | Change | Why |
|---|---|---|
| 1 | Added `fragment_dir(session)`, `fragment_path(session,kind,stamp)`, `fragment_directive(session)` | One shared rule for where fragments go: `session.parent/journal/<date>/` |
| 2 | `raw_brief()` STEP-3 → "write ONE new fragment file", not "patch {session}" | Predictions are fragments, not live edits |
| 3 | `brief()` STEP-3 → fragment by kind (observation/prediction/trade/lesson) | Inbox notes are fragments |
| 4 | `auto_grid()` dedupe reads session doc **AND** all `journal/<date>/*.md` | Fragments are the live write; re-runs must see them or double-file |
| 5 | Staging (`.scribe_state.json`, `.auto_grid_new_trades.csv`, `.auto_grid_inbox.md`) → `session.parent/.scribe/` | LIMITATIONS §3 — never beside the module, never in a day container |

`STATE` (module-level `.scribe_state.json`) is no longer written by `auto_grid()`; per-session
state now lives in `<session>/.scribe/.scribe_state.json`.

---

## Verification performed (actual output)

```
py_compile scribe_pro.py                         → COMPILE OK
fragment_dir(session)                            → ...testing_trading-11_26/journal/2026-11-26
fragment_path(...,'observation','06:48')         → .../0648_observation.md
raw_brief() STEP-3                               → "write ONE new fragment file under …"
brief()  STEP-3                                  → "write ONE new fragment file under …"
duplicated "STEP 3 (1 call) — STEP"              → False
'{{PROMPT}}' un-interpolated present             → False
--auto-grid --dry-run (real 11_26)               → "no NEW trades … (all 6 rows already filed)"  ✅ no-op works
scratch test: 1 fragment claims trade@06:57:18,
  grid has that row + a new 09:19:02 row         → "1 new trade(s) …: 2@11/26/2026 09:19:02"      ✅ dedupe reads fragments
staged dir created at <session>/.scribe/         → True                                            ✅ dotfiles relocated
```

**Layers verified:** bytes (compile + generated brief text), logic (scratch dedupe test), no DB/network needed.

---

## What this does NOT change (deliberately)

- The 8-section template / render order → **S2's job**, untouched here.
- The 6 LIMITATIONS items §1,§2,§4,§5,§6 → **owned by S5/S3 production scripts**, untouched
  (user decision: plan scripts address them; scribe need not).
- `.bak-pre-*` backups → no longer produced (fragments are new files; nothing to back up).
  Existing `.bak-pre-*` in 11_26 are historical and die on archive.
- Bonsai's `-t file,terminal` → unchanged; POST-SESSION fragments need no tape query, so it
  mostly writes one file. Left as-is to avoid re-testing the server path tonight.

---

## The one remaining integration step (later, at S2 time)

`scribe` writes fragments; **nothing renders them into the day file yet.** That renderer is S2's
N1/N12 build (step 8 of the gate order). Until it lands, fragments accumulate as files and the
day file simply does not get the new blocks. That is the *intended* intermediate state — it is
strictly safer than today's silent in-place overwrite.

**Deadline:** scribe must produce fragments (done) **before** S2's day file is declared canonical
(step 8). Since this patch is already in, that deadline is met with slack.

---

## The user's Part-1 change (still open, needs your call)

You proposed: *"me save CSV → me run scripts → main model gets the formatted trades."*

That is a **second, separate** change: move the `trade` formatting out of Bonsai into the script.
It is NOT done here (this patch only re-routes the write). Doing it means `auto_grid()` writes the
formatted Markdown `trade` fragment itself in Python and Bonsai is invoked only for observation/
prediction/lesson prose. That is a ~40-line addition and aligns with S5 D3 + S2 ("trades: script").
**Recommend doing it as its own small change before S5 tooling-extract**, since it sets the boundary.
