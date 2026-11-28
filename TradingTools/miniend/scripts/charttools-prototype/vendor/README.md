# vendor/ — third-party libraries, vendored

**Never edit these by hand.** They are byte-identical copies from a registry, and a
future reader must be able to re-fetch the same bytes. Re-vendor by re-downloading from
the URLs below, never by patching.

**No npm, no bundler, no build step.** Each page imports them directly through an import
map using root-relative absolute specifiers:

```html
<script type="importmap">
{"imports": {
  "lightweight-charts": "/charttools/vendor/lightweight-charts.production.mjs",
  "fancy-canvas": "/charttools/vendor/fancy-canvas.mjs"
}}
</script>
```

## What is here and why

| file | version | bytes | sha256 |
|---|---|---|---|
| `lightweight-charts.production.mjs` | 5.3.0 | 189,919 | `f1405061a5dbab4d1faf8164e0351c5fcc4aa7d8d52f07c3874bef670e50660c` |
| `vertical-line.js` | 1.0.1 | 23,133 | `aa44caabb68281076d273159f22ff1062f5e0955ac6ea0492fa91c3abbd7d075` |
| `fancy-canvas.mjs` | 2.1.0 | 279 | `4ab81643835adb6970dddffd5d5d45bd16309dd153b2dbdae9720a5b337f7cd5` |
| `canvas-element-bitmap-size.mjs` | 2.1.0 | 11,106 | `536a105163a935358f09f0ade2e11365a5d4b4db407590a0e0cb6804211b9c7d` |
| `canvas-rendering-target.mjs` | 2.1.0 | 3,622 | `6bb1b8281290f277bf0b48c2fbd0d4aaea785826156229e3bb39dd9a36de8006` |
| `device-pixel-ratio.mjs` | 2.1.0 | 2,609 | `4b86c4d799d6da70013972f40ef0dbe958fb4e2e39a9201984f7eb738cd5a8d1` |
| `size.mjs` | 2.1.0 | 464 | `05bc3bc47fe1d57b674f9d9f8cd80f938a8234093e84208fc6cce62808094923` |
| `disposable.mjs` | 2.1.0 | 11 | `8e609bb71c20b858c77f0e9f90bb1319db8477b13f9f965f1a1e18524bf50881` |
| `rx.mjs` | 2.1.0 | 11 | `8e609bb71c20b858c77f0e9f90bb1319db8477b13f9f965f1a1e18524bf50881` |

**Total: 231,154 B** across 9 files.

`disposable.mjs` and `rx.mjs` are 11-byte re-export shims — that is their real content,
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