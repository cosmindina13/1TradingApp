"""DEPRECATED 2026-11-18 -- the 30m table is no longer built in replaydata.duckdb.

This entrypoint now delegates to ``shared.market_features.build_all`` against
``global_processed.duckdb``. The ``market_features_30m`` VIEW keeps old readers working.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb

SCRIPTS_ROOT = Path(__file__).resolve().parents[1]
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))
from core import store
from shared.market_features import (
    FEATURE_VERSIONS,
    INTERVALS,
    REPLAY_DB_PATH,
    WINDOWS_BY_INTERVAL,
    build_all,
    build_features,
)

INSTRUMENT = "NQ"


def main(argv: list[str] | None = None) -> int:
    """Print row counts (--dry-run) or rebuild every interval via the shared builder."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instrument", default=INSTRUMENT)
    parser.add_argument(
        "--dry-run", action="store_true", help="print row counts per interval; write nothing"
    )
    args = parser.parse_args(argv)

    if args.dry_run:
        replay = duckdb.connect(str(REPLAY_DB_PATH), read_only=True)
        try:
            for interval in INTERVALS:
                rows = build_features(
                    replay,
                    args.instrument,
                    WINDOWS_BY_INTERVAL[interval],
                    interval,
                    FEATURE_VERSIONS[interval],
                )
                print(f"DRY-RUN {interval}: {len(rows)} rows ({FEATURE_VERSIONS[interval]})")
        finally:
            replay.close()
        return 0

    conn = store.connect(read_only=False)
    try:
        print(build_all(conn, instrument=args.instrument))
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
