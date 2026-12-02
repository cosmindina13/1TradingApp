# GUIDANCE AUDIT — `pages/spike_chart.html` vs modern-web-guidance

**Date:** 2026-12-02 · **Corpus:** `--skill-version 2026_11_26-0b45137d`
**Target:** `TradingTools/miniend/scripts/charttools/pages/spike_chart.html` (1466 lines)
**Evidence layer:** guide text ↔ `file:line` in this repo. **Nothing has been applied.**
No DOM/pixel run was done — every "impact" below is a code-reading claim, not a measurement.

## What was run

```bash
npx -y modern-web-guidance@latest search "light dismiss popover" --skill-version 2026_11_26-0b45137d
npx -y modern-web-guidance@latest search "tooltip"              # + dark mode colors, long list render performance,
npx -y modern-web-guidance@latest search "sticky header"        #   page navigation transition, viewport aware dropdown
npx -y modern-web-guidance@latest retrieve "menu,interest-triggered-tooltips,state-aware-sticky-headers,dark-mode,defer-rendering-heavy-content,html"
```

7 guide files cached at `C:/Users/cosmin/AppData/Local/hermes/cache/scratch/mwg/`.

---

## Verdict table

| # | What the guidance proposes | Guide | Anchor in our code | Verdict |
|---|---|---|---|---|
| 1 | `<meta name="color-scheme" content="light dark">` | `dark-mode` §1 (MANDATORY) | head has only `charset` — line 4 | **KEEP** · 1 line |
| 2 | `scroll-padding-top` ≥ sticky header height | `state-aware-sticky-headers` §2 (WCAG 2.4.11) | `header{position:sticky}` line 53; no `scroll-padding` anywhere | **KEEP** · 2 lines |
| 3 | `accent-color` for native checkboxes/selects | `dark-mode` §"accent-color" | no `accent-color` anywhere; 20+ raw `<input type=checkbox>` in `chart/features/menu.js:65-79` | **KEEP** · 1 line |
| 4 | `<details>` → `popover` + anchor positioning + `command="toggle-popover"` | `html` §4 overlay matrix, `menu` §"Open and position" | `<details id="pane-menu">` lines 186-193; `.pm-body{position:absolute;left:0;z-index:30}` lines 109-112 | **KEEP (separate commit)** · ~15 lines |
| 5 | One token set via `light-dark()` instead of a duplicated dark block | `dark-mode` §3 | tokens duplicated lines 40-43 vs 46-49 | **REVERTED — see R2-6** (silently broke the canvas) |
| 6 | `scrollbar-color: light-dark(thumb, track)` | `dark-mode` §"Scrollbar colors" | none; 3 scroll regions (`#state` 144, `.pm-body` 110, page) | OPTIONAL · 2 lines |
| 7 | `content-visibility: auto` + `contain-intrinsic-size` on off-screen panes | `defer-rendering-heavy-content` | `.pane` line 66; `fitAll()` measures `charts[last].__el.clientWidth` line 1111 | **DROP unless measured first** |
| 8 | `popover="hint"` + `interestfor` tooltip | `interest-triggered-tooltips` | `#tip` line 148 + `subscribeCrosshairMove` 828, `pointer-events:none` | **DROP** (wrong primitive) |
| 9 | `@container scroll-state(stuck)` restyle of the sticky header | `state-aware-sticky-headers` §3 | `header` line 53 | **DROP** (Chrome/Edge 144 only, cosmetic) |
| 10 | `@view-transition { navigation: auto }` on the section switch | `cross-document-transitions` | `location.href = ...?section=` in `chart/features/menu.js:25` | OPTIONAL · retrieve guide first |

---

## KEEP — exact patches

### 1. Meta color-scheme (FOUC on dark OS)
Guide marks this MANDATORY: the browser picks the canvas colour before first paint. We have `color-scheme` in CSS (line 39) but nothing in HTML, so the very first frame is light.

```html
<meta charset="utf-8">
<meta name="color-scheme" content="light dark">
```

### 2. `scroll-padding-top` (focus lands under the sticky header)
The header is `position: sticky` (line 53) and wraps to two/three rows on narrow widths, so a fixed px value goes stale. Set it from the measured header, next to the existing `fitAll()` (line 1119):

