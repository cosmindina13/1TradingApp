"""Doc claim checker: path-like tokens in section docs must resolve to real files.

Read-only. Prints a scope line, claim counts, and one `MISSING` line per
unresolved claim. Writes nothing.

LIFTED from `09-10am_open/tools/` on 2026-11-27 (Phase 5 of the section
flatten): it is a doc auditor with no section coupling, so it now lives in
`scripts/tools/` and takes the section as an argument (or scans them all).

Rules (v4):
  * only backticked tokens that look like a real file/dir path are claims;
  * `file.py::func` -> `file.py`; `file.py:12` / `:12-14` / `:15,54-57` -> strip;
  * a token counts when it ends in a known extension, or ends with '/' AND its
    first component is a real top-level directory (or a section directory);
  * resolve against the section root, `scripts/`, sibling sections, `miniend/`,
    the repo root, and the section's `docs/` (sibling-doc citations).

CURRENT CONTRACT vs HISTORY
    The as-built contract is `README.md` + `docs/REPORT_INDEX.md` per section
    (decision D-D). Those are the LIVE docs: a claim they make that does not
    resolve is a FAILURE (exit 1).
    Historical/design records (`docs/*.md` leftovers, `docs/archive/<section>/`)
    are audited only under `--all`, and their misses are reported as
    HISTORICAL, informational -- they never change the exit code, so a dead
    path in an old plan cannot fail the audit.

USAGE
    python tools/check_doc_claims.py                    # all sections, live docs
    python tools/check_doc_claims.py --section 09-10am_open
    python tools/check_doc_claims.py --all              # + historical, info only
    python tools/check_doc_claims.py --list             # show discovered sections
Exit: 0 when every LIVE claim resolves, 1 otherwise.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]      # .../miniend/scripts
REPO = SCRIPTS.parents[2]                          # .../1TradingApp
ARCHIVE = SCRIPTS / "docs" / "archive"

EXT = (".py", ".md", ".json", ".html", ".csv", ".txt", ".duckdb", ".toml", ".yaml", ".yml")
TOP = {"event_data", "findings", "reports", "tools", "pipelines", "renderers", "chart",
       "docs", "shared", "tests", "architecture", "render_parts", "scripts",
       "TradingTools", "miners", "data", "core", "orchestrator", "charttools",
       "shared_features"}

#: The as-built contract for every section (D-D: README.md + docs/REPORT_INDEX.md).
LIVE = {"README.md", "REPORT_INDEX.md"}

TOKEN = re.compile(r"`([^`\n]+)`")


def sections() -> list[Path]:
    """Every `*_open` directory under scripts/, sorted."""
    return sorted(p for p in SCRIPTS.iterdir() if p.is_dir() and p.name.endswith("_open"))


def candidate(raw: str, top: set[str]) -> str | None:
    tok = raw.strip()
    if not tok or "\n" in tok or " " in tok:
        return None
    tok = tok.split("::", 1)[0]
    tok = re.sub(r":[\d,\-]+$", "", tok)
    if not tok or "*" in tok or "<" in tok or ">" in tok or "{" in tok:
        return None
    if tok.endswith("/"):
        first = tok.strip("/").split("/")[0]
        return tok if first in top else None
    if not tok.endswith(EXT):
        return None
    if "/" not in tok.lstrip("./"):
        return None                      # bare filename: prose, not a path claim
    first = tok.lstrip("./").split("/")[0]
    if first not in top:
        return None
    return tok


def bases(section: Path, all_sections: list[Path]) -> tuple[Path, ...]:
    return (section, SCRIPTS, *[s for s in all_sections if s != section],
            SCRIPTS.parent, REPO, section / "docs")


def resolve(tok: str, search: tuple[Path, ...]) -> Path | None:
    tok = tok.lstrip("./")
    for base in search:
        if (base / tok).exists():
            return base / tok
    return None


def doc_set(section: Path, include_history: bool) -> tuple[list[Path], list[Path]]:
    """Return (live docs, historical docs) for one section."""
    live: list[Path] = []
    for name in LIVE:
        p = section / name if name == "README.md" else section / "docs" / name
        if p.is_file():
            live.append(p)
    history: list[Path] = []
    if include_history:
        history += [p for p in sorted((section / "docs").glob("*.md")) if p not in live]
        arch = ARCHIVE / section.name
        if arch.is_dir():
            history += sorted(arch.glob("*.md"))
    return live, history


def audit(docs: list[Path], search: tuple[Path, ...], top: set[str]) -> tuple[int, list[str]]:
    checked = 0
    misses: list[str] = []
    for doc in docs:
        try:
            text = doc.read_text(encoding="utf-8")
        except OSError as exc:            # unreadable doc is a claim about itself
            misses.append(f"{doc.name}:0  <unreadable: {exc}>")
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in TOKEN.finditer(line):
                tok = candidate(m.group(1), top)
                if not tok:
                    continue
                checked += 1
                if not resolve(tok, search):
                    misses.append(f"{doc.name}:{lineno}  {tok}")
    return checked, misses


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Audit path claims in section docs.")
    ap.add_argument("--section", action="append", default=None,
                    help="section directory name, e.g. 09-10am_open (repeatable)")
    ap.add_argument("--all", action="store_true",
                    help="also audit historical/design docs (informational only)")
    ap.add_argument("--list", action="store_true", help="list discovered sections and exit")
    args = ap.parse_args(argv)

    all_sections = sections()
    names = {s.name for s in all_sections}
    top = TOP | names

    if args.list:
        for s in all_sections:
            print(s.name)
        return 0

    if args.section:
        unknown = [n for n in args.section if n not in names]
        if unknown:
            print(f"unknown section(s): {', '.join(unknown)}", file=sys.stderr)
            print(f"known: {', '.join(sorted(names))}", file=sys.stderr)
            return 2
        targets = [s for s in all_sections if s.name in set(args.section)]
    else:
        targets = all_sections

    if not targets:
        print(f"no *_open sections under {SCRIPTS}", file=sys.stderr)
        return 2

    live_checked = live_failed = 0
    hist_checked = 0
    hist_misses: list[str] = []
    for section in targets:
        live, history = doc_set(section, args.all)
        search = bases(section, all_sections)
        c, m = audit(live, search, top)
        live_checked += c
        live_failed += len(m)
        for line in m:
            print(f"MISSING {section.name}/{line}")
        if history:
            c2, m2 = audit(history, search, top)
            hist_checked += c2
            hist_misses += [f"{section.name}/{line}" for line in m2]

    scope = "live docs" if not args.all else "live + historical docs"
    print(f"scope: {scope} over {len(targets)} section(s)")
    print(f"live claims checked: {live_checked}")
    print(f"live claims failed:  {live_failed}")
    if args.all:
        print(f"historical claims checked: {hist_checked}")
        print(f"historical misses (informational, not a failure): {len(hist_misses)}")
        for line in hist_misses:
            print(f"HISTORICAL {line}")
    return 0 if live_failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
