> **Path note (2026-11-28):** this document predates the folder swap. `charttools-prototype/`
> is now `charttools/` (the official tool), and the former `charttools/` is `charttools-old/`.
> Paths below are historical and were NOT rewritten, so the record stays honest.

# PLAN_MODULAR.md — the restructure of the restructure (B3)

**Created 2026-11-28.** Supersedes the B3 row in `PLAN_restructure.md`.
Every number here was measured, not estimated. Re-measure before acting if the file has moved.

---

## 1. Why this plan exists

`PLAN_restructure.md` treated B3 as "file split, medium risk". That understated it. Measured:

| block | lines | share | what it is |
|---|---|---|---|
| 77 top-level declarations | 800 | 44% | functions and consts — already small (largest is `buildPane` at 102) |
| **ONE `try {}` block** | **954** | **53%** | statement code: 145 `const`, 84 `if`, 18 `for`, 27 nested fns — all sharing one scope |
| glue | 56 | 3% | hook registrations |
| **total JS** | **1,810** | | inside `pages/spike_chart.html` (2,046 lines) |

B2 split `buildPane` (102 lines) and `drawBands`/`drawMarkers` out. That made the biggest
*function* small. It did **not** make the file modular: 53% of the code is still one unnamed
scope, and every feature we add still lands inside it.

**Consequence:** without B3, adding the next tool reproduces the original problem exactly.

---

## 2. The target

One ES module per feature. The page keeps only: the importmap, `<div>`s, and a bootstrap that
builds `CTX` and calls each module's `init`.

```
pages/spike_chart.html      ~60 lines: importmap, markup, CTX assembly, init calls
chart/palette.js             BAND_COLOR, KIND_COLOR, FAMILY_SHAPE, TXT, ACCENT
chart/core/data.js           payload, idxOf, timeAt, MIN, hhmm, parseHHMM, X0, X1, N, GRID
chart/core/state.js          charts, SECTION_LOOKUPS, BAND_LOOKUP, LEG_EVENTS, series
chart/layers/bands.js        drawBands            (already extracted — just moves)
chart/layers/markers.js      drawMarkers          (already extracted — just moves)
chart/layers/legs.js         drawLegEvents, wireLegHover, showLegBox, hideLegBox
chart/layers/vline-sync.js   VerticalLine timeChanged wiring   (from the try block)
chart/layers/remove.js       remove line                     (from the try block)
chart/panes/build.js         buildPane, buildRatioPane
chart/panes/add.js           addPane / section insert        (from the try block)
chart/panes/wiring.js        per-pane interactions            (from the try block)
chart/core/sync-x.js         shared-x propagation             (from the try block)
chart/core/hooks.js          test hooks                        (from the try block)
chart/tips.js                tipContent, bandTipRows, ratioTipContent
chart/features/toolbar.js    toolbar line picker               (from the try block)
chart/features/templates.js  template load + save-as-template  (from the try block)
chart/features/menu.js       header menu + day checkboxes      (from the try block)
chart/features/save.js       save: file + Blob fallback        (from the try block)
```

---

## 3. The coupling pattern — destructure, do NOT prefix

**Corrected 2026-11-28 after slice 1.** The first draft said "replace every bare outer name with
`CTX.name`". That is a rewrite of the whole body and it is unnecessary.

A slice inside the `try {}` reads 9–61 outer names, but they are almost all `const` bindings or
functions — not reassigned `let` scalars. So the module destructures them ONCE at the top and the
moved body stays **byte-identical**:

```js
export function initSave(CTX) {
  const { payload, stateObject, log, scheduleState } = CTX;

  <body moved verbatim>
  return { save, fileName };
}
```

Measured on slice 1 (`features/save.js`): the automated dependency scan reported **15** outer deps;
reading the actual code, only **4** were real (`payload`, `stateObject`, `log`, `scheduleState`).
The other 11 were section-local (`a`, `btn`, `t`, `s`, `text`, `blob`, ...) that the scan could not
distinguish. **Never brief a slice from the automated scan — read it first.**

The page passes a plain object literal, so no global `CTX` is needed until several slices exist:

```js
const SAVE = initSave({ payload, stateObject, log, scheduleState });
```

**When destructuring is NOT safe:** if an outer name is a `let` that the page reassigns later and
the module must see the new value, destructuring freezes the old one. In that case pass a getter or
move the binding into a shared state module. Check each slice for `let` before choosing.

Anything the module must expose back to the page is returned explicitly:
`return { save, fileName };` — the page then wires `window.__miniend.save = SAVE.save`.

## 4. Slice order — leaves first, escalating

Ordered by real dependency count (read by hand, not by scan), leaves first.

| # | module | file lines | lines | outer deps | note |
|---|---|---|---|---|---|
| 1 | `features/save.js` | 1798–1861 | 64 | **4 real** | ✅ DONE 2026-11-28 — module created, page wiring in flight |
| 2 | `features/save.js` | 1798–1866 | 69 | 15 | self-contained, Blob fallback |
| 3 | `core/sync-x.js` | 1121–1180 | 60 | 18 | shared-x propagation |
| 4 | `features/menu.js` | 1715–1797 | 83 | 18 | section switch + day checkboxes |
| 5 | `panes/add.js` | 1636–1714 | 79 | 21 | inserts after AVG, not firstChild |
| 6 | `panes/wiring.js` | 1571–1635 | 65 | 26 | per-pane interactions |
| 7 | `features/templates.js` | 1404–1539 | 136 | 27 | load REPLACES, never merges |
| 8 | `features/toolbar.js` | 1267–1403 | 137 | 35 | line picker |
| 9 | `layers/vline-sync.js` | 1181–1266 | 86 | 41 | timeChanged is a Delegate |
| 10 | `core/hooks.js` | 1867–2043 | 177 | 61 | LAST — it reads everything |

