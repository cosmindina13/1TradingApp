#!/usr/bin/env python
"""S2-2: report how a day file's `## ` sections compare to the frozen 8-section template.

Read-only report; exits 0 always.
Usage: python parse_day_file.py <day-file.md>
"""
import re
import sys
from pathlib import Path

# Canonical 8 from miniend/trading_sessions/session_template.md (## 1..## 8).
CANONICAL = [
    "1. Header",
    "2. Active Lessons",
    "3. Measured Facts",
    "4. Predictions",
    "5. Trades",
    "6. Trade Review",
    "7. Signs Missed",
    "8. Lessons",
]


def main() -> int:
    path = Path(sys.argv[1])
    text = path.read_text(encoding="utf-8")
    headings = re.findall(r"^## (.+)$", text, flags=re.MULTILINE)

    print(f"sections seen: {len(headings)}")
    for h in headings:
        print(f"  ## {h}")

    present = sum(1 for c in CANONICAL if any(h.strip() == c for h in headings))
    print(f"canonical 8 present: {present}/8")
    if present < 8:
        missing = [c for c in CANONICAL if not any(h.strip() == c for h in headings)]
        print("missing: " + "; ".join(missing))
    return 0


if __name__ == "__main__":
    sys.exit(main())
