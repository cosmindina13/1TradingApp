#!/usr/bin/env python3
"""Audit NinjaTrader mixed L1/L2 replay CSVs without loading them into memory."""

from __future__ import annotations

import argparse
import calendar
import csv
import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, time, timezone
from pathlib import Path
from typing import Iterable

UTC = timezone.utc
NS_PER_SECOND = 1_000_000_000


@dataclass
class AuditResult:
    path: str
    size_mb: float
    rows: int
    l1_rows: int
    l2_rows: int
    adjacent_duplicate_l1: int
    adjacent_duplicate_l2: int
    first_l1: str | None
    last_l1: str | None
    first_l2: str | None
    last_l2: str | None
    l1_gap_count: int
    l2_gap_count: int
    l1_out_of_order: int
    l2_out_of_order: int
    unknown_rows: int
    malformed_rows: int
    l1_other: int
    start_offset_seconds: int | None
    duration_hours: float | None
    status: str


def parse_timestamp(row: list[str]) -> int | None:
    if len(row) < 4:
        return None
    try:
        # Keep NinjaTrader's compact YYYYMMDDHHMMSS value as an ordered integer.
        # This avoids an expensive datetime conversion for every row while still
        # preserving exact ordering and nanosecond gaps.
        return int(row[2]) * NS_PER_SECOND + int(row[3])
    except (TypeError, ValueError):
        return None


def format_timestamp(value: int | None) -> str | None:
    if value is None:
        return None
    seconds, nanos = divmod(value, NS_PER_SECOND)
    stamp = f"{seconds:014d}"
    dt = datetime(
        int(stamp[0:4]), int(stamp[4:6]), int(stamp[6:8]),
        int(stamp[8:10]), int(stamp[10:12]), int(stamp[12:14]),
        tzinfo=UTC,
    )
    return dt.strftime("%Y-%m-%d %H:%M:%S") + f".{nanos:09d}"


def parse_expected_open(value: str) -> time:
    return datetime.strptime(value, "%H:%M:%S").time()


