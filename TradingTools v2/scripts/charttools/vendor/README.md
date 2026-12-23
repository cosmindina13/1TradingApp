# vendor/ — third-party libraries, vendored

**Never edit these by hand.** They are byte-identical copies from a registry, and a
future reader must be able to re-fetch the same bytes. Re-vendor by re-downloading from
the URLs below, never by patching.

**No npm, no bundler, no build step.** Each page imports them directly through an import
map. `pages/spike_chart.html` uses page-relative specifiers (the form shown here);
`pages/vendor_smoke_http.html` uses the equivalent root-absolute `/charttools/vendor/…`
form. The page lives at `/charttools/pages/`, so `../vendor/` resolves to
`/charttools/vendor/` — either form resolves over http as long as the page stays at its
served path.

```html
<script type="importmap">
{"imports": {
  "lightweight-charts": "../vendor/lightweight-charts.production.mjs",
  "fancy-canvas": "../vendor/fancy-canvas.mjs"
}}
</script>
```

## What is here and why

| file | version | bytes | sha256 |
|---|---|---|---|
| `lightweight-charts.production.mjs` | 5.3.0 | 189,926 | `151d5db092f9d0f4125b4279d4f2cf56d235f0964509058a8d61fc358bed6a52` |
| `vertical-line.js` | 1.0.1 | 23,819 | `e2150b0a2cc52a8bad4e8a0e580988c2f757c61c2d9d2ae06b02a1a811555f92` |
| `fancy-canvas.mjs` | 2.1.0 | 282 | `0288cd98b01cb9b665ad70600efcb2d349856a32c0c51762a2582f0473bfd11d` |
| `canvas-element-bitmap-size.mjs` | 2.1.0 | 11,342 | `bfb23a8d23c4a4cb929744ca8222078ec6f564c4a27fc827ddf5bcf3ff6dda03` |
| `canvas-rendering-target.mjs` | 2.1.0 | 3,717 | `8126561cb6c758d6e5b062fb0cbff8eaa4f3edde57e174a40199ed56ee194072` |
| `device-pixel-ratio.mjs` | 2.1.0 | 2,669 | `8c4553a0886891be1b1906a96350c6057af68d02f63c3d8f3820d579a89bb6fd` |
| `size.mjs` | 2.1.0 | 481 | `d25e170da2d42ad5e75964146865ae6b692336283442c353e9cdc7e60116b794` |
| `disposable.mjs` | 2.1.0 | 12 | `f761c91419d0a89422a0004ef1a92929dd4d2d5e5c16758654d8b0467d1998c6` |
| `rx.mjs` | 2.1.0 | 12 | `f761c91419d0a89422a0004ef1a92929dd4d2d5e5c16758654d8b0467d1998c6` |

**Total: 232,260 B** across 9 files.

`disposable.mjs` and `rx.mjs` are 12-byte re-export shims — that is their real content,
not a truncation.

## Sources

```bash
# lightweight-charts 5.3.0
https://unpkg.com/lightweight-charts@5.3.0/dist/lightweight-charts.production.mjs

# @tradingview/lwc-plugin-vertical-line 1.0.1
https://unpkg.com/@tradingview/lwc-plugin-vertical-line@1.0.1/dist/vertical-line.js

# fancy-canvas 2.1.0  (lightweight-charts' one runtime dependency)
https://unpkg.com/fancy-canvas@2.1.0/<file>.mjs
```

The `fancy-canvas` files are individual sub-modules because its `index.mjs` re-exports
from siblings by relative path (`./size.mjs`, `./canvas-rendering-target.mjs`, …).
Import the folder, not one bundle.

## The dependency graph (closed and acyclic)

```
lightweight-charts.production.mjs  ──►  fancy-canvas
vertical-line.js                   ──►  lightweight-charts   (bare specifier)
fancy-canvas.mjs                   ──►  size.mjs, device-pixel-ratio.mjs,
                                          canvas-element-bitmap-size.mjs,
                                          canvas-rendering-target.mjs
```

Nothing else to fetch. Verified: the only bare specifiers anywhere are
`lightweight-charts` and `fancy-canvas`, both mapped in each page's import map.

## Verified working (2026-11-16)

```
import lightweight-charts  : OK  version=5.3.0
import vertical-line.js    : OK  exports=[VertLine, VerticalLine, defaultBadgeOptions, defaultOptions]
createChart()              : OK
series.setData()           : OK
new VerticalLine(series)   : OK
timeChanged() returns      : Delegate
setTime(+3m) -> event time : MOVED
event is 1-minute aligned  : YES
options().draggable        : YES
ERRORS: NONE
```

Gate page: `pages/vendor_smoke_http.html` (open over http — see `../SERVE.md`).

## The plugin's real options

Read from `dist/vertical-line.js`, not the README:

```js
{ color, width, lineStyle, lineVisible, showLabel, tickVisible, labelText,
  labelBackgroundColor, labelTextColor, zOrder, snap: "exact",
  draggable: false, hitTestTolerance: 4, id }
```

Methods that matter:

```js
setTime(time)     // move the line
timeChanged()     // returns a Delegate -> .subscribe(fn)
```

`timeChanged()` is the **whole state channel**: drag → event → `setTime()` on every
other pane. Do not `JSON.stringify()` it — see `../EDITING.md` §2.2.

## Why vendored and not CDN

- `cdn.plot.ly` is **HTTP 403** on this rig (measured), so a CDN fallback is not free
- `unpkg` works, but a page that depends on the network is a page that breaks offline
- 190 KB is cheap for a self-contained artifact
- vendoring makes the version **auditable**: this file is the provenance record

## Upgrading

1. Check the live version: `npm view lightweight-charts version`
2. Download to a scratch dir, **do not overwrite yet**
3. Compare the API surface the page uses (`createChart`, `addSeries`, `LineSeries`,
   `CandlestickSeries`, `HistogramSeries`, `createSeriesMarkers`,
   `subscribeVisibleLogicalRangeChange`, `setVisibleLogicalRange`)
4. Run the smoke page gate
5. Only then replace, and update this file's hashes and version numbers
6. Note that `--headless=new` cannot verify motion — see `../SERVE.md` §3