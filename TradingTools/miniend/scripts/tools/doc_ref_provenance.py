"""doc_ref_provenance.py — resolve close_audit dead doc references to their deletion commits.

Reads close_audit.py --layer 2 --json, groups dead references by unique target,
and records the git commit that deleted each target (commit id, date, subject)
from the repo root. Writes a provenance table to a JSON file.

Stdlib only. No project imports.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path("E:/1TradingApp")
DEFAULT_OUT = Path("E:/1TradingApp/agents/bonsai/evidence/doc-ref-provenance.json")
VENV_PYTHON = Path("E:/1TradingApp/.venv/Scripts/python.exe")
CLOSE_AUDIT = Path("E:/1TradingApp/TradingTools/miniend/scripts/tools/close_audit.py")


def get_dead_refs() -> list[str]:
    """Run close_audit --layer 2 --json and return the detail list for layer 2.

    Returns the raw stdout and exits 3 (via SystemExit) if the JSON cannot be
    parsed or the layer-2 key is missing.
    """
    try:
        proc = subprocess.run(
            [str(VENV_PYTHON), str(CLOSE_AUDIT), "--layer", "2", "--json"],
            capture_output=True,
            text=True,
            cwd=str(CLOSE_AUDIT.parent),
            timeout=300,
        )
    except Exception as exc:  # noqa: BLE001 — report any launch failure loudly
        print(f"close_audit failed to run: {exc}", file=sys.stderr)
        raise SystemExit(3)

    out = proc.stdout
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        print("close_audit JSON not found in stdout. Raw output:")
        print(out)
        raise SystemExit(3)

    if not isinstance(data, dict) or "2" not in data:
        print("close_audit JSON missing layer-2 key. Raw output:")
        print(out)
        raise SystemExit(3)

    detail = data["2"].get("detail", [])
    if not isinstance(detail, list):
        print("close_audit layer-2 'detail' is not a list. Raw output:")
        print(out)
        raise SystemExit(3)
    return detail


def parse_targets(detail: list[str]) -> dict[str, int]:
    """Group detail lines by unique target, counting references.

    Each detail line has the form '<doc>:<line> -> <target>'.
    """
    counts: dict[str, int] = {}
    for line in detail:
        if "->" not in line:
            continue
        target = line.split("->", 1)[1].strip()
        if not target:
            continue
        counts[target] = counts.get(target, 0) + 1
    return counts


def git_deleted_info(basename: str) -> dict:
    """Find the last commit that deleted the given basename.

    Returns a dict with 'commit', 'date', 'subject' (each None if not found).
    """
    try:
        proc = subprocess.run(
            [
                "git",
                "log",
                "--diff-filter=D",
                "-1",
                "--format=%h|%ad|%s",
                "--date=short",
                "--",
                f"**/{basename}",
            ],
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
            timeout=300,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"git log failed for {basename}: {exc}", file=sys.stderr)
        return {"commit": None, "date": None, "subject": None}

    line = proc.stdout.strip().splitlines()
    if not line:
        return {"commit": None, "date": None, "subject": None}

    parts = line[0].split("|", 2)
    if len(parts) < 3:
        return {"commit": None, "date": None, "subject": None}
    commit, date, subject = parts[0].strip(), parts[1].strip(), parts[2].strip()
    return {"commit": commit, "date": date, "subject": subject}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="Output JSON path (default: agents/bonsai/evidence/doc-ref-provenance.json)",
    )
    args = ap.parse_args()

    detail = get_dead_refs()
    counts = parse_targets(detail)

    targets = []
    for target in counts:
        basename = target.rsplit("/", 1)[-1] if "/" in target else target
        info = git_deleted_info(basename)
        targets.append(
            {
                "target": target,
                "refs": counts[target],
                "deleted_commit": info["commit"],
                "deleted_date": info["date"],
                "subject": info["subject"],
            }
        )

    # Sort by refs descending, then target ascending.
    targets.sort(key=lambda t: (-t["refs"], t["target"]))

    output = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "targets": targets,
    }

    out_path = args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    with_commit = sum(1 for t in targets if t["deleted_commit"] is not None)
    no_commit = len(targets) - with_commit
    print(f"TARGETS {len(targets)} | WITH_COMMIT {with_commit} | NO_COMMIT {no_commit}")
    print(str(out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