def audit_file(path: Path, max_gap_seconds: float, expected_open: time) -> AuditResult:
    counts = {"L1": 0, "L2": 0}
    first: dict[str, int] = {}
    last: dict[str, int] = {}
    previous: dict[str, int] = {}
    gaps = {"L1": 0, "L2": 0}
    out_of_order = {"L1": 0, "L2": 0}
    adjacent_duplicates = {"L1": 0, "L2": 0}
    unknown_rows = 0
    malformed_rows = 0

    with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
        for row in csv.reader(handle, delimiter=";"):
            if not row or not row[0].strip():
                continue
            record_type = row[0].strip()
            if record_type not in counts:
                unknown_rows += 1
                continue

            # NinjaTrader L1 rows carry non-quote side codes (2 = trade print,
            # 5 = cumulative volume, plus rare 3/4/8). They are a normal part of
            # the export, not corruption: count them separately so a clean pack
            # reads READY instead of QUARANTINE.
            if record_type == "L1" and len(row) > 1 and row[1].strip() not in {"0", "1"}:
                l1_other += 1
                continue

            timestamp = parse_timestamp(row)
            if timestamp is None:
                malformed_rows += 1
                continue

            try:
                if record_type == "L1":
                    if len(row) < 6 or row[1] not in {"0", "1"}:
                        raise ValueError("invalid L1 side/fields")
                    int(row[5])
                    float(row[4])
                else:
                    if len(row) < 9 or row[1] not in {"0", "1"}:
                        raise ValueError("invalid L2 side/fields")
                    int(row[4])
                    int(row[5])
                    float(row[7])
                    int(row[8])
            except (IndexError, TypeError, ValueError):
                malformed_rows += 1
                continue

            counts[record_type] += 1
            first[record_type] = timestamp if record_type not in first else min(first[record_type], timestamp)
            last[record_type] = timestamp if record_type not in last else max(last[record_type], timestamp)

            prev = previous.get(record_type)
            if prev is not None:
                if timestamp < prev:
                    out_of_order[record_type] += 1
                elif timestamp == prev:
                    adjacent_duplicates[record_type] += 1
                elif timestamp - prev > max_gap_seconds * NS_PER_SECOND:
                    gaps[record_type] += 1
            previous[record_type] = timestamp

    first_l1 = first.get("L1")
    last_l1 = last.get("L1")
    start_offset = None
    duration = None
    if first_l1 is not None:
        compact = first_l1 // NS_PER_SECOND
        stamp = f"{compact:014d}"
        first_dt = datetime(
            int(stamp[0:4]), int(stamp[4:6]), int(stamp[6:8]),
            int(stamp[8:10]), int(stamp[10:12]), int(stamp[12:14]),
            tzinfo=UTC,
        )
        expected_dt = datetime.combine(first_dt.date(), expected_open, UTC)
        start_offset = int((first_dt - expected_dt).total_seconds())
    if first_l1 is not None and last_l1 is not None:
        duration = (last_l1 - first_l1) / NS_PER_SECOND / 3600

    if counts["L1"] == 0:
        status = "ERROR_NO_L1"
    elif unknown_rows or malformed_rows:
        status = "QUARANTINE"
    elif any(gaps.values()) or any(out_of_order.values()) or start_offset not in {None, 0}:
        status = "WARNING"
    elif counts["L2"] == 0:
        status = "L1_ONLY"
    else:
        status = "READY"

    return AuditResult(
        path=str(path.resolve()),
        size_mb=path.stat().st_size / 1_000_000,
        rows=sum(counts.values()),
        l1_rows=counts["L1"],
        l2_rows=counts["L2"],
        adjacent_duplicate_l1=adjacent_duplicates["L1"],
        adjacent_duplicate_l2=adjacent_duplicates["L2"],
        first_l1=format_timestamp(first_l1),
        last_l1=format_timestamp(last_l1),
        first_l2=format_timestamp(first.get("L2")),
        last_l2=format_timestamp(last.get("L2")),
        l1_gap_count=gaps["L1"],
        l2_gap_count=gaps["L2"],
        l1_out_of_order=out_of_order["L1"],
        l2_out_of_order=out_of_order["L2"],
        unknown_rows=unknown_rows,
        malformed_rows=malformed_rows,
        start_offset_seconds=start_offset,
        duration_hours=duration,
        status=status,
    )


def expand_inputs(values: Iterable[str]) -> list[Path]:
    paths: list[Path] = []
    for value in values:
        candidate = Path(value)
        if candidate.is_dir():
            paths.extend(sorted(candidate.glob("*.csv")))
        else:
            paths.append(candidate)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="CSV files or directories")
    parser.add_argument("--gap-seconds", type=float, default=5.0)
    parser.add_argument("--expected-open", default="05:00:00")
    parser.add_argument("--json", action="store_true", help="Emit JSON Lines")
    parser.add_argument("--strict", action="store_true", help="Exit 2 unless every file is READY")
    args = parser.parse_args()

    paths = expand_inputs(args.paths)
    if not paths:
        parser.error("no CSV files found")
    if args.gap_seconds < 0:
        parser.error("--gap-seconds must be non-negative")

    expected_open = parse_expected_open(args.expected_open)
    results = [audit_file(path, args.gap_seconds, expected_open) for path in paths]

    if args.json:
        for result in results:
            print(json.dumps(asdict(result), sort_keys=True))
    else:
        headers = ["STATUS", "SIZE_MB", "L1", "L2", "FIRST_L1", "LAST_L1", "L1_GAPS", "L1_OOO", "BAD_ROWS"]
        print("\t".join(headers))
        for result in results:
            print("\t".join(map(str, [
                result.status,
                round(result.size_mb, 1),
                result.l1_rows,
                result.l2_rows,
                result.first_l1,
                result.last_l1,
                result.l1_gap_count,
                result.l1_out_of_order,
                result.unknown_rows + result.malformed_rows,
            ])))

    blocking_statuses = {"WARNING", "QUARANTINE", "ERROR_NO_L1"}
    return 2 if args.strict and any(result.status in blocking_statuses for result in results) else 0


if __name__ == "__main__":
    sys.exit(main())
