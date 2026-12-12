#!/usr/bin/env python
"""`report_html` renderer — the section ENTRY PAGE: 11 chapters + chart.

Registered as `RENDERERS["report_html"]` in `run_section.py`, last in the chain
so the markdown renderer has already written its file. Writes exactly ONE file:

    reports/1-230pm.html

Inputs are read-only:
    reports/1-230pm.md            (11 `## ` chapters)
    the chart figure, rebuilt by the existing builders (no SQL lives here)

Formatting only. Every number in the page is copied from the source markdown
or drawn by the existing chart builder; nothing is recomputed in this layer.

Usage:
    python chart/render_report_html.py
    python chart/render_report_html.py --plotly cdn
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent                  # .../1-230pm_open/chart
SECTION = HERE.parent                                   # .../1-230pm_open
# scripts/shared lives two levels up from chart/: .../scripts/shared
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

import build_1230_chart  # noqa: E402
import build_section_chart  # noqa: E402
from shared import population  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))  # v2 root: _paths.py
import _paths  # noqa: E402

DB = str(_paths.REPLAY_DB)
MAIN_MD = SECTION / "reports" / "1-230pm.md"
OUT_HTML_NAME = "1-230pm.html"
OUT_HTML = SECTION / "reports" / OUT_HTML_NAME

TITLE = "1-230pm Open - review report (8 chapters)"
BANNER = "CHART SECTION UNDER REDESIGN — tables below are current; chart moves to a standalone uniform file (see docs/WIP_CHART_REDESIGN.md)"
EXPECTED_H2 = 8

#: plotly.js delivery for `render()`. Default is "cdn" — the inline mode embeds
#: the full 4.7 MB plotly bundle and produced exactly the 4.9 MB blob the plan
#: forbids. `main(--plotly inline)` overrides it for an offline page.
PLOTLY_MODE = "cdn"

X0_MIN, X1_MIN = 780, 870   # 13:00-14:30 UTC, minutes of day


# --------------------------------------------------------------------------
# markdown -> html (only the subset measured in the two source files)
# --------------------------------------------------------------------------
_CODE = re.compile(r"`([^`]+)`")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_DELIM = re.compile(r"^:?-{3,}:?$")


def _prose(s: str) -> str:
    """Inline formatting outside code spans: links then bold."""
    s = _LINK.sub(
        lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), s
    )
    return _BOLD.sub(r"<strong>\1</strong>", s)


def inline_md(text: str) -> str:
    """Escape, then pair backtick spans, then format prose between them.

    Backticks are paired with one regex - never replaced one-by-one, which
    would turn every stray tick into an unclosed <code>.
    """
    esc = html.escape(text)
    out, pos = [], 0
    for m in _CODE.finditer(esc):
        out.append(_prose(esc[pos:m.start()]))
        out.append("<code>%s</code>" % m.group(1))
        pos = m.end()
    out.append(_prose(esc[pos:]))
    return "".join(out)


def _cells(line: str) -> list[str]:
    st = line.strip()
    if st.startswith("|"):
        st = st[1:]
    if st.endswith("|"):
        st = st[:-1]
    return [c.strip() for c in st.split("|")]


def _align_class(cell: str) -> str:
    cell = cell.strip()
    if cell.startswith(":") and cell.endswith(":"):
        return "cen"
    if cell.endswith(":"):
        return "num"
    return ""


def _cell_class(text: str, align: str) -> str:
    cls = []
    if align:
        cls.append(align)
    # Long cells (e.g. the recurrence date list) must be allowed to wrap;
    # the base table style keeps every cell on one line.
    if len(text) > 60:
        cls.append("wrap")
    return (' class="%s"' % " ".join(cls)) if cls else ""


def _table(rows: list[list[str]]) -> str:
    header = rows[0]
    has_delim = len(rows) > 1 and all(_DELIM.match(c) for c in rows[1]) and rows[1]
    aligns = [_align_class(c) for c in rows[1]] if has_delim else []
    body = rows[2:] if has_delim else rows[1:]

    def align_for(j: int) -> str:
        return aligns[j] if j < len(aligns) else ""

    head = "".join(
        "<th%s>%s</th>" % (_cell_class(_plain(c), align_for(j)), inline_md(c))
        for j, c in enumerate(header)
    )
    out = ['<div class="tablewrap"><table><thead><tr>%s</tr></thead><tbody>' % head]
    for row in body:
        tds = "".join(
            "<td%s>%s</td>" % (_cell_class(_plain(c), align_for(j)), inline_md(c))
            for j, c in enumerate(row)
        )
        out.append("<tr>%s</tr>" % tds)
    out.append("</tbody></table></div>")
    return "\n".join(out)


def _plain(text: str) -> str:
    """Cell text with markdown markers removed, for length tests only."""
    return _CODE.sub(r"\1", _BOLD.sub(r"\1", text))


def _ul(items: list[tuple[int, str]]) -> str:
    """Nested list from (indent, text) pairs; 2-space bullets nest."""
    root: list[dict] = []
    stack: list[tuple[int, list]] = [(-1, root)]
    for indent, text in items:
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()
        node = {"text": text, "children": []}
        stack[-1][1].append(node)
        stack.append((indent, node["children"]))

    def emit(nodes: list[dict]) -> str:
        parts = ["<ul>"]
        for nd in nodes:
            kids = emit(nd["children"]) if nd["children"] else ""
            parts.append("<li>%s%s</li>" % (inline_md(nd["text"]), kids))
        parts.append("</ul>")
        return "".join(parts)

    return emit(root)


def _is_block(st: str) -> bool:
    return (
        st.startswith("#")
        or st.startswith("|")
        or st.startswith("> ")
        or st.startswith("- ")
        or st == "---"
    )


def render_blocks(lines: list[str], *, h1_kind: str = "h1") -> str:
    out: list[str] = []
    i, n = 0, len(lines)
    while i < n:
        st = lines[i].strip()
        if not st:
            i += 1
            continue

        if st.startswith("|") and st.endswith("|"):
            rows = []
            while i < n:
                cand = lines[i].strip()
                if not (cand.startswith("|") and cand.endswith("|")):
                    break
                rows.append(_cells(cand))
                i += 1
            out.append(_table(rows))
            continue

        if st.startswith("### "):
            out.append("<h3>%s</h3>" % inline_md(st[4:]))
            i += 1
            continue

        if st.startswith("## "):
            out.append("<h2>%s</h2>" % inline_md(st[3:]))
            i += 1
            continue

        if st.startswith("# "):
            text = inline_md(st[2:])
            if h1_kind == "part-title":
                out.append('<div class="part-title">%s</div>' % text)
            else:
                out.append("<h1>%s</h1>" % text)
            i += 1
            continue

        if st.startswith("> "):
            quote = []
            while i < n and lines[i].strip().startswith("> "):
                quote.append(inline_md(lines[i].strip()[2:]))
                i += 1
            out.append(
                "<blockquote>%s</blockquote>"
                % "".join("<p>%s</p>" % q for q in quote)
            )
            continue

        if st == "---":
            out.append("<hr>")
            i += 1
            continue

        if st.startswith("- "):
            items: list[tuple[int, str]] = []
            while i < n:
                raw = lines[i]
                cand = raw.strip()
                if not cand.startswith("- "):
                    break
                indent = len(raw) - len(raw.lstrip(" "))
                items.append((indent, cand[2:].strip()))
                i += 1
            out.append(_ul(items))
            continue

        para = []
        while i < n:
            cand = lines[i].strip()
            if not cand or _is_block(cand):
                break
            para.append(cand)
            i += 1
        if para:
            out.append("<p>%s</p>" % inline_md(" ".join(para)))
        else:                       # defensive: never spin on one line
            i += 1

    return "\n".join(out)


# --------------------------------------------------------------------------
# page
# --------------------------------------------------------------------------
CSS = """
:root{--fg:#1a1d21;--mut:#6b7280;--bd:#e5e7eb;--bg:#fff;--acc:#2563eb;
      --up:#059669;--dn:#dc2626;--chip:#f3f4f6;--warnbg:#fffbeb;--warn:#b45309;
      --badbg:#fef2f2;--bad:#b91c1c;--table-bg:#08090a;--table-fg:#e5e7eb}
@media(prefers-color-scheme:dark){:root{--fg:#e5e7eb;--mut:#9ca3af;
      --bd:#374151;--bg:#0f1115;--acc:#60a5fa;--chip:#1f2937;
      --warnbg:#2a1f08;--warn:#fbbf24;--badbg:#2a1215;--bad:#f87171;
      --table-bg:#08090a;--table-fg:#e5e7eb}}
*{box-sizing:border-box}
body{font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,system-ui,sans-serif;
     color:var(--fg);background:var(--bg);max-width:1180px;margin:0 auto;padding:2.5rem 1.5rem}
h1{font-size:1.9rem;letter-spacing:-.02em;margin:0 0 .3rem;font-weight:650}
/* sticky-ish: the reader scrolls a long table and keeps the chapter name. */
h2{font-size:1.15rem;margin:2.4rem 0 .8rem;padding:.45rem 0 .4rem;
   border-bottom:2px solid var(--bd);font-weight:620;position:sticky;top:0;
   background:var(--bg);z-index:3}
h3{font-size:1rem;margin:1.7rem 0 .6rem;font-weight:620;color:var(--mut)}
p{margin:.6rem 0}
a{color:var(--acc)}
code{background:var(--chip);padding:.12rem .35rem;border-radius:4px;
     font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.87em}
strong{color:var(--fg)}
hr{border:0;border-top:1px solid var(--bd);margin:2rem 0}
blockquote{margin:1rem 0;padding:.7rem 1rem;background:var(--chip);
           border-left:3px solid var(--acc);border-radius:0 6px 6px 0;
           color:var(--mut);font-size:.92rem}
blockquote p{margin:.2rem 0}
.tablewrap{overflow-x:auto;margin:.9rem 0 1.4rem}
table{border-collapse:separate;border-spacing:0;width:100%;margin:0;
      font-size:.9rem;font-variant-numeric:tabular-nums;
      box-shadow:0 1px 2px rgba(0,0,0,.05);border-radius:8px;overflow:hidden}
th,td{padding:.5rem .7rem;border-bottom:1px solid var(--bd);
      white-space:nowrap;vertical-align:middle;text-align:left}
/* Alignment comes from the markdown delimiter row (`---:` -> right), not
   from a fixed column index: the tables here have different column counts,
   so position 6 is numeric in one table and a label in the next. */
th.num,td.num{text-align:right}
th.cen,td.cen{text-align:center}
th.wrap,td.wrap{white-space:normal;min-width:20rem}
thead th{background:var(--chip);font-weight:620;font-size:.78rem;
         text-transform:uppercase;letter-spacing:.05em;color:var(--mut);
         border-bottom:1px solid var(--bd)}
tbody tr:last-child td{border-bottom:none}
tbody tr:nth-child(even){background:color-mix(in srgb,var(--chip) 45%,transparent)}
tbody tr:hover{background:color-mix(in srgb,var(--acc) 9%,transparent)}
ul{padding-left:1.2rem;margin:.6rem 0}
li{margin:.35rem 0}
ul ul{margin:.2rem 0}
/* ---- review chrome ---- */
.banner{display:flex;align-items:center;gap:.55rem;background:var(--badbg);
        color:var(--bad);border-left:5px solid var(--bad);border-radius:0 6px 6px 0;
        padding:.65rem 1rem;margin:0 0 1.8rem;font-weight:650;font-size:.9rem;
        letter-spacing:.03em}
.part-title{margin:3rem 0 1.2rem;padding:.45rem 0 .45rem .9rem;
        border-left:5px solid var(--warn);background:var(--warnbg);color:var(--fg);
        font-size:1.35rem;font-weight:650;letter-spacing:-.01em}
.chart-wrap{border:1px solid var(--bd);border-radius:8px;overflow:hidden;background:#08090a}
.table-section{background:var(--table-bg);color:var(--table-fg);border-radius:8px;padding:1.2rem;margin-top:1.6rem;overflow-x:auto}
.table-section h2,.table-section h3,.table-section p,.table-section ul,.table-section li{color:var(--table-fg)}
.table-section a{color:var(--acc)}
.table-section table{border-color:var(--bd)}
.table-section th, .table-section td{border-bottom-color:var(--bd)}
.table-section tbody tr:nth-child(even){background:color-mix(in srgb,var(--table-fg) 8%,transparent)}
.table-section tbody tr:hover{background:color-mix(in srgb,var(--acc) 9%,transparent)}
.table-section code{background:rgba(255,255,255,0.08);color:var(--table-fg)}
.toolbar{margin:3rem 0 1rem;padding-top:1.4rem;border-top:1px solid var(--bd)}
#filter{width:100%;max-width:340px;padding:.5rem .7rem;margin:.5rem 0 1rem;
        border:1px solid var(--bd);border-radius:7px;background:var(--bg);
        color:var(--fg);font:inherit;font-size:.9rem}
#sorthelp{color:var(--mut);font-size:.85rem;margin:-.6rem 0 1.2rem}
#sorthelp code{background:var(--chip);padding:.1rem .3rem;border-radius:4px;
  font-family:ui-monospace,Menlo,monospace;font-size:.9em}
th.sortable{cursor:pointer;user-select:none;position:relative;padding-right:1.1rem}
th.sortable:hover{color:var(--acc)}
th.sortable:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
th.sortable::after{content:"\\21C5";opacity:.28;font-size:.85em;margin-left:.35rem}
th.sortable.sort-asc::after{content:"\\2191";opacity:1;color:var(--acc)}
th.sortable.sort-desc::after{content:"\\2193";opacity:1;color:var(--acc)}
"""

TOOLBAR = """<div class="toolbar">
<input id="filter" placeholder="filter rows, e.g. 09:  " autocomplete="off">
<div id="sorthelp">Click any column header to sort. Click again to reverse.
Numeric columns sort by value; <code>n/days</code> sorts on the numerator.</div>
</div>"""

JS = """
const q = document.getElementById('filter');
if (q) {
  q.addEventListener('input', () => {
    const v = q.value.trim().toLowerCase();
    document.querySelectorAll('tbody tr').forEach(tr => {
      tr.style.display = (!v || tr.textContent.toLowerCase().includes(v)) ? '' : 'none';
    });
  });
}

// ---- column sorting -------------------------------------------------------
// Numeric-aware so "10/17" ranks above "8/17" and "57.7" above "15.6".
// A cell carrying data-sort is authoritative. Non-numeric cells are left
// unsorted (the click is a no-op) rather than throwing.
function cellValue(td) {
  if (!td) return NaN;
  const forced = td.getAttribute('data-sort');
  if (forced !== null) return parseFloat(forced);
  const t = td.textContent.trim().replace(/[%,~+\\u2014]/g, '').replace(/\\s+/g, '');
  const frac = t.match(/^(-?\\d+(?:\\.\\d+)?)\\/(-?\\d+(?:\\.\\d+)?)$/);
  if (frac) return parseFloat(frac[1]);
  const first = t.match(/^(-?\\d+(?:\\.\\d+)?)/);
  return first ? parseFloat(first[1]) : NaN;
}
document.querySelectorAll('table').forEach(tbl => {
  const ths = tbl.querySelectorAll('thead th');
  ths.forEach((th, ci) => {
    th.classList.add('sortable');
    th.setAttribute('tabindex', '0');
    let asc = true;
    const run = () => {
      const body = tbl.tBodies[0];
      if (!body) return;
      const rows = Array.from(body.rows);
      if (!rows.length) return;
      const keyed = rows.map(tr => ({tr: tr, v: cellValue(tr.cells[ci])}));
      const allNum = keyed.every(k => !isNaN(k.v));
      if (!allNum) return;                 // leave mixed/text tables alone
      keyed.sort((a, b) => asc ? a.v - b.v : b.v - a.v);
      keyed.forEach(k => body.appendChild(k.tr));
      ths.forEach(x => x.classList.remove('sort-asc', 'sort-desc'));
      th.classList.add(asc ? 'sort-asc' : 'sort-desc');
      asc = !asc;
    };
    th.addEventListener('click', run);
    th.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); run(); }
    });
  });
});
"""


def plotly_tag(mode: str) -> str:
    """plotly.js exactly once: inline from the installed package, or one CDN."""
    if mode == "cdn":
        try:
            from plotly.offline import get_plotlyjs_version
            ver = get_plotlyjs_version()
        except Exception:
            ver = "3.7.0"
        return (
            '<script src="https://cdn.plot.ly/plotly-%s.min.js" charset="utf-8">'
            "</script>" % ver
        )
    from plotly.offline import get_plotlyjs
    # The bundle carries the modebar logo as an SVG template string that
    # happens to contain `<title>plotly-logomark</title>`. The page must have
    # exactly ONE <title> - the report title - so the logo's accessible label
    # is dropped from the embedded copy. Nothing else in the bundle changes.
    js = get_plotlyjs().replace("<title>plotly-logomark</title>", "")
    return "<script>%s</script>" % js


def build_page(main_md: str, fragment: str, plotly_js: str,
               *, banner: str | None = BANNER) -> str:
    tables = render_blocks(main_md.splitlines(), h1_kind="h1")
    body = [
        "<h3>Chart</h3>",
        '<div class="chart-wrap">%s</div>' % fragment,
        '<div class="table-section">%s</div>' % tables,
        TOOLBAR,
    ]
    if banner:                       # the entry page is not a review build
        body.insert(0, '<div class="banner">%s</div>' % html.escape(banner))
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<style>%s</style>
%s
</head><body>
%s
<script>%s</script>
</body></html>""" % (
        html.escape(TITLE),
        CSS,
        plotly_js,
        "\n".join(body),
        JS,
    )


