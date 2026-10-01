"""render_numbered_sections.py — split the section report into numbered, per-script .md files.

WHY
---
`reports/07-09am.html` is one long document and it grows every time a
question is added. Two problems follow:

  1. There is no way to tell WHICH SCRIPT produced which block, so deciding
     what to promote into the HTML means re-reading the whole thing.
  2. An edit to one block risks silently changing another.

So this writes ONE .md per report section, numbered `01_`, `02_`, ... in the
SAME ORDER the sections appear in the HTML, and each file is named after the
script that produced it. The order and the names are not guesses: they are read
out of the report itself.

NUMBERS MATCH THE HTML BY CONSTRUCTION
--------------------------------------
`render_report.py` already tags every section with an ordering key that it
then strips before writing, e.g.

    L.append("## [p4] 7. Pre-existing 07-09am tools (per session)")

`_reorder()` sorts on that key and rewrites the heading back to `## 7. ...`,
which is why the key is absent from the published report. The result is that
the SORTED ORDER of the output is the only ordering information that survives.

This reads the finished `07-09am.md`, which is already in that final order, and
numbers the sections by position. There is no second source of truth and no
hardcoded order list to drift out of sync.

    run render_report.py            -> reports/07-09am.md   (numbered order)
    run render_numbered_sections.py -> reports/sections/*.md (one per section)

WHAT EACH OUTPUT FILE CONTAINS
------------------------------
A preamble naming the producing script, the evidence it reads, and how to
regenerate it, followed by that section's Markdown verbatim.

    python render_numbered_sections.py
    python render_numbered_sections.py --check      # list the manifest only
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE / "reports" / "07-09am.md"
OUTDIR = HERE / "reports" / "sections"

#: report section number -> (producing script, evidence, how to regenerate)
#:
#: Keys are matched on the leading token of the `## ` heading, e.g. a heading
#: of "## 3. Where bull / bear ..." matches key "3.". A heading with no entry
#: here is reported as UNATTRIBUTED rather than being assigned a plausible-
#: looking script, because a wrong attribution is worse than an obvious gap.
SOURCES: dict[str, tuple[str, str, str]] = {
    "1.": ("scan_07_09am.py",
           "findings/07-09am_scan.json",
           "python scan_07_09am.py"),
    "2.": ("scan_07_09am.py",
           "findings/07-09am_scan.json",
           "python scan_07_09am.py"),
    "3.": ("scan_07_09am.py",
           "findings/07-09am_scan.json",
           "python scan_07_09am.py"),
    "3b.": ("shared/spike_recurrence.py via scan_07_09am.py",
            "findings/07-09am_scan.json",
            "python scan_07_09am.py"),
    "4.": ("scan_07_09am.py",
           "findings/07-09am_scan.json",
           "python scan_07_09am.py"),
    "5.": ("scan_07_09am.py",
           "findings/07-09am_scan.json",
           "python scan_07_09am.py"),
    "6.": ("render_report.py",
           "findings/07-09am_scan.json",
           "python render_report.py"),
    "7.": ("event_french_market_v4.py + volume_filter_scanner.py",
           "live tool output (per session, not a snapshot)",
           "python event_french_market_v4.py --date YYYY-MM-DD"),
    "Consumption": ("shared/consumption.py via scan_07_09am.py",
                    "findings/07-09am_scan.json",
                    "python scan_07_09am.py"),
    "How to read": ("render_report.py",
                    "none — narrative",
                    "edit render_report.py"),
}


def _slug(text: str, limit: int = 40) -> str:
    """A short, stable, readable filename fragment.

    The limit is deliberate: a filename that wraps in a terminal is a filename
    nobody can read aloud or diff comfortably, and these names exist to be
    scanned, not admired.
    """
    s = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    if not s:
        return "section"
    if len(s) <= limit:
        return s
    # cut on a word boundary rather than mid-word
    cut = s[:limit].rsplit("_", 1)[0]
    return (cut or s[:limit]).rstrip("_") or "section"


def split_sections(md: str) -> tuple[list[str], list[tuple[str, list[str]]]]:
    """Return (preamble, [(heading, body_lines)]) in the report's own order."""
    preamble: list[str] = []
    sections: list[tuple[str, list[str]]] = []
    cur_head: str | None = None
    cur_body: list[str] = []
    for line in md.splitlines():
        if line.startswith("## "):
            if cur_head is not None:
                sections.append((cur_head, cur_body))
            cur_head = line[3:].strip()
            cur_body = [line]
        elif cur_head is None:
            preamble.append(line)
        else:
            cur_body.append(line)
    if cur_head is not None:
        sections.append((cur_head, cur_body))
    return preamble, sections


