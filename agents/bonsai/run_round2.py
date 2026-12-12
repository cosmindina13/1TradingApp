"""Round driver v2 — Bonsai computes, the driver persists.

Why v2 exists: in v1 the worker was asked to append the row itself, and the
`_plan/` folder was deleted twice mid-run (both copies found in the Recycle Bin
at 19:36:30). Root cause unresolved. v2 removes the dependency:

  * the worker runs the scan (its own command) and REPORTS "FILES=n MB=n CLASS=x"
  * the driver parses that reply and writes the row
  * the driver holds the authoritative row list, so a deleted file is harmless

Bonsai still does 100% of the measuring and classifying. Nothing is typed by me.
"""
from __future__ import annotations
import subprocess, sys, os, re, time, json

ROOT = r"E:\1TradingApp"
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
DISPATCH = os.path.join(ROOT, "agents", "bonsai", "dispatch_bonsai.py")
OUT = os.path.join(ROOT, "TradingTools v2", "_plan", "01_INVENTORY.md")
STATE = os.path.join(ROOT, "agents", "bonsai", "evidence", "inventory_rows.json")

PATHS = [
    r"TradingTools/miniend/TradingWorkflow",
    r"TradingTools/miniend/scripts/testing_trading-11_25",
    r"TradingTools/miniend/scripts/testing_trading-11_24",
    r"TradingTools/docs",
    r"TradingTools/data",
    r"E:/1TradingApp/.hermes/skills",
]

PROMPT = """Run exactly this ONE command in a terminal and nothing else:

p="{path}"; echo "FILES=$(find "$p" -type f 2>/dev/null | wc -l)"; echo "MB=$(du -sm "$p" 2>/dev/null | cut -f1)"

Then reply in EXACTLY this format, on one line, and nothing else:

RESULT path={path} FILES=<number> MB=<number> CLASS=<CLASS>

CLASS must be exactly one of: GUIDANCE DOCUMENTATION REPORT SCRIPT DATA TEMPLATE UNKNOWN
Decide CLASS from the path name only.

ABSOLUTE RULES: do not create, write, edit, move, delete, rename or copy ANY file or folder.
You are reporting a measurement, not editing anything. Do not read any file."""


def load_rows():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    rows = []
    if os.path.exists(OUT):                                   # seed from recovered markdown
        for line in open(OUT, encoding="utf-8"):
            m = re.match(r"\|\s*(\S+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\w+)\s*\|", line)
            if m:
                rows.append({"path": m.group(1), "files": int(m.group(2)),
                             "mb": int(m.group(3)), "class": m.group(4)})
        print(f"seeded {len(rows)} rows from {OUT}", flush=True)
    return rows


def save(rows):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(rows, open(STATE, "w", encoding="utf-8"), indent=1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = ["# Trading-file inventory (measured)", "",
             "| path | files | MB | class |", "|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['path']} | {r['files']} | {r['mb']} | {r['class']} |")
    open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")


def main() -> int:
    only = int(sys.argv[sys.argv.index("--only") + 1]) if "--only" in sys.argv else None
    rows = load_rows()
    done = {r["path"] for r in rows}
    print(f"existing rows: {len(rows)}", flush=True)

    for i, p in enumerate(PATHS):
        if only is not None and i != only:
            continue
        if p in done:
            print(f"skip [{i}] already present: {p}", flush=True); continue
        print(f"\n=== [{i}] {p} ===", flush=True)
        t0 = time.time()
        r = subprocess.run([PY, DISPATCH, "--no-start", "--timeout", "200",
                            PROMPT.format(path=p)], capture_output=True, text=True, cwd=ROOT)
        out = (r.stdout or "") + "\n" + (r.stderr or "")
        m = re.search(r"RESULT path=(\S+) FILES=(\d+) MB=(\d+) CLASS=(\w+)", out)
        el = round(time.time() - t0, 1)
        if not m:
            print(f"  NO PARSEABLE RESULT ({el}s). tail:", flush=True)
            for l in out.strip().splitlines()[-5:]:
                print("    ", l[:160], flush=True)
            continue
        rec = {"path": m.group(1), "files": int(m.group(2)),
               "mb": int(m.group(3)), "class": m.group(4)}
        rows = [x for x in rows if x["path"] != rec["path"]] + [rec]
        save(rows)
        print(f"  OK {el}s -> {rec}", flush=True)

    save(rows)
    print("\n=== FILE ===")
    print(open(OUT, encoding="utf-8").read())
    print("rows:", len(rows), "->", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
