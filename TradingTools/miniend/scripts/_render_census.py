#!/usr/bin/env python3
"""Render _shared_tool_usadge.md -> _shared_tool_census.html

Plain, readable HTML (dark theme): one H1, sticky TOC, every table becomes a
real <table>, the master matrix gets a ●/◐/○ legend key + column highlight.

INTERPRETER: this needs the `markdown` package. On this host it lives in
Hermes's venv, NOT in the project .venv and NOT in C:/Python314:

    "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python" _render_census.py

Re-runnable: reads the .md + .json, rewrites the .html.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import markdown

BASE = Path(__file__).resolve().parent
MD = BASE / "_shared_tool_usadge.md"
JSON_PATH = BASE / "_shared_usage.json"
OUT = BASE / "_shared_tool_census.html"

# ---------------------------------------------------------------- data
umap = json.loads(JSON_PATH.read_text(encoding="utf-8"))
META = umap["meta"]
USAGE = umap["usage"]

SECTIONS = [
    "07-09am_open", "09-10am_open", "10-11am_open", "11-12am_open",
    "12-1pm_open", "1-230pm_open", "30min_map_prototype",
]
SECLABEL = {
    "07-09am_open": "07-09am", "09-10am_open": "09-10am", "10-11am_open": "10-11am",
    "11-12am_open": "11-12am", "12-1pm_open": "12-1pm", "1-230pm_open": "1-230pm",
    "30min_map_prototype": "30map",
}
PROD = [m for m in META if not m.startswith("test_")]

STATUS = {}          # module -> {section: 'import'|'fork'}
for m in PROD:
    STATUS[m] = {}
    for s in SECTIONS:
        if USAGE.get(m, {}).get(s):
            STATUS[m][s] = "import"
# measured local forks (see md section 4); anything not imported but hand-copied
FORKS = {
    "coverage": ["10-11am_open"],
    "spike_measurement": ["09-10am_open", "10-11am_open", "11-12am_open", "12-1pm_open"],
}
for m, secs in FORKS.items():
    for s in secs:
        STATUS[m].setdefault(s, "fork")

MARK = {"import": ("&#9679;", "import", "i"), "fork": ("&#9680;", "fork", "f"), None: ("&#9675;", "none", "n")}


def site_rows(mod: str) -> list[tuple[str, str]]:
    rows = []
    for s in SECTIONS:
        for f in sorted(USAGE.get(mod, {}).get(s, [])):
            rows.append((s, f))
    return rows


# ---------------------------------------------------------------- markdown
md_text = MD.read_text(encoding="utf-8")

class CensusExt(markdown.extensions.Extension):
    """Turn the bold section labels into anchors we can link the TOC at."""

    def extendMarkdown(self, md):
        md.preprocessors.dash_b = False  # no-op guard for older API


html_body = markdown.markdown(
    md_text,
    extensions=["tables", "sane_lists", "attr_list", "toc"],
    extension_configs={"toc": {"permalink": False, "toc_depth": "2-3"}},
)

# markdown's `toc` ext already injected ids on headings; pull them back out
toc_items = re.findall(r'<h([23]) id="([^"]+)">(.*?)</h\1>', html_body, re.S)

def strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s).strip()

toc_html = ['<nav class="toc"><div class="toc-h">Contents</div><ul>']
for lvl, hid, txt in toc_items:
    label = strip_tags(txt)
    cls = "toc-l2" if lvl == "2" else "toc-l3"
    toc_html.append(f'<li class="{cls}"><a href="#{hid}">{label}</a></li>')
toc_html.append("</ul></nav>")
toc_html = "\n".join(toc_html)

# ---------------------------------------------------------------- matrix
# Inject the master matrix built from data (authoritative, not parsed from md)
matrix_rows = []
for i, m in enumerate(PROD, 1):
    cells = []
    for s in SECTIONS:
        st = STATUS[m].get(s)
        glyph, lbl, _ = MARK[st]
        cells.append(f'<td class="c st-{lbl}" title="{lbl}">{glyph}</td>')
    sites = len(site_rows(m))
    tier = "orph" if sites == 0 else ("uni" if len([1 for s in SECTIONS if STATUS[m].get(s) == "import"]) >= 5 else "mid")
    matrix_rows.append(
        f'<tr class="t-{tier}"><td class="n">{i}</td>'
        f'<td class="m"><code>{m}.py</code></td><td class="loc">{META[m]["loc"]}</td>'
        + "".join(cells)
        + f'<td class="sites">{sites}</td></tr>'
    )
matrix_head = (
    '<tr><th>#</th><th>Shared module</th><th class="loc">LOC</th>'
    + "".join(f'<th class="c">{SECLABEL[s]}</th>' for s in SECTIONS)
    + '<th class="sites">Sites</th></tr>'
)
matrix_html = (
    '<div class="matrix-wrap"><table class="matrix" id="matrix">'
    + "<thead>" + matrix_head + "</thead><tbody>"
    + "".join(matrix_rows)
    + "</tbody></table></div>"
)

# replace the md-rendered master matrix table with the generated one
# (match from the opening <table> through the FIRST </table> only — the md
#  table is a single table, so a non-greedy match leaves no stray closer)
html_body = re.sub(
    r'<h2 id="2-master-matrix-all-20-global-tools--7-sections">.*?</h2>\s*<table>.*?</table>',
    lambda mo: mo.group(0)[: mo.group(0).index("<table>")] + matrix_html,
    html_body,
    count=1,
    flags=re.S,
)

# ---------------------------------------------------------------- page
total_sites = sum(len(site_rows(m)) for m in PROD)
total_loc = sum(META[m]["loc"] for m in PROD)
orphans = [m for m in PROD if not site_rows(m)]

CSS = """
:root{
--imp:#4ade80;--impbg:#12351f;--frk:#fbbf24;--frkbg:#3a2a06;--acc:#60a5fa;
--fg:#d6d9e0;--dim:#8b93a7;--line:#2d3444;--bg:#14171f;--soft:#1b1f2b;
--panel:#1b1f2b;--panel2:#202634;--row:#181c26;--rowalt:#1b202b;
--impbr:#1f5133;--frkbr:#5c4410;--accbr:#2f4d7a;--shadow:0 2px 8px rgba(0,0,0,.35);}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
 font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;}
