# BONSAI BRIEF v5 — URGENT: the chart lines went black (2026-12-02)

A human is looking at a broken chart. `light-dark()` broke the canvas colours and the fix is a
revert of ONE block. Do not touch the popover work, do not touch `menu.js`, do not "improve"
anything.

## WHY (do not re-derive this, just apply it)
`pages/spike_chart.html` line ~408 reads the design tokens from JavaScript:

```js
const css = getComputedStyle(document.documentElement);
const v = (name, fb) => (css.getPropertyValue(name) || '').trim() || fb;
const ACCENT = v('--accent', '#2962ff');
const SPIKE  = v('--spike',  '#d98200');
const VOL    = v('--vol',    'rgba(120,140,170,0.55)');
const GRID   = v('--grid',   'rgba(130,145,165,0.2)');
const TXT    = v('--muted',  '#667085');
```

`getPropertyValue()` on a custom property returns the token TEXT, it does not resolve
`light-dark()`. So `SPIKE` is now the string `light-dark(#a96500, #ffb020)`, `VOL` and `GRID` are
similar, the canvas library cannot parse them, and it paints black on a dark background.

**The fix is to stop using `light-dark()` for these tokens and go back to concrete values selected
by `@media (prefers-color-scheme: dark)`.** A media query computes real colours, so the JS reads a
usable string again.

## RULES
- NO PLANNING TURNS. First tool call is Step 1. Never restate the steps.
- ONE file: `TradingTools/miniend/scripts/charttools/pages/spike_chart.html`.
- Do not open `menu.js`. Never delete, never commit, never `git checkout`.
- Interpreter: `E:/1TradingApp/.venv/Scripts/python.exe` (fallback `python`).

---

### Step 1 — read the block you are replacing
```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/charttools
grep -n "light-dark(" pages/spike_chart.html | head -20
sed -n '/^  :root {/,/^  html, body { margin: 0;/p' pages/spike_chart.html
```
The second command prints exactly the region to replace (start of `:root` through the line before
`html, body { margin: 0;`).

### Step 2 — replace the whole `:root` block (no `@media` block exists right now — add one)
Replace everything from `  :root {` up to and including its closing `  }` with:

```css
  :root {
    color-scheme: light dark;
    --bg:#ffffff; --fg:#1a1d21; --muted:#667085; --card:#ffffff;
    --border:#d9e0e8; --accent:#2962ff; --spike:#d98200;
    --vol:rgba(120,140,170,0.55); --grid:rgba(130,145,165,0.20);
    /* semantic label colours: darkened to >=4.5:1 on white */
    --fam-both:#0d874e; --fam-vol:#ad6506; --fam-price:#7a5af8; --fam-uniq:#d83d32;
    --spk-high:#c62828; --spk-low:#2e7d32;
    accent-color: var(--accent, #2962ff);
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg:#0e1116; --fg:#e6e9ef; --muted:#8f9db0; --card:#131a22;
      --border:#253040; --accent:#5b8cff; --spike:#ffb020;
      --vol:rgba(120,145,185,0.55); --grid:rgba(130,150,175,0.18);
      /* lifted to >=4.5:1 on #131a22 */
      --fam-both:#12b76a; --fam-vol:#f79009; --fam-price:#8669f9; --fam-uniq:#f04438;
      --spk-high:#d45c5c; --spk-low:#4d9051;
    }
  }
```

Notes that matter:
- The nine CHART tokens (`--bg --fg --muted --card --border --accent --spike --vol --grid`) carry
  their ORIGINAL pre-session values in BOTH blocks. That is deliberate — the chart's appearance is
  being restored exactly.
- The six label tokens keep the contrast-fixed values.
- No `light-dark()` anywhere after this. No `--x-light` / `--x-dark` raw pairs anywhere.

### Step 3 — ACCEPTANCE (paste raw output)
```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/charttools
E:/1TradingApp/.venv/Scripts/python.exe -c "
import re
s=open('pages/spike_chart.html',encoding='utf-8').read()
css=re.search(r'<style>(.*?)</style>',s,re.S).group(1)
light=re.search(r':root \{(.*?)\}',css,re.S).group(1)
dark=re.search(r'@media \(prefers-color-scheme: dark\) \{.*?:root \{(.*?)\}',css,re.S).group(1)
def val(b,n):
    m=re.search(r'--'+n+r'\s*:\s*([^;]+);',b); return m.group(1).strip() if m else None
toks=['bg','fg','muted','card','border','accent','spike','vol','grid']
print('light-dark left:', css.count('light-dark('))
print('media block:', 'prefers-color-scheme: dark' in css)
print('braces:', css.count('{'), css.count('}'))
print('--- chart tokens (light | dark) ---')
for t in toks: print(' ',t,'=',val(light,t),'|',val(dark,t))
print('spike is concrete hex:', bool(re.fullmatch(r'#[0-9a-fA-F]{6}', val(light,'spike') or '')))
"
```
Expected: `light-dark left: 0`; `media block: True`; `braces: 70 70`; every chart token prints a
concrete `#hex` or `rgba(...)` in BOTH columns; `spike is concrete hex: True`.
If `light-dark left` is not 0, you missed a token — find it with the Step 1 grep and fix it.

### Step 4 — report
≤120 words: confirm the replacement, paste the acceptance output, say whether the popover rules
(`#panes-btn`, `#pane-menu`, `position-area`) were left untouched. No commit. Then end.