Line numbers are **real file lines** (`pages/spike_chart.html`, the module script starts at
line 234). They shift after every slice — **re-measure before each brief.** Never reuse a
number from this table after slice N is applied.

---

## 5. The gate — every slice

The same reading that validated B2, taken from the live page after each slice:

```
panes           18
per-pane counts [18,23,0,13],[18,20,0,0],... [18,17,0,0]   (byte-identical to baseline)
band lines     324        event dots   209
band grid       {"start_min":405,"end_min":549,"bin_min":6}
bins           25   (07-09am)  /  15   (09-10am)
```

Baseline captured 2026-11-28 before any extraction. A slice is accepted only if **all** of the
above are unchanged. Screenshots are not a gate — headless rAF does not fire, so a visual gate
would be a lie.

Secondary gate: `node --check` on every new `.js` file, and the page must load with **zero**
console errors.

---

## 6. Prerequisites and ordering constraints

1. **A4 first — the gate must be real.** `node --test` currently finds **0 tests**; that is a
   false gate. A payload-contract test must exist before the file is cut, or the split runs
   blind. Smallest useful A4: assert, for all 5 payloads, the envelope keys and
   `band_grid` shape, and assert each section's lookup file has >0 bins.
2. **E1 lands with B3.** `m.mjs` (1,780 lines) is a dead near-copy of this exact JS. Leaving it
   means the split produces a third version of the same logic. Delete it in the same phase.
3. **C1 phase 2 is deferred** until B3 is done. Its 680 duplicated lines are payload *assembly*,
   and touching them while the view layer moves doubles the blast radius.

---

## 7. Verification per slice (coordinator, never delegated)

1. Serve `charttools-prototype` on a free port.
2. Load `?section=07-09am_open`, read the hooks, compare to baseline.
3. Load `?section=09-10am_open`, confirm 15 bins.
4. `node --check` each new module.
5. Read the diff — a MOVE must not change a single line inside the moved body except the
   `CTX.` prefixes.
6. Only then `git add` + commit that ONE slice.

## 8. Rollback

Each slice is its own commit. `git revert <sha>` returns to the previous working page.
The page is served live from disk, so a bad slice is visible immediately and reverts in seconds.
Baseline hashes and the layer-count baseline are recorded in §5.

---

## 9. What "done" looks like

- `pages/spike_chart.html` under ~120 lines: importmap, markup, `CTX`, `init*()` calls.
- No `try {}` block containing feature code.
- Every feature in its own module, importable in isolation.
- Adding a tool = one new file + one `init` call. No edit inside a 950-line scope.
- The layer-count gate still reads 18 / 209 / 324 / 25 / 15.

---

## OUTCOME — 2026-11-28 (slices 1-9b/9c complete)

`pages/spike_chart.html` **2,046 → 1,479 lines**. Eleven modules, 766 lines.

| module | lines |
|---|---|
| `chart/core/ids.js` | 17 |
| `chart/core/sync-x.js` | 62 |
| `chart/features/create.js` | 37 |
| `chart/features/lines.js` | 25 |
| `chart/features/menu.js` | 93 |
| `chart/features/save.js` | 74 |
| `chart/features/templates.js` | 147 |
| `chart/features/toolbar.js` | 114 |
| `chart/panes/helpers.js` | 25 |
| `chart/panes/manage.js` | 112 |
| `chart/panes/wire.js` | 60 |

### Gates that never moved
- 07-09am: 18 panes · 324 band lines · 209 events · 25 bins
- 09-10am: 18 panes · 180 band lines · 189 events · 15 bins · grid 525/609/6
- All five payload sha256 unchanged through the entire refactor.

### Three techniques that made it safe
1. **Late binding for anything declared after its first call.** `lastPushed` (getter),
   `LINE_IDS` (owning module), `wirePane`'s four deps (`getPanes/getCreate/getMinuteOf/
   getRoleSel`). Check the earliest call site BEFORE choosing where to initialise.
2. **Pre-flight the block against the extraction.** Page block lines must equal extracted
   lines. A mismatch means the boundaries are wrong (caught a 12 vs 15 over-wide block).
3. **Syntax gate every slice.** Extract the inline `<script type="module">`, `node --check`
   it. A missing gate let a shorthand-syntax break reach the browser once; after that it
   became step 6 of every brief.

### Deliberately NOT extracted
`window.__miniend` (lines 1300-1479, ~179 lines) is the test-hook facade. It deliberately
reads everything, so extracting it means a ~40-key CTX for zero modularity gain. It stays
in the page: it is the page's public API surface, not a feature.

### Rule learned the hard way
When repointing an identifier inside a destructured object, write `key: OBJ.key`. A bare
`OBJ.key` in shorthand position is a syntax error.