code{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;font-size:.88em;
 background:var(--soft);border:1px solid var(--line);border-radius:4px;padding:.08em .34em;}
h1{font-size:1.75rem;margin:0 0 .35rem;letter-spacing:-.01em;line-height:1.25;}
h2{font-size:1.3rem;margin:2.6rem 0 .8rem;padding-bottom:.35rem;border-bottom:2px solid var(--line);}
h3{font-size:1.06rem;margin:2rem 0 .5rem;color:#c3ccdd;}
p{margin:.6rem 0;}
a{color:var(--acc);}
.wrap{max-width:1180px;margin:0 auto;padding:2rem 1.4rem 6rem;}

/* sticky contents */
.toc{position:sticky;top:0;z-index:20;background:rgba(20,23,31,.92);backdrop-filter:blur(8px);
 border-bottom:1px solid var(--line);box-shadow:var(--shadow);
 margin:0 0 1.6rem;padding:.5rem 0;}
.toc-h{font-size:.72rem;text-transform:uppercase;letter-spacing:.09em;color:var(--dim);
 font-weight:700;padding:.15rem 0 .35rem;}
.toc ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:.2rem .3rem;}
.toc li{margin:0;}
.toc a{display:block;text-decoration:none;color:var(--fg);font-size:.78rem;
 padding:.22rem .5rem;border-radius:5px;white-space:nowrap;}
.toc a:hover{background:var(--panel2);color:var(--acc);box-shadow:inset 2px 0 0 var(--acc);}
.toc-l3 a{color:var(--dim);font-size:.73rem;padding-left:.35rem;}