```js
// sticky header must not obscure a focused control (WCAG 2.4.11)
const hdr = document.querySelector('header');
const syncScrollPad = () => document.documentElement.style
  .setProperty('--scroll-pad', (hdr ? hdr.offsetHeight : 0) + 8 + 'px');
syncScrollPad(); window.addEventListener('resize', syncScrollPad);
```
```css
html { scroll-padding-top: var(--scroll-pad, 96px); }
```

### 3. `accent-color`
The 20 day checkboxes and both selects are unstyled native controls; this is the one-line hook the guide prefers over rebuilding them.

```css
:root { accent-color: var(--accent, #2962ff); }
```
Caveat from the guide: Safari keeps a white/black indicator over the accent colour — verify there before calling it done.

### 4. `#pane-menu`: `<details>` → `popover` (the one real UX defect)
This is the only finding that changes behaviour. Current markup (lines 186-193) is an absolutely-positioned panel inside a `z-index: 5` sticky header with `left: 0` / `z-index: 30`. Three consequences:

- **no light dismiss** — clicking anywhere outside leaves it open (guide: `popover` is the primitive for transient panels; `<details>` is for *inline* expansion, which this is not);
- **no `Esc`** — `<details>` has no dismiss key;
- **it cannot flip** — `left: 0` on a trigger sitting in a wrapping toolbar overflows the right edge on a narrow window.

