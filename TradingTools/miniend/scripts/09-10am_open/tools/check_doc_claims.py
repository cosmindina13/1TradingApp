"""Phase 4 claim checker: path-like tokens in 09-10am docs must exist.

Read-only. Prints CLAIM / OK / MISSING lines and a summary.

Rules (v3):
  * only backticked tokens that look like a real file/dir path are claims;
  * `file.py::func` -> `file.py`; `file.py:12` / `:12-14` / `:15,54-57` -> strip;
  * a token counts when it ends in a known extension, or ends with '/' AND its
    first component is one of the section's real top-level directories;
  * resolve against the section root, the scripts root (../), miniend, the repo
    root, and docs/ (sibling-doc citations).
  * `--live` restricts to the as-built docs; `--all` (default) includes the
    historical/design records.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SECTION = Path(__file__).resolve().parents[1]   # .../09-10am_open
SCRIPTS = SECTION.parent
REPO = Path("E:/1TradingApp")
DOCS = SECTION / "docs"
SIBLING = SCRIPTS / "07-09am_open"          # docs legitimately cite the sibling section

EXT = (".py", ".md", ".json", ".html", ".csv", ".txt", ".duckdb", ".toml", ".yaml", ".yml")
TOP = {"event_data", "findings", "reports", "tools", "pipelines", "renderers", "chart",
       "docs", "shared", "tests", "architecture", "render_parts", "scripts",
       "TradingTools", "miners", "data"}

LIVE = {"README.md", "INVENTORY.md", "LIST_OF_TOOLS.md", "DATA_CONTRACT.md",
        "FEATURE_MATRIX.md", "FINAL_GAP_AUDIT.md", "BOX_FLAG_VARIANTS.md"}

TOKEN = re.compile(r"`([^`\n]+)`")


def candidate(raw: str) -> str | None:
    tok = raw.strip()
    if not tok or "\n" in tok or " " in tok:
        return None
    tok = tok.split("::", 1)[0]
    tok = re.sub(r":[\d,\-]+$", "", tok)
    if not tok or "*" in tok or "<" in tok or ">" in tok or "{" in tok:
        return None
    if tok.endswith("/"):
        first = tok.strip("/").split("/")[0]
        return tok if first in TOP else None
    if not tok.endswith(EXT):
        return None
    if "/" not in tok.lstrip("./"):
        return None                      # bare filename: prose, not a path claim
    first = tok.lstrip("./").split("/")[0]
    if first not in TOP:
        return None
    return tok


def resolve(tok: str) -> Path | None:
    tok = tok.lstrip("./")
    for base in (SECTION, SCRIPTS, SIBLING, SCRIPTS.parent, REPO, DOCS):
        if (base / tok).exists():
            return base / tok
    return None


def main() -> int:
    live_only = "--live" in sys.argv
    checked: list[tuple[str, int, str]] = []
    failed: list[tuple[str, int, str]] = []
    for doc in sorted(DOCS.glob("*.md")) + [SECTION / "README.md"]:
        if live_only and doc.name not in LIVE:
            continue
        text = doc.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            for m in TOKEN.finditer(line):
                tok = candidate(m.group(1))
                if not tok:
                    continue
                if resolve(tok):
                    checked.append((doc.name, lineno, tok))
                else:
                    failed.append((doc.name, lineno, tok))
    scope = "live docs" if live_only else "all docs"
    print(f"scope: {scope}")
    print(f"claims checked: {len(checked)}")
    print(f"claims failed:  {len(failed)}")
    for name, line, tok in failed:
        print(f"MISSING {name}:{line}  {tok}")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
