"""Render findings/07-09am_scan.json into a readable report.

The report is regenerated from raw data, never hand-edited, so numbers move
when the data moves. Tables are ordered CHRONOLOGICALLY - the reader is
scanning a clock, not a leaderboard, so 07:00 belongs at the top and "most
frequent first" is a footnote, not the sort order.

The HTML is styled properly: sticky header, banded rows, readable type, and a
live filter box, because a wall of unstyled text is not a report.

SPLIT 2026-10-02. build() was 359 lines with every section emitted from
wherever it happened to sit in the source, so reordering meant editing line
ranges by hand - the same failure that destroyed six sections of the
per-session report earlier the same day. Structure is now:

    report_parts_main/common.py    the NUMBERS and the shared helpers
    report_parts_main/*.py         the WORDING, one section each
    ORDER below                    the ORDER

Sections were located by anchored heading markers, never by line numbers. To
reorder or hide a section, edit ORDER and nothing else.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent / "render_parts") not in sys.path:
    sys.path.insert(0, str(HERE.parent / "render_parts"))

from report_parts_main import front, consumption, findings, reference
from report_parts_main.common import PROSE, Ctx, _reorder

SNAP = (HERE.parent / "findings") / "07-09am_scan.json"
OUT_MD = (HERE.parent / "reports") / "07-09am_spike_measurements.md"
OUT_HTML = (HERE.parent / "reports") / "07-09am.html"

#: THE ORDER OF THE REPORT. Edit this list to reorder or hide a section.
#: Every entry is (module, function_name).
ORDER = [
    (front, "header"),
    (consumption, "consumption"),
    (findings, "volume_spikes"),
    (findings, "structure"),
    (findings, "trailing_episodes"),
    (findings, "volume_recurrence"),
    (findings, "both_happen"),
    (findings, "half_vol"),
    (findings, "half_price"),
    (front, "prebuilt_tools"),
    (reference, "limits"),
    (reference, "how_to_read"),
]


def build(s, terse: bool = False):
    del PROSE[:]
    x = Ctx(s)
    #: True when rendering the HTML: section emitters drop their prose and keep
    #: only tables. The .md is the full record; the HTML is read mid-market.
    x.terse = terse
    L = []
    for mod, fn in ORDER:
        getattr(mod, fn)(L, x)
    # ORDER MATTERS: x.footer is emitted by the how-to-read section (which is
    # last in ORDER), then PROSE flushes after it. Flushing these the other
    # way round moved the consumption headline above the column definitions.
    if x.footer:
        L.extend(x.footer)
    L.extend(PROSE)
    L.append("---")
    L.append("")
    L.append("*Source: `findings/07-09am_scan.json`. After any new session: "
             "`scan_07_09am.py` \u2192 `render_report.py` \u2192 "
             "no drift diff is generated — the snapshot is overwritten each run")
    return _reorder(L)


CSS = """
:root{--fg:#1a1d21;--mut:#6b7280;--bd:#e5e7eb;--bg:#fff;--acc:#2563eb;
      --up:#059669;--dn:#dc2626;--chip:#f3f4f6}
@media(prefers-color-scheme:dark){:root{--fg:#e5e7eb;--mut:#9ca3af;
      --bd:#374151;--bg:#0f1115;--acc:#60a5fa;--chip:#1f2937}}
*{box-sizing:border-box}
body{font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,system-ui,sans-serif;
     color:var(--fg);background:var(--bg);max-width:1180px;margin:0 auto;padding:2.5rem 1.5rem}
h1{font-size:1.9rem;letter-spacing:-.02em;margin:0 0 .3rem;font-weight:650}
h2{font-size:1.15rem;margin:2.4rem 0 .8rem;padding-bottom:.4rem;
   border-bottom:2px solid var(--bd);font-weight:620}
p{margin:.6rem 0}
code{background:var(--chip);padding:.12rem .35rem;border-radius:4px;
     font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.87em}
strong{color:var(--fg)}
hr{border:0;border-top:1px solid var(--bd);margin:2rem 0}
blockquote{margin:1rem 0;padding:.7rem 1rem;background:var(--chip);
           border-left:3px solid var(--acc);border-radius:0 6px 6px 0;
           color:var(--mut);font-size:.92rem}
blockquote p{margin:.2rem 0}
table{border-collapse:separate;border-spacing:0;width:100%;margin:.9rem 0 1.4rem;
      font-size:.9rem;font-variant-numeric:tabular-nums;
      box-shadow:0 1px 2px rgba(0,0,0,.05);border-radius:8px;overflow:hidden}
th,td{padding:.5rem .7rem;border-bottom:1px solid var(--bd);
      white-space:nowrap;vertical-align:middle}
th:first-child,td:first-child{text-align:left}
/* Every other column is a measurement: right-align it AND right-align the
   header above it. Fixed nth-child indices were the bug - tables in this
   report have different column counts, so position 6 was numeric in one
   table and a label in the next, and headers drifted out of line. */
th:not(:first-child),td:not(:first-child){text-align:right}
thead th{background:var(--chip);font-weight:620;font-size:.78rem;
         text-transform:uppercase;letter-spacing:.05em;color:var(--mut);
         border-bottom:1px solid var(--bd)}
tbody tr:last-child td{border-bottom:none}
tbody tr:nth-child(even){background:color-mix(in srgb,var(--chip) 45%,transparent)}
tbody tr:hover{background:color-mix(in srgb,var(--acc) 9%,transparent)}
ul{padding-left:1.2rem}
li{margin:.35rem 0}
#filter{width:100%;max-width:340px;padding:.5rem .7rem;margin:.5rem 0 1rem;
        border:1px solid var(--bd);border-radius:7px;background:var(--bg);
        color:var(--fg);font:inherit;font-size:.9rem}
.meta{color:var(--mut);font-size:.9rem;margin-bottom:1.4rem}
.mono{font-family:ui-monospace,Menlo,monospace}
/* ---- sortable tables ----
   Headers become interactive only when the JS attaches. cursor:pointer plus a
   caret affordance, and a visible marker for the active sort direction. */
th.sortable{cursor:pointer;user-select:none;position:relative;padding-right:1.1rem}
th.sortable:hover{color:var(--acc)}
th.sortable:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
/* Use the literal glyph, not an escape. "\02195" is OCTAL in a normal Python
   string - it emitted U+0011 followed by "95", which renders as a tofu box.
   CSS "\2195" is also wrong: CSS needs 4 hex digits. A plain ⇕ needs none. */
th.sortable::after{content:"⇕";opacity:.28;font-size:.85em;margin-left:.35rem}
th.sortable.sort-asc::after{content:"↑";opacity:1;color:var(--acc)}
th.sortable.sort-desc::after{content:"↓";opacity:1;color:var(--acc)}
#sorthelp{color:var(--mut);font-size:.85rem;margin:-.6rem 0 1.2rem}
#sorthelp code{background:var(--chip);padding:.1rem .3rem;border-radius:4px;
  font-family:ui-monospace,Menlo,monospace;font-size:.9em}
"""


def to_html(md: str) -> str:
    """Minimal markdown -> HTML for the subset this report uses."""
    out, in_tbl, in_list = [], False, False

    def inline(s: str) -> str:
        s = html.escape(s)
        s = s.replace("`", "<code>")
        s = s.replace("**", "<strong>")
        s = s.replace("*", "<em>")
        s = s.replace("_none_", "<em>_none_</em>")
        s = s.replace("_Kept on purpose.", "<em>Kept on purpose.")
        return s

    for line in md.splitlines():
        st = line.strip()
        if st.startswith("|") and st.endswith("|"):
            cells = [c.strip() for c in st.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_tbl:
                out.append("<table><thead><tr>")
                for c in cells:
                    out.append(f"<th>{inline(c)}</th>")
                out.append("</tr></thead><tbody>")
                in_tbl = True
            else:
                out.append("<tr>" + "".join(
                    f"<td>{inline(c)}</td>" for c in cells) + "</tr>")
            continue
        if in_tbl:
            out.append("</tbody></table>"); in_tbl = False
        if st.startswith("> "):
            out.append(f"<blockquote><p>{inline(st[2:])}</p></blockquote>")
        elif st.startswith("## "):
            # strip the [pN] reader-priority key; it is build-time plumbing
            title = re.sub(r"^\[p\d+[a-z]?\]\s*", "", st[3:])
            out.append(f"<h2>{inline(title)}</h2>")
        elif st.startswith("# "):
            out.append(f"<h1>{inline(st[2:])}</h1>")
        elif st.startswith("- "):
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(st[2:])}</li>")
        elif st == "---":
            out.append("<hr>")
        elif st.startswith("*") and st.endswith("*") and len(st) > 4:
            out.append(f'<p class="meta">{inline(st.strip("*"))}</p>')
        elif st:
            out.append(f"<p>{inline(st)}</p>")
        else:
            in_list = False
            if in_list:
                out.append("</ul>")
    if in_tbl:
        out.append("</tbody></table>")
    body = "\n".join(out)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>07–09am pattern report</title><style>{CSS}</style></head><body>
{body}
<input id="filter" placeholder="filter rows, e.g. 08:  " autocomplete="off">
<div id="sorthelp">Click any column header to sort. Click again to reverse.
Numeric columns sort by value; <code>n/days</code> sorts on the numerator.</div>
<script>
const q=document.getElementById('filter');
q.addEventListener('input',()=>{{
  const v=q.value.trim().toLowerCase();
  document.querySelectorAll('tbody tr').forEach(tr=>{{
    tr.style.display=!v||tr.textContent.toLowerCase().includes(v)?'':'none';
  }});
}});

// ---- column sorting -------------------------------------------------------
// Numeric-aware so "10/17" ranks above "8/17" and "57.7" above "15.6",
// instead of sorting as text. Cells carrying data-sort override the parser.
function cellValue(td){{
  const forced = td.getAttribute('data-sort');
  if (forced !== null) return parseFloat(forced);
  const t = td.textContent.trim().replace(/[%,~+]/g,'').replace(/\s+/g,'');
  const frac = t.match(/^(-?\d+(?:\.\d+)?)\/(-?\d+(?:\.\d+)?)$/);
  if (frac) return parseFloat(frac[1]);
  const first = t.match(/^(-?\d+(?:\.\d+)?)/);
  return first ? parseFloat(first[1]) : NaN;
}}
document.querySelectorAll('table').forEach(tbl=>{{
  const ths = tbl.querySelectorAll('thead th');
  ths.forEach((th,ci)=>{{
    th.classList.add('sortable');
    th.setAttribute('tabindex','0');
    let asc = true;
    const run = ()=>{{
      const body = tbl.tBodies[0];
      if (!body) return;
      const rows = Array.from(body.rows);
      const keyed = rows.map(tr=>({{tr, v: cellValue(tr.cells[ci])}}));
      const allNum = keyed.every(k=>!isNaN(k.v));
      if (!allNum) return;                       // leave non-numeric tables alone
      keyed.sort((a,b)=> asc ? a.v-b.v : b.v-a.v);
      keyed.forEach(k=>body.appendChild(k.tr));
      ths.forEach(x=>x.classList.remove('sort-asc','sort-desc'));
      th.classList.add(asc ? 'sort-asc' : 'sort-desc');
      asc = !asc;
    }};
    th.addEventListener('click', run);
    th.addEventListener('keydown', e=>{{ if(e.key==='Enter'||e.key===' '){{e.preventDefault();run();}} }});
  }});
}});
</script></body></html>"""


def main():
    snap = json.loads(SNAP.read_text(encoding="utf-8"))
    md = build(snap)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md, encoding="utf-8")
    OUT_HTML.write_text(to_html(build(snap, terse=True)), encoding="utf-8")
    print(f"wrote {OUT_MD}")
    print(f"wrote {OUT_HTML}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