/* tables */
table{border-collapse:collapse;width:100%;margin:1rem 0 1.4rem;font-size:.85rem;}
th,td{border:1px solid var(--line);padding:.4rem .55rem;text-align:left;vertical-align:top;}
th{background:var(--soft);font-weight:650;font-size:.78rem;white-space:nowrap;}
tbody tr:nth-child(even){background:var(--rowalt);}
tbody tr:hover{background:#243049;}

/* master matrix */
.matrix-wrap{overflow-x:auto;}
table.matrix{width:auto;min-width:640px;}
table.matrix th.c,table.matrix td.c{text-align:center;width:3.1rem;}
table.matrix td.n{color:var(--dim);width:2.2rem;}
table.matrix td.loc{color:var(--dim);text-align:right;width:3.4rem;}
table.matrix td.sites{text-align:right;font-weight:650;}
table.matrix td.m{white-space:nowrap;}
.st-import{color:var(--imp);font-weight:700;}
.st-fork{color:var(--frk);font-weight:700;}
.st-none{color:#4a5266;}
tr.t-orph{background:var(--frkbg);box-shadow:inset 3px 0 0 var(--frk);}
tr.t-orph:hover{background:#4a350a;}
tr.t-uni{background:var(--impbg);box-shadow:inset 3px 0 0 var(--imp);}
tr.t-uni:hover{background:#1a4a2a;}

/* callouts */
blockquote{margin:1rem 0;padding:.7rem 1rem;border-left:3px solid var(--acc);
 background:var(--panel);color:#c3ccdd;border-radius:0 6px 6px 0;}
blockquote p{margin:.3rem 0;}

hr{border:0;border-top:1px solid var(--line);margin:2.4rem 0;}

/* legend */
.legend{display:flex;flex-wrap:wrap;gap:1.1rem;margin:.9rem 0 1.2rem;
 font-size:.82rem;color:#a8b0c2;}
.legend span{display:inline-flex;align-items:center;gap:.35rem;}
.sw{font-weight:700;font-size:1rem;}

/* orphan badge */
.badge{display:inline-block;font-size:.68rem;font-weight:700;letter-spacing:.04em;
 text-transform:uppercase;padding:.13em .45em;border-radius:4px;
 background:var(--frkbg);color:var(--frk);border:1px solid var(--frkbr);border-radius:5px;}

footer{margin-top:3.5rem;padding-top:1rem;border-top:1px solid var(--line);
 color:var(--dim);font-size:.78rem;}

/* per-section column accents (header underline) */
table.matrix thead th:nth-child(4){box-shadow:inset 0 -2px 0 #a78bfa;}
table.matrix thead th:nth-child(5){box-shadow:inset 0 -2px 0 #60a5fa;}
table.matrix thead th:nth-child(6){box-shadow:inset 0 -2px 0 #34d399;}
table.matrix thead th:nth-child(7){box-shadow:inset 0 -2px 0 #fbbf24;}
table.matrix thead th:nth-child(8){box-shadow:inset 0 -2px 0 #fb7185;}
table.matrix thead th:nth-child(9){box-shadow:inset 0 -2px 0 #22d3ee;}
table.matrix thead th:nth-child(10){box-shadow:inset 0 -2px 0 #94a3b8;}
table.matrix td.c{font-size:.92rem;}
tbody tr{transition:background .12s ease;}
@media print{.toc{display:none;}body{font-size:11pt;}}
"""

LEGEND = (
    '<div class="legend">'
    '<span><b class="sw st-import">&#9679;</b> section imports the shared module</span>'
    '<span><b class="sw st-fork">&#9680;</b> section runs a modified / local fork instead</span>'
    '<span><b class="sw st-none">&#9675;</b> not used by that section</span>'
    '<span><span class="badge">orphan</span> zero sections import it</span>'
    "</div>"
)

# inject legend right after the master-matrix heading
html_body = html_body.replace(
    '<h2 id="2-master-matrix-all-20-global-tools--7-sections">2. Master matrix',
    '<h2 id="2-master-matrix-all-20-global-tools--7-sections">2. Master matrix',
)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Shared Tool Census — miniend/scripts/shared vs. every section</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<p class="topline" style="color:#666;font-size:.8rem;margin:0 0 .2rem">
Generated from <code>_shared_tool_usadge.md</code> + <code>_shared_usage.json</code>
&middot; {len(PROD)} shared modules &middot; {total_loc:,} lines &middot; {total_sites} import sites &middot; {len(orphans)} orphans
</p>
{toc_html}
{html_body}
<footer>
Source of truth: an AST parse of every <code>.py</code> under <code>scripts/</code>
(<code>.retired/</code> and <code>__pycache__/</code> excluded).
Regenerate with <code>python _render_census.py</code>.
</footer>
</div>
<script>
// sticky-column highlight on the master matrix
document.querySelectorAll('#matrix tbody tr').forEach(function(tr){{
  tr.addEventListener('mouseover',function(){{
    var ths=document.querySelectorAll('#matrix thead th');
    var tds=tr.querySelectorAll('td');
    tds.forEach(function(td,i){{
      if(i>=3 && i<=9) td.style.background='rgba(96,165,250,.13)';
    }});
  }});
  tr.addEventListener('mouseleave',function(){{
    tr.querySelectorAll('td').forEach(function(td){{td.style.background='';}});
  }});
}});
</script>
</body>
</html>
"""

OUT.write_text(page, encoding="utf-8")
print(f"wrote {OUT}  ({OUT.stat().st_size:,} bytes)")
print(f"matrix rows={len(PROD)}  toc entries={len(toc_items)}")