Target shape (guide's own markup, adapted — this is a checkbox panel, so `role="menu"`/`focusgroup` is deliberately **not** used):

```html
<button id="panes-btn" type="button" aria-haspopup="dialog" aria-expanded="false"
        commandfor="pane-menu" command="toggle-popover">panes</button>
<div id="pane-menu" popover="auto">
  <label for="section-select">section</label>
  <select id="section-select"></select>
  <div id="pane-list"></div>
</div>
```
```css
#panes-btn { anchor-name: --panes-btn; }
#pane-menu {
  position-anchor: --panes-btn;
  position-area: block-end span-inline-start;
  position-try-fallbacks: flip-block, flip-inline;
  inset: auto; margin: 4px 0 0;
  min-width: 260px; max-height: 60vh; overflow: auto;
}
```
`#pane-menu[open]` styling (line 108) becomes `#panes-btn[aria-expanded="true"]`; the `position:relative`/`.pm-body` block (lines 103-116) goes away. `buildPaneMenu()` in `chart/features/menu.js` needs no change — it queries `#section-select` and `#pane-list` by id.
Baseline note: `command`/`commandfor` and implicit anchor are the guide's recommended path; `popovertarget` is the fallback if a browser misses it.

### 5. `light-dark()` token collapse
Lines 40-50 define six tokens twice. Guide §3 prefers raw values as separate properties + one `light-dark()` pair, so a token can never exist in one scheme only:

```css
:root {
  color-scheme: light dark;
  --bg-light:#ffffff; --bg-dark:#0e1116;
  --fg-light:#1a1d21; --fg-dark:#e6e9ef;
  --muted-light:#667085; --muted-dark:#8f9db0;
  --card-light:#ffffff; --card-dark:#131a22;
  --border-light:#d9e0e8; --border-dark:#253040;
  --accent-light:#2962ff; --accent-dark:#5b8cff;
  --spike-light:#d98200; --spike-dark:#ffb020;
  --vol-light:rgba(120,140,170,.55); --vol-dark:rgba(120,145,185,.55);
  --grid-light:rgba(130,145,165,.20); --grid-dark:rgba(130,150,175,.18);

  --bg: light-dark(var(--bg-light), var(--bg-dark));
  --fg: light-dark(var(--fg-light), var(--fg-dark));
  --muted: light-dark(var(--muted-light), var(--muted-dark));
  --card: light-dark(var(--card-light), var(--card-dark));
  --border: light-dark(var(--border-light), var(--border-dark));
  --accent: light-dark(var(--accent-light), var(--accent-dark));
  --spike: light-dark(var(--spike-light), var(--spike-dark));
  --vol: light-dark(var(--vol-light), var(--vol-dark));
  --grid: light-dark(var(--grid-light), var(--grid-dark));
}
```
Behaviour-neutral for LWC: chart options read resolved colours at build, and `getComputedStyle` still returns a colour string. The `@media (prefers-color-scheme: dark)` block (44-50) is deleted.

---

## DROPPED — and why (this is the part that saves you work)

**7. `content-visibility: auto` on `.pane`.** Tempting for 17 LWC canvases, but `fitAll()` (line 1111) sizes *every* pane from `charts[last].__el.clientWidth`, and the last pane is off-screen at load. The guide's own MANDATORY pairing (`contain-intrinsic-size`) changes what an unrendered box reports, and it also demands a keyboard-reachability check across the skipped boundaries. Ship only after measuring: record `clientWidth` + `canvas.width/height` for panes 1, 2 and 17, apply, re-record, then scroll pane 17 into view and confirm it paints. Betting blind here risks a blank bottom pane — the exact failure this page exists to avoid.

**8. `interestfor` / `popover="hint"` for `#tip`.** That guide is about a static clarification attached to a *control* that a user hovers or focuses. Our `#tip` is a crosshair readout: rebuilt per `subscribeCrosshairMove` (828), positioned at the pointer (834-836), `pointer-events: none` (148). A hint popover would add light dismiss (it would vanish when you click a chart), cannot track the pointer, and is keyboard-irrelevant because the same numbers live in the `#state` panel. Wrong primitive — leave it.

**9. `@container scroll-state(stuck)` header restyle.** Guide states Limited availability: Chrome/Edge 144, unsupported in Firefox and Safari. The payoff is a shadow on a header that already has `border-bottom`. Not worth a progressive-enhancement branch.

**6. `scrollbar-color`** is legitimate but cosmetic; if applied, the guide's warning is the operative part — thumb needs ≥3:1 against the track, and never transition `scrollbar-color` (WebKit flicker bug).

**10. Cross-document view transition** would smooth the section switch (`menu.js:25` is a same-origin full reload — exactly that guide's scope), but I have not retrieved `cross-document-transitions` in this session. Retrieve it before adding anything; do not paste a remembered snippet.

---

## Not covered by this audit

- **Pixel layer** — nothing here is visually confirmed. Items 1-3 are invisible in code review and only prove themselves in a browser (`http://127.0.0.1:8799/pages/spike_chart.html`, `python -m http.server 8799` from `charttools/`).
- **`legacy-scan`** was not re-run. The handoff records 0 findings after the 5 fixes, and that gate covers only ~20% of the corpus.
- Guides deliberately not pursued: `color`, `css`, `css-layout`, `accessibility`, `performance`, `viewport-aware-dropdowns` — each is a broader discipline guide; pull it when a change actually lands in its territory.

## Suggested commit split

1. `chore(chart): meta color-scheme + scroll-padding-top + accent-color` — items 1-3, additive, zero behaviour risk.
2. `refactor(chart): collapse colour tokens with light-dark()` — item 5, also zero behaviour risk.
3. `feat(chart): pane menu as popover (light dismiss, Esc, edge flip)` — item 4, needs a browser pass.

None of these touch the 4 pre-existing modified files the handoff warns about.

---

# ROUND 2 — full-catalog coverage (added 2026-12-02, same session)

Round 1 was topic-driven: 7 searches, 7 guides. The catalog is **213 guides** (`npx … list`), and
`legacy-scan` only covers the 38 guides / 52 rules that have deterministic checks. So Round 1 was
**not** a coverage claim. This round enumerates the catalog and diffs it against the page.

**Audited so far (11):** `menu`, `interest-triggered-tooltips`, `state-aware-sticky-headers`,
`dark-mode`, `defer-rendering-heavy-content`, `html`, `color`, `accessibility`, `copy-button`,
`expose-canvas-content-to-browser-features` (gated), `cross-document-transitions` (searched, not retrieved).

**Applicable, deferred (retrieve when the matching change is actually scheduled):**
`toolbar` (the header IS one), `checkbox` (21 native checkboxes), `customize-scrollbar-color-and-thickness`
+ `browser-ui-theming`, `motion` / `animate-to-from-top-layer` (only if the popover gets animation),
`forms` (the `#template-name` input), `identify-inp-causes` / `interactions-in-complex-layouts` (only if a measured INP number is bad).
**Not applicable:** ~190 (carousels, autofill/passkeys, web components, tables, payments, AI/WebMCP, …).

## Round 2 findings — P0, measured, and invisible to `legacy-scan`

### R2-1. Contrast: 6 failing pairs, all at 11px monospace
Requirement (`color` §Contrast): **4.5:1 normal text, 3:1 non-text boundaries.** Computed with the
WCAG relative-luminance formula on the literal token values:

| Light mode | ratio | verdict |
|---|---|---|
| `.fam-vol #f79009` on `#fff` | **2.35** | fail (needs 4.5) |
| `.fam-both #12b76a` on `#fff` | **2.62** | fail |
| `.pane-head .spikes #d98200` on `#fff` | **2.94** | fail |
| `.fam-uniq #f04438` on `#fff` | **3.76** | fail |
| `--border #d9e0e8` on `#fff` (card is white-on-white) | **1.33** | fail 3:1 (1.4.11) |

| Dark mode | ratio | verdict |
|---|---|---|
| `.fam-price #7a5af8` on `#131a22` | **3.88** | fail |
| `#c62828` on `#131a22` | **3.12** | fail |

Passing (for the record): `--muted` 4.97 light / 6.36 dark, `--fg` 16.9 / 15.6, `--accent` 4.90 / 5.54,
`--spike` 9.58 dark. So the palette is mostly fine — the **semantic family labels** are the problem.

### R2-2. `aria-*` count in `pages/spike_chart.html`: **0**
1466 lines, zero ARIA. Most of the page is native (`<button>`, `<select>`, `<input>`, `<details>`),
which is why it still works — but the custom bits have no names.

### R2-3. 18 close buttons named "×"
`spike_chart.html:876` and `:1028`: `xBtn.title='remove pane'; xBtn.textContent='×'`.
`title` is not a naming mechanism (guide: DON'T), and 18 identical "×" buttons tell a screen reader
nothing about *which* pane closes. Fix: `aria-label = 'remove ' + date`.

### R2-4. `copy-state` reports success it doesn't know about
`chart/features/menu.js:88-92` — `writeText(...).catch(() => {})` swallows denial, then
`log('state copied to clipboard (…)', 'ok')` runs unconditionally. Per `copy-button`: report
success **and** failure on one element (`data-copied` / `data-failed`) that is both visible feedback
and the live region; never disable the button.

### R2-5. Gated guide — decline
`expose-canvas-content-to-browser-features` is behind `set-allow-volatile-features` (`canvas-html`,
one engine). The tool forbids bypassing the gate. Recommendation: **do not opt in**; the chart's data
is already readable as text in `#state`.

## Revised priority order

**P0** R2-1 contrast (~40 min, script-assisted) → **P1** tokens via `light-dark()` (~20 min) →
**P2** R2-2/3/4 a11y names + copy feedback (~25 min) → **P3** the three one-liners (~10 min) →
**P4** popover (~60 min). Tokens move *before* contrast so each colour is edited exactly once.

---

### R2-6. `light-dark()` is FORBIDDEN for the nine chart tokens (found the hard way)
Shipped, looked correct in CSS, and painted **black lines on a dark canvas**. Cause: the page reads
its design tokens from JavaScript at `pages/spike_chart.html:408-414`:

```js
const css = getComputedStyle(document.documentElement);
const v = (name, fb) => (css.getPropertyValue(name) || '').trim() || fb;
const SPIKE = v('--spike', '#d98200');   // → "light-dark(#a96500, #ffb020)"
```

`getPropertyValue()` on a custom property returns the token **text**; it does not resolve
`light-dark()`. So `SPIKE`/`VOL`/`GRID`/`TXT`/`ACCENT` became unparseable strings, the canvas
library fell back to black, and every CSS-styled label still looked perfect — which is why a
structural check and a screenshot of the labels both passed.

Rule: `--bg --fg --muted --card --border --accent --spike --vol --grid` must be **concrete
hex/rgba**, with the dark set applied by `@media (prefers-color-scheme: dark)`. `light-dark()` is
fine only for tokens no script reads (the six `--fam-*` / `--spk-*` label colours).

Verification that actually catches this — assert the *string the canvas receives*, never the
property's existence:
```js
['--spike','--grid','--vol'].map(n => getComputedStyle(document.documentElement).getPropertyValue(n))
// must be "#ffb020" / "rgba(130,150,175,0.18)" / … , never containing "light-dark"
```

### R2-7. `position-area` span keywords negotiate; `anchor-center` is predictable
At a 764 px viewport with the trigger at x=623, a 303 px panel cannot hang right, so both
`span-inline-start` and `span-inline-end` resolved to the same left offset (−255 px). Measured
candidates, live: `block-end` + `justify-self: anchor-center` → −177 px, right edge 749, fits.
That is what shipped, with `position-try-fallbacks: flip-block`.

