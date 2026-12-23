#!/usr/bin/env python
"""S4-G3 row-count oracle — the ONE extractor proven across the 20-file corpus.

Resolves the `44` vs `79` / `48` dispute (S4_FINAL gate G3, M6):
  * a "trade row" = a trade block header `^#{2,4}\\s*Trade\\b` inside the 20 corpus files
    (Feedback/ + Trading sessons/, the 20 rows of S4_MANIFEST.tsv).
  * the measured corpus total is 44.
  * the manifest `trd` column sums to 48 — that column counts bold `**Trade ...**` mentions
    as well as headings, inflating three files (08-07 Session1, 07-28 Session1, 08-03 US);
    it is NOT template blocks.  See the ORACLE.md note in docs/.

Usage:
    python scripts/shared/row_count_oracle.py                 # per-file table + total
    python scripts/shared/row_count_oracle.py --total         # total only
    python scripts/shared/row_count_oracle.py --json          # machine-readable

Read-only.  Never writes to the corpus.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
# scripts/shared/row_count_oracle.py -> ROOT = repo root (parents[2])
# The corpus is the v2 data/raw/TradingWorkflow (the old <repo>/data/raw copy was SCOPE-CUT)
ROOT = HERE.parents[2]
#: NOTE (2026-12-19): the 20-file corpus (Feedback/ + Trading sessons/) was
#: SCOPE-CUT by the owner ruling (pre-11-24 dead) and is NOT in the v2 tree.
#: This oracle therefore measures 0 files in v2; it is kept for provenance.
CORPUS = ROOT / "TradingTools v2" / "data" / "raw" / "TradingWorkflow"
# the 20 files are the two session folders (Feedback/ + Trading sessons/), *.md only
DIRS = [CORPUS / "Feedback", CORPUS / "Trading sessons"]

TRADE_HEADER = re.compile(r"^#{2,4}\s*Trade\b", re.M)
BOLD_TRADE = re.compile(r"^\*\*Trade\b", re.M)
NUMBERED_ROW = re.compile(r"^\|\s*\d+\s*\|", re.M)


def corpus_files() -> list[Path]:
    files = []
    for d in DIRS:
        if d.is_dir():
            files.extend(sorted(p for p in d.glob("*.md") if p.is_file()))
    return files


def count_file(p: Path) -> dict:
    text = p.read_text(encoding="utf-8", errors="replace")
    return {
        "file": str(p.relative_to(CORPUS)).replace("\\", "/"),
        "lines": text.count("\n") + 1,
        "trade_headers": len(TRADE_HEADER.findall(text)),
        "bold_trade_mentions": len(BOLD_TRADE.findall(text)),
        "numbered_rows": len(NUMBERED_ROW.findall(text)),
    }


def main(argv: list[str]) -> int:
    rows = [count_file(p) for p in corpus_files()]
    total = sum(r["trade_headers"] for r in rows)
    if "--json" in argv:
        print(json.dumps({"files": rows, "total": total}, indent=2))
        return 0
    if "--total" in argv:
        print(f"trade_headers total = {total}  (files = {len(rows)})")
        return 0
    for r in rows:
        print(f"{r['trade_headers']:>3}  {r['file']}")
    print(f"---\nTOTAL trade_headers = {total}  files = {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