def attribute(head: str) -> tuple[str, str, str] | None:
    """Which script produced this section? None when unknown.

    Matching is on the section NUMBER, not on prose. The report's own numbers
    ("3b.") are stable identifiers inside the generator, so keying on them
    cannot drift the way matching a sentence can. Prose keys are matched only
    as a whole-word prefix so "How to read" cannot swallow a future
    "How to read the volume table".
    """
    h = head.strip().lower()
    # numeric first: "3b." must win over "3." -- longest numeric key wins
    numeric = sorted((k for k in SOURCES if k[0].isdigit()), key=len, reverse=True)
    for key in numeric:
        if h.startswith(key.lower()):
            return SOURCES[key]
    for key, val in SOURCES.items():
        if key[0].isdigit():
            continue
        if h.startswith(key.lower()):
            return val
    return None


def render_one(idx: int, head: str, body: list[str], total: int) -> tuple[str, str]:
    """Build (filename, content) for one section."""
    src = attribute(head)
    label = head.split(".")[0].strip() if "." in head[:4] else head
    slug = _slug(head)

    if src is None:
        script = evidence = regen = "**UNATTRIBUTED** — add it to SOURCES in render_numbered_sections.py"
    else:
        script, evidence, regen = src

    # number, then the script that produced it, then a short title.
    # "shared/x.py via scan.py" -> "shared_x" : the consumer is the scanner,
    # already named by the section, so naming it twice is noise.
    owner = re.split(r"\s+via\s+|\s*\+\s*", script)[0]
    owner_tok = _slug(owner.replace(".py", "").replace("/", "_"), 22)
    # the section's own number is already the prefix -- drop it from the title
    title = _slug(re.sub(r"^[0-9]+[a-z]?[.]\s*", "", head), 44)
    name = f"{idx:02d}_{owner_tok}__{title}.md"

    bar = "─" * 66
    hdr = [
        f"# [{idx:02d}/{total:02d}] {head}",
        "",
        "| | |",
        "|---|---|",
        f"| **Section** | `{idx:02d}` of `{total:02d}` — same position in `reports/07-09am.html` |",
        f"| **Produced by** | `{script}` |",
        f"| **Evidence** | `{evidence}` |",
        f"| **Regenerate** | `{regen}` |",
        f"| **Split at** | {datetime.now(timezone.utc).isoformat()} |",
        "",
        f"{bar}",
        "",
    ]
    return name, "\n".join(hdr + body).rstrip() + "\n"


def build() -> tuple[list[dict], list[str]]:
    """Return (manifest, problems)."""
    if not REPORT.exists():
        return [], [f"{REPORT} is missing — run render_report.py first"]

    md = REPORT.read_text(encoding="utf-8")
    _, sections = split_sections(md)

    problems: list[str] = []
    manifest: list[dict] = []
    total = len(sections)

    for i, (head, body) in enumerate(sections, start=1):
        name, content = render_one(i, head, body, total)
        if attribute(head) is None:
            problems.append(f"section {i:02d} '{head[:48]}' is UNATTRIBUTED")
        manifest.append({
            "n": i, "heading": head, "file": name,
            "source": (attribute(head) or ("UNATTRIBUTED", "", ""))[0],
            "bytes": len(content.encode("utf-8")),
        })

    return manifest, problems


def write(manifest: list[dict]) -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    md = REPORT.read_text(encoding="utf-8")
    _, sections = split_sections(md)

    # rebuild each file from the same source so the two never diverge
    for (i, (head, body)) in enumerate(sections, start=1):
        name, content = render_one(i, head, body, len(sections))
        (OUTDIR / name).write_text(content, encoding="utf-8")

    stale = [p.name for p in OUTDIR.glob("*.md")
             if p.name not in {m["file"] for m in manifest}]
    for s in stale:
        (OUTDIR / s).unlink()

    (OUTDIR / "_manifest.json").write_text(
        json.dumps({
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_report": "reports/07-09am.md",
            "html": "reports/07-09am.html",
            "n_sections": len(manifest),
            "sections": manifest,
        }, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="numbered per-script report sections")
    ap.add_argument("--check", action="store_true",
                    help="list the manifest and any unattributed sections; write nothing")
    a = ap.parse_args()

    manifest, problems = build()

    print(f"{'#':>3}  {'section':52}  source")
    print("-" * 100)
    for m in manifest:
        print(f"{m['n']:>3}  {m['heading'][:52]:52}  {m['source']}")

    if a.check:
        if problems:
            print("\n[check] FAILED")
            for p in problems:
                print(f"  - {p}")
            return 2
        print("\n[check] OK — every section is attributed to a script")
        return 0

    write(manifest)

    if problems:
        print(f"\n[warn] {len(problems)} unattributed section(s):")
        for p in problems:
            print(f"  - {p}")
    print(f"\nwrote {len(manifest)} files -> {OUTDIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())