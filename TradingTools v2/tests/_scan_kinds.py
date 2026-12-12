"""P1.2: classify each literal occurrence as CODE (sweep) vs PROSE (leave)."""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"E:/1TradingApp/TradingTools v2")
d = json.load(open(ROOT / "tests/_scan_literals.json", encoding="utf-8"))

STR_RE = re.compile(r"""(?P<q>['"])(?P<body>[^'"]*E:[/\\][^'"]*)(?P=q)""")
COMMENT_RE = re.compile(r"#.*")

kinds = Counter()
plan = {}          # file -> list of (quote, body)
prose_files = set()

for f, hits in sorted(d.items()):
    if f.startswith("tests/_scan"):
        continue
    text = (ROOT / f).read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    # build a set of line numbers that are purely inside a docstring or comment:
    # crude: mark occurrences that sit inside a quoted string -> candidate for sweep
    entries = []
    for m in STR_RE.finditer(text):
        line_no = text.count("\n", 0, m.start()) + 1
        line = lines[line_no - 1]
        stripped = line.strip()
        # pure documentation / usage strings that must NOT be rewritten
        if stripped.startswith("#"):
            kinds["comment"] += 1
            continue
        if stripped.startswith(("cd ", "- ", "* ", "•", "Install:", "  - ")):
            kinds["prose-in-string"] += 1
            continue
        if m.group("body").count("\n") > 0:
            # multi-line docstring -> treat as prose (doc), but check for assignment
            pass
        entries.append((m.group("q"), m.group("body"), line_no, stripped[:120]))
    if entries:
        plan[f] = entries
        kinds["code-files"] += 1

print(kinds)
print("files with code-level literals:", len(plan))
for f, e in list(plan.items()):
    print("\n##", f)
    for q, body, ln, s in e[:8]:
        print(f"   {ln}: {s}")
