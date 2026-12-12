"""
export_normalized_fills.py — export every trade into the canonical shape as a staging FILE.

NOTHING IS WRITTEN TO ANY DATABASE. This writes CSV + JSON to a staging directory only.
The staging output is a proposal awaiting the user's formal trade format. It is not canon.

USAGE
    python export_normalized_fills.py --family B_bare      # only the legacy 08-03 rows
    python export_normalized_fills.py --family all         # all 484
    python export_normalized_fills.py --family B_bare --out <dir>

DEFAULT OUT
    TradingTools v2/data/staging/normalized_fills/
      fills_<family>.csv     one row per trade, canonical columns
      fills_<family>.json    same rows + per-row provenance (what was changed)
      MANIFEST.json          counts, family split, source db hash, timestamp

READS perf.db READ-ONLY. Never opens any db for writing.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve()
V2_ROOT = HERE.parents[2]
sys.path.insert(0, str(V2_ROOT))
sys.path.insert(0, str(HERE.parent))

from trade_format_filter import (  # noqa: E402
    PERF_DB,
    canon_time,
    classify_family,
    filter_row,
)

#: The canonical column order. Anything not listed here does not go in the CSV.
CANON_COLS = [
    "session_id", "trade_num", "entry_time", "exit_time", "direction",
    "entry_price", "exit_price", "qty", "pnl_usd", "exit_type", "grade", "notes",
]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(PERF_DB))
    ap.add_argument("--family", default="B_bare", choices=["B_bare", "A_iso", "all"])
    ap.add_argument("--out", default=str(V2_ROOT / "data" / "staging" / "normalized_fills"))
    args = ap.parse_args()

    con = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM trades ORDER BY session_id, trade_num").fetchall()
    con.close()

    selected, rejected = [], []
    for r in rows:
        fam = classify_family(r)
        if args.family != "all" and fam != args.family:
            continue
        res = filter_row(r)
        hard = [p for p in res["problems"] if not p.startswith("REVIEW")]
        if hard:
            rejected.append({"id": r["id"], "session_id": r["session_id"], "problems": hard})
            continue
        selected.append(
            {
                "row": {k: res["row"].get(k) for k in CANON_COLS},
                "provenance": {
                    "source_db": str(args.db),
                    "source_row_id": r["id"],
                    "source_family": fam,
                    "fixes": res["fixes"],
                    "review_flags": [p for p in res["problems"] if p.startswith("REVIEW")],
                    "before": {
                        "entry_time": r["entry_time"],
                        "exit_time": r["exit_time"],
                        "exit_type": r["exit_type"],
                        "grade": r["grade"],
                    },
                },
            }
        )

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    tag = args.family
    csv_p = out / f"fills_{tag}.csv"
    json_p = out / f"fills_{tag}.json"
    man_p = out / f"MANIFEST_{tag}.json"

    with open(csv_p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CANON_COLS)
        w.writeheader()
        for s in selected:
            w.writerow(s["row"])

    json_p.write_text(json.dumps(selected, indent=2), encoding="utf-8")

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "NOT_CANON": "Staging proposal only. Awaits the user's formal trade format. Nothing was written to any DB.",
        "source_db": str(args.db),
        "source_db_sha256": sha256_file(Path(args.db)),
        "family_filter": args.family,
        "canonical_columns": CANON_COLS,
        "counts": {
            "exported": len(selected),
            "rejected": len(rejected),
            "rows_scanned": len(rows),
        },
        "review_flags": sum(len(s["provenance"]["review_flags"]) for s in selected),
        "rejected_rows": rejected,
        "outputs": {"csv": str(csv_p), "json": str(json_p)},
    }
    man_p.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("=" * 62)
    print("NORMALIZED FILLS EXPORT — STAGING ONLY, NO DB WRITE")
    print("=" * 62)
    print(f"source          : {args.db}")
    print(f"family filter   : {args.family}")
    print(f"rows scanned    : {len(rows)}")
    print(f"exported        : {len(selected)}")
    print(f"rejected        : {len(rejected)}")
    print(f"review flags    : {manifest['review_flags']}")
    print()
    print(f"csv             : {csv_p}")
    print(f"json            : {json_p}")
    print(f"manifest        : {man_p}")
    if rejected:
        print()
        print("REJECTED (not exported, needs a ruling):")
        for r in rejected[:10]:
            print("  ", r)
    print()
    print("Reminder: this staging output is NOT canon. It waits for the formal format.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