def build_chart() -> tuple[str, str, dict]:
    """Rebuild the section figure with the existing builders. No SQL here."""
    conn = duckdb.connect(DB, read_only=True)
    try:
        dates, _provenance = population.usable_sessions(conn)
        dates = sorted(str(d) for d in dates)
        all_bars = build_1230_chart.load_bars(conn, dates)
    finally:
        conn.close()

    focus = max(all_bars["session_date"].astype(str).unique())
    display = all_bars[all_bars["minute"].between(X0_MIN, X1_MIN)]
    focus, fig, checks = build_section_chart.build(display, focus, spike_x=1.3)
    fragment = fig.to_html(
        full_html=False, include_plotlyjs=False, div_id="chart-panel"
    )
    return str(focus), fragment, checks


def render(event_data=None) -> str:
    """Build the entry page from the markdown report + the chart panel."""
    del event_data                # the page reads reports/, never event_data/
    if not MAIN_MD.is_file():
        raise FileNotFoundError("missing input %s" % MAIN_MD)

    main_md = MAIN_MD.read_text(encoding="utf-8")

    focus, fragment, checks = build_chart()
    page = build_page(
        main_md, fragment, plotly_tag(PLOTLY_MODE), banner=None
    )

    h2 = page.count("<h2")
    if h2 != EXPECTED_H2:
        raise RuntimeError(
            "rendered page has %d <h2>, expected %d" % (h2, EXPECTED_H2)
        )
    print("focus: %s" % focus)
    if checks.get("parsed_rows") == 0:
        print("note: recurrence table retired - 0 parsed rows, no parse-comparison possible")
    print("checks: %s" % checks)
    return page


def write(page: str, reports_dir: Path = OUT_HTML.parent, event_data=None) -> list[Path]:
    """Write the entry page into `reports/`; returns the single written path."""
    del event_data
    path = Path(reports_dir) / OUT_HTML_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")
    print("h2: %d (expected %d)" % (page.count("<h2"), EXPECTED_H2))
    print("wrote: %s" % path)
    return [path]


def main(argv=None) -> int:
    global PLOTLY_MODE
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--plotly",
        choices=("inline", "cdn"),
        default="inline",
        help="inline = embed plotly.js from the installed package (default); "
        "cdn = one <script src> instead",
    )
    args = ap.parse_args(argv)
    PLOTLY_MODE = args.plotly

    try:
        page = render()
    except FileNotFoundError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1
    except RuntimeError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 1

    write(page)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
