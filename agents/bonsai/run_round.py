"""Round driver: Bonsai does EVERY scan itself, one path per dispatch.

The 27B cannot hold a 6-step plan in one agent loop (3/3 failures, 2026-12-04:
either 10K-token analysis turns or a header with zero rows). It CAN do one
self-contained step perfectly (smoke test: 4/4 claims exact).

So the coordinator supplies only the SEQUENCING. Every count, every class, every
append is produced by Bonsai from its own command output. Nothing is typed by me.

Usage:
    python agents/bonsai/run_round.py            # all paths
    python agents/bonsai/run_round.py --only 3   # just index 3
"""
from __future__ import annotations
import subprocess, sys, os, json, time

ROOT = r"E:\1TradingApp"
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
DISPATCH = os.path.join(ROOT, "agents", "bonsai", "dispatch_bonsai.py")
OUT = os.path.join(ROOT, "TradingTools v2", "_plan", "01_INVENTORY.md")

PATHS = [
    r"TradingTools/miniend/TradingWorkflow",
    r"TradingTools/miniend/scripts/testing_trading-11_25",
    r"TradingTools/miniend/scripts/testing_trading-11_24",
    r"TradingTools/docs",
    r"TradingTools/data",
    r"E:/1TradingApp/.hermes/skills",
]

PROMPT = """Run exactly this ONE command, then append ONE row. Nothing else.

COMMAND (copy it literally, one terminal call):
p="{path}"; echo "FILES=$(find "$p" -type f 2>/dev/null | wc -l)"; echo "MB=$(du -sm "$p" 2>/dev/null | cut -f1)"

Then append this single line to {out} using the patch or write_file tool
(keep the existing table intact, do not rewrite the file):

| {path} | <FILES value> | <MB value> | <CLASS> | |

CLASS must be exactly one of: GUIDANCE | DOCUMENTATION | REPORT | SCRIPT | DATA | TEMPLATE | UNKNOWN
Decide CLASS from the path name only. Do not read any file. Do not run any other command.

Reply with the single row you appended and the raw FILES/MB values."""


def main() -> int:
    only = None
    if "--only" in sys.argv:
        only = int(sys.argv[sys.argv.index("--only") + 1])

    if not os.path.exists(OUT):
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Trading-file inventory (measured)\n\n| path | files | MB | class | note |\n|---|---|---|---|---|\n")
        print("created skeleton", OUT)

    results = []
    for i, p in enumerate(PATHS):
        if only is not None and i != only:
            continue
        before = len(open(OUT, encoding="utf-8").read().splitlines())
        print(f"\n=== [{i}] {p}  (rows before: {before}) ===", flush=True)
        t0 = time.time()
        r = subprocess.run(
            [PY, DISPATCH, "--no-start", "--timeout", "200", PROMPT.format(path=p, out=OUT)],
            capture_output=True, text=True, cwd=ROOT,
        )
        after = len(open(OUT, encoding="utf-8").read().splitlines())
        elapsed = round(time.time() - t0, 1)
        tail = (r.stdout or "").strip().splitlines()[-4:]
        print(f"exit={r.returncode} {elapsed}s  rows {before}->{after}", flush=True)
        for line in tail:
            print("   ", line[:160], flush=True)
        results.append({"path": p, "exit": r.returncode, "s": elapsed,
                        "rows_before": before, "rows_after": after,
                        "ok": after > before})
        if r.returncode != 0 and r.stderr:
            print("   stderr:", r.stderr.strip()[:200], flush=True)

    print("\n=== SUMMARY ===")
    for x in results:
        print(f"{'OK  ' if x['ok'] else 'FAIL'}  {x['path']:<45} {x['s']:>6}s  rows {x['rows_before']}->{x['rows_after']}")
    ok = sum(1 for x in results if x["ok"])
    print(f"{ok}/{len(results)} paths appended a row")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
