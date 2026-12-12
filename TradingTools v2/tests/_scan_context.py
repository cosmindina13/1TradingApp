"""P1.2: sample the actual context lines for each literal so the sweep is surgical."""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"E:/1TradingApp/TradingTools v2")
d = json.load(open(ROOT / "tests/_scan_literals.json", encoding="utf-8"))

# One representative line per unique literal
seen = {}
for f, hits in d.items():
    text = (ROOT / f).read_text(encoding="utf-8", errors="replace").splitlines()
    for i, line in enumerate(text, 1):
        for h in set(hits):
            if h in line:
                key = h.replace("\\", "/")
                if key not in seen:
                    seen[key] = (f, i, line.strip()[:150])
for key, (f, i, line) in sorted(seen.items()):
    print(f"[{key}]\n  {f}:{i}: {line}\n")
