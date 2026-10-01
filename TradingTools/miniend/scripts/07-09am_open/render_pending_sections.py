"""render_pending_sections.py — numbered PENDING report sections.

WHAT THIS IS FOR
----------------
`reports/07-09am.html` is the finished report. It grows by hand: someone
decides a new block of evidence is worth including, edits the generator, and
the HTML is rebuilt.

The problem is knowing what is ALREADY in there. Six other reports in this
section hold real evidence that is not in the HTML, and re-reading the HTML to
check is exactly how a table gets added twice.

So this produces a worklist:

    sections/  = the sections NOT yet in the HTML, numbered, one file each,
                 each naming the script that produced it and where it belongs.

Already-promoted content is NOT thrown away. It is written to `sections/90_already_in_html/`
as a reference appendix, so the same table never gets proposed for a second
time but can still be read in one place.

    python render_pending_sections.py           # write the worklist
    python render_pending_sections.py --check   # list it, write nothing
    python render_pending_sections.py --include-promoted
                                             # also split the HTML into 01_..10_

HOW "IS IT IN THE HTML?" IS DECIDED
-----------------------------------
By section identity, not by guessing at prose. Each report section carries an
explicit key in IDENTS below. A section whose key is the same as one already
in the HTML is PROMOTED -- it is not a candidate again. A section whose key is
not in the HTML is PENDING.

A key with no IDENTS entry is reported UNKNOWN and is NOT proposed for
promotion, because an unattributed block is not a decision the reader can make.
Add it to IDENTS and the next run classifies it.

STATUS column
-------------
    PENDING   not in the HTML yet -> decide whether to add it
    PARTIAL   some rows already there -> add only what is missing
    PROMOTED  already in the HTML -> reference only, never propose again

`--check` exits 2 on any UNKNOWN section, because an unclassified section means
the worklist is not trustworthy.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORTS = HERE / "reports"
HTML_MD = REPORTS / "07-09am.md"          # the markdown the .html is built from
OUTDIR = REPORTS / "sections"
PROMOTED_DIR = "90_already_in_html"

#: report file -> (label, producing script, evidence)
REPORT_SOURCES: dict[str, tuple[str, str, str]] = {
    "reports/07-09am_changes.md":
        ("detect_changes.py", "findings/07-09am_scan.prev.json vs current",
         "detect_changes.py"),
    "reports/07-09am_pre_london.md":
        ("event_french_market_v4.py", "live tool output (raw JSON dump)",
         "event_french_market_v4.py --date YYYY-MM-DD"),
    "reports/07-09am_tool_event_french_market_v4__per_session.md":
        ("event_french_market_v4.py", "findings/07-09am_tools_study.json",
         "render_tools_report.py"),
    "reports/07-09am_tool_volume_filter_scanner__cross_day_volume.md":
        ("volume_filter_scanner.py", "findings/07-09am_tools_study.json",
         "render_tools_report.py"),
    "report_start_of_hour.md":
        ("scan_start_of_hour.py + render_start_of_hour_report.py",
         "findings/start_of_hour.json", "render_start_of_hour_report.py"),
    "report_start_of_hour_all_sections.md":
        ("scan_start_of_hour.py + render_all_sections_report.py",
         "findings/start_of_hour_all.json", "render_all_sections_report.py"),
}

#: normalised section title -> status. Titles are matched loosely on the leading
#: words, so a rewording of a subtitle does not reclassify a section as pending.
#: ANY title absent from this table is UNKNOWN.
IDENTS: dict[str, str] = {
    # ---- already promoted into 07-09am.html ----
    "1. where both happen": "PROMOTED",
    "2. where volume spikes tend to happen": "PROMOTED",
    "3. where bull / bear": "PROMOTED",
    "3b. volume recurrence": "PROMOTED",
    "4. half measure — volume spike": "PROMOTED",
    "5. half measure — price move": "PROMOTED",
    "6. what this does and does not say": "PROMOTED",
    "7. pre-existing 07–09am tools": "PROMOTED",
    "consumption": "PROMOTED",
    "how to read this report": "PROMOTED",

    # ---- evidence that exists but is NOT in the HTML yet ----
    "verdict at a glance": "PENDING",
    "1. the anchor-tolerance ladder": "PENDING",
    "2. linking the coin flip to volume": "PENDING",
    "3. what happens after the event": "PENDING",
    "4. leg count": "PENDING",
    "5. the pre-anchor padding": "PENDING",
    "6. per-day raw rows": "PENDING",
    "7. limits — read before quoting": "PENDING",
    "1. coverage": "PENDING",
    "2. tolerance ladder, all six anchors": "PENDING",
    "3. do the hours relate to each other": "PENDING",
    "4. the one contrast that is real": "PENDING",
    "5. per-anchor detail": "PENDING",
    "6. limits": "PENDING",
    "method and denominators": "PENDING",
    "recurring spike areas": "PENDING",
    "how to read this": "PENDING",
    "pre-london scanner — 06:45": "PENDING",
    "what each tool measures": "PENDING",
    "interpretation limits": "PENDING",
    "interpretation rules": "PENDING",
    "event totals": "PENDING",
    "clusters": "PENDING",

    # the raw pre-London dump has no '## ' sections at all, so the splitter
    # synthesises one block for it. Its whole content is the tool's verbatim
    # JSON and by definition NONE of it is in the HTML.
    "event_french_market_v4.py (whole report)": "PENDING",
}


def norm(t: str) -> str:
    t = t.lower().replace("—", "-").replace("–", "-")
    t = re.sub(r"[^a-z0-9 /.-]+", "", t)
    return re.sub(r"\s+", " ", t).strip()


def ident_key(title: str) -> str | None:
    """Longest IDENTS key that this title starts with, else None."""
    n = norm(title)
    best = None
    for key in IDENTS:
        k = norm(key)
        if n.startswith(k) or k in n:
            if best is None or len(k) > len(norm(best)):
                best = key
    return best


def split_sections(md: str) -> tuple[str, list[tuple[str, list[str]]]]:
    preamble: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    head: str | None = None
    body: list[str] = []
    for line in md.splitlines():
        if line.startswith("## "):
            if head is not None:
                sections.append((head, body))
            head, body = line[3:].strip(), [line]
        elif head is None:
            preamble.append(line)
        else:
            body.append(line)
    if head is not None:
        sections.append((head, body))
    return "\n".join(preamble), sections


def _slug(s: str, limit: int = 44) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    if not s:
        return "section"
    if len(s) <= limit:
        return s
    return (s[:limit].rsplit("_", 1)[0] or s[:limit]).rstrip("_") or "section"


def _is_sep(line: str) -> bool:
    """A Markdown table separator, with or without alignment colons."""
    return bool(re.fullmatch(r"[|\-:\s]+", line)) and "-" in line


def _is_sep(line: str) -> bool:
    """A Markdown table separator, with or without alignment colons.

    The ':' matters: `|---|---:|` is still a separator. A character-set test
    like set(line) <= set("|- ") returns False for it, and the separator was
    then counted as evidence -- which "matched" any other table in the HTML and
    manufactured overlap that did not exist.
    """
    return bool(re.fullmatch(r"[|\-:\s]+", line)) and "-" in line


def _rows(body: list[str]) -> list[str]:
    """DATA table rows -- headers and separators excluded.

    A row is a HEADER when the previous line is not a table row (so this row
    opens a block) or when the next line is a separator. Otherwise it is DATA.

    Two things this deliberately does NOT do:

    * A blank line does not end a Markdown table. Two tables may abut, and
      "first row of the block wins" would then count the second table's
      header as a measurement.
    * The separator itself is never data. `|---|---:|` contains ':', so a
      character-set test admits it -- and it then "matched" any other table
      in the HTML, inventing overlap that was never there.
    """
    # A run of pipe rows with no separator anywhere is NOT a Markdown table --
    # it is prose that happens to contain pipes. Without this, such a block
    # reports its second row onward as measurements and fabricates overlap.
    if not any(_is_sep(l) for l in body):
        return []

    rows: list[str] = []
    for n, line in enumerate(body):
        if not line.startswith("|") or _is_sep(line):
            continue
        prev = body[n - 1] if n else ""
        nxt = body[n + 1] if n + 1 < len(body) else ""

        # A row is a header when a separator FOLLOWS it, or when nothing
        # table-shaped precedes it. "Nothing table-shaped" must count a
        # separator as table-shaped: after `|---|---|` the next row is the
        # table's FIRST DATA ROW, not a header, and treating it as a header
        # silently discarded one measurement per table.
        prev_is_tableish = prev.startswith("|")
        followed_by_sep = nxt.startswith("|") and _is_sep(nxt)
        if followed_by_sep or not prev_is_tableish:
            continue                              # header
        rows.append(line)
    return rows


def _in_html(body: list[str]) -> tuple[int, int]:
    """(rows already in the HTML, total rows) -- a PARTIAL signal only."""
    html = norm(HTML_MD.read_text(encoding="utf-8")) if HTML_MD.exists() else ""
    rows = _rows(body)
    return sum(1 for r in rows if norm(r) in html), len(rows)


def build() -> tuple[dict, list[str]]:
    if not HTML_MD.exists():
        return {"sections": []}, [f"{HTML_MD} is missing — run render_report.py first"]

    entries: list[dict] = []
    problems: list[str] = []

    for rel, (label, evidence, regen) in REPORT_SOURCES.items():
        path = HERE / rel
        if not path.exists():
            problems.append(f"{rel}: missing")
            continue
        _, sections = split_sections(path.read_text(encoding="utf-8"))
        if not sections:
            # a report with no '## ' sections (the raw JSON dump) is one block
            sections = [(f"{label} (whole report)", ["## " + label])]

        for title, body in sections:
            key = ident_key(title)
            status = IDENTS.get(key, "UNKNOWN") if key else "UNKNOWN"
            if status == "UNKNOWN":
                problems.append(
                    f"{rel} :: '{title[:46]}' is UNKNOWN — add it to IDENTS in "
                    "render_pending_sections.py")
            dup, total = _in_html(body)
            if status == "PENDING" and total and dup == total:
                status = "PROMOTED"      # every row is already there
            elif status == "PENDING" and dup:
                status = "PARTIAL"
            entries.append({
                "report": rel, "title": title, "status": status,
                "source": label, "evidence": evidence, "regenerate": regen,
                "rows": total, "rows_in_html": dup,
                "_body": body,
            })

    entries.sort(key=lambda e: (e["status"] != "PENDING", e["status"],
                                e["report"], e["title"]))
    for i, e in enumerate(entries, 1):
        e["n"] = i
    return {"generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "html_source": "reports/07-09am.md",
            "n_sections": len(entries),
            "sections": entries}, problems


def _filename(e: dict) -> str:
    owner = re.split(r"\s+via\s+|\s*\+\s*", e["source"])[0]
    return f"{e['n']:02d}_{_slug(owner.replace('.py', ''), 22)}__{_slug(e['title'])}.md"


def write(doc: dict) -> list[str]:
    written: list[str] = []
    OUTDIR.mkdir(parents=True, exist_ok=True)

    pending = [e for e in doc["sections"] if e["status"] in ("PENDING", "PARTIAL")]
    promoted = [e for e in doc["sections"] if e["status"] == "PROMOTED"]

    for e in pending:
        body = "\n".join(e["_body"]).rstrip()
        status = ("**PARTIAL** — some rows are already in the HTML; add only the "
                  "missing ones." if e["status"] == "PARTIAL" else
                  "**PENDING** — not in the HTML yet.")
        hdr = [
            f"# [{e['n']:02d}] {e['title']}", "",
            f"> {status}", "",
            f"- **Produced by:** `{e['source']}`",
            f"- **Evidence:** `{e['evidence']}`",
            f"- **Regenerate:** `{e['regenerate']}`",
            f"- **Source report:** `{e['report']}`",
            f"- **Already in HTML:** {e['rows_in_html']} of {e['rows']} table rows",
            "", "---", "",
        ]
        (OUTDIR / _filename(e)).write_text("\n".join(hdr) + body + "\n",
                                          encoding="utf-8")
        written.append(_filename(e))

    # promoted content: kept readable, kept out of the proposal list
    pdir = OUTDIR / PROMOTED_DIR
    if promoted:
        pdir.mkdir(parents=True, exist_ok=True)
        for e in promoted:
            body = "\n".join(e["_body"]).rstrip()
            hdr = [f"# {e['title']}", "",
                   "> **ALREADY IN `reports/07-09am.html`.** Reference only — "
                   "do not propose this for the HTML again.", "",
                   f"- **Produced by:** `{e['source']}`",
                   f"- **Source report:** `{e['report']}`", "", "---", ""]
            (pdir / _filename(e)).write_text("\n".join(hdr) + body + "\n",
                                             encoding="utf-8")

    keep = set(written) | {f for f in [n for n in
             [p.name for p in pdir.glob("*.md")]]} if promoted else set(written)
    for p in OUTDIR.glob("*.md"):
        if p.name not in keep:
            p.unlink()

    manifest = {
        "generated_at_utc": doc["generated_at_utc"],
        "html_source": doc["html_source"],
        "n_sections": doc["n_sections"],
        "counts": {s: sum(1 for e in doc["sections"] if e["status"] == s)
                   for s in ("PENDING", "PARTIAL", "PROMOTED", "UNKNOWN")},
        # the filename MUST be stored, not recomputed by the reader: the
        # consistency check verifies the listed file exists, and a manifest
        # without it makes that check impossible rather than merely strict.
        "sections": [dict({k: v for k, v in e.items() if k != "_body"},
                          file=_filename(e))
                     for e in doc["sections"]],
    }
    (OUTDIR / "_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return written


def main() -> int:
    ap = argparse.ArgumentParser(
        description="numbered PENDING report sections, with promoted content demoted")
    ap.add_argument("--check", action="store_true",
                    help="list the worklist; write nothing; exit 2 on UNKNOWN")
    a = ap.parse_args()

    doc, problems = build()
    secs = doc["sections"]

    print(f"{'#':>3}  {'status':9} {'in-HTML':>9}  source report / section")
    print("-" * 104)
    for e in secs:
        print(f"{e['n']:>3}  {e['status']:9} {e['rows_in_html']:>4}/{e['rows']:<4}  "
              f"{e['report'].split('/')[-1][:34]:34} :: {e['title'][:32]}")

    counts = {s: sum(1 for e in secs if e["status"] == s)
              for s in ("PENDING", "PARTIAL", "PROMOTED", "UNKNOWN")}

    if a.check:
        if problems:
            print("\n[check] FAILED")
            for p in problems:
                print(f"  - {p}")
            return 2
        print(f"\n[check] OK — {counts['PENDING']} pending, "
              f"{counts['PARTIAL']} partial, {counts['PROMOTED']} already in HTML")
        return 0

    written = write(doc)
    for p in problems:
        print(f"  [warn] {p}")
    print(f"\nwrote {len(written)} pending section file(s) -> {OUTDIR}")
    print(f"      promoted content -> {OUTDIR / PROMOTED_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())