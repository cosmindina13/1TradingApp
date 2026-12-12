"""P1.2 scan: inventory every absolute E:/ literal inside TradingTools v2 .py files."""
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(r"E:/1TradingApp/TradingTools v2")
PAT = re.compile(r"E:[/\\][^\"')\s,;>]*")

files = {}
for f in ROOT.rglob("*.py"):
    try:
        text = f.read_text(encoding="utf-8", errors="replace")
    except OSError:
        continue
    hits = PAT.findall(text)
    if hits:
        files[str(f.relative_to(ROOT)).replace("\\", "/")] = hits

lits = Counter()
for hits in files.values():
    for h in hits:
        lits[h.replace("\\", "/")] += 1

print("FILES_WITH_LITERAL", len(files))
print("TOTAL_LITERALS", sum(lits.values()))
print("--- literal histogram ---")
for lit, n in lits.most_common(200):
    print(f"{n:4d}  {lit}")

Path(r"E:/1TradingApp/TradingTools v2/tests/_scan_literals.json").write_text(
    json.dumps(files, indent=1), encoding="utf-8"
)
