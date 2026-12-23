"""
Compare Historical vs Replay 1-Minute Bars
==========================================
Extracts the same time range from both historicaldata.duckdb and replaydata.duckdb,
compares price differences, and writes results to a Markdown file.

Usage:
  python compare_historical_replay.py --date 2026-07-27 --start-hour 5 --start-min 0 --end-hour 5 --end-min 30
  python compare_historical_replay.py --date 2026-07-27 --start-hour 5 --end-hour 6
  python compare_historical_replay.py --date 2026-07-27 --start-hour 9 --end-hour 16 --output comparison_9to4.md
"""

import argparse
import sys
import duckdb
from pathlib import Path
from datetime import datetime

# Bootstrap the v2 root (this file sits at the v2 root) -> single source _paths.py
_V2_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(_V2_ROOT))
import _paths  # noqa: E402

# Database paths
HIST_DB = _paths.HISTORICAL_DB
REPLAY_DB = _paths.REPLAY_DB
OUTPUT_DIR = _paths.REPO_ROOT


def parse_args():
    parser = argparse.ArgumentParser(description="Compare historical vs replay 1min bars")
    parser.add_argument("--date", required=True, help="Date in YYYY-MM-DD format")
    parser.add_argument("--start-hour", type=int, default=5, help="Start hour (UTC)")
    parser.add_argument("--start-min", type=int, default=0, help="Start minute (UTC)")
    parser.add_argument("--end-hour", type=int, default=5, help="End hour (UTC)")
    parser.add_argument("--end-min", type=int, default=30, help="End minute (UTC)")
    parser.add_argument("--instrument", default="NQ", help="Instrument symbol")
    parser.add_argument("--output", default=None, help="Output .md file path")
    return parser.parse_args()


def covered_dates(db_path, instrument):
    """Return the sorted list of dates (YYYY-MM-DD) present in bars_1min for the instrument."""
    conn = duckdb.connect(str(db_path))
    conn.execute("SET TIMEZONE = 'UTC'")
    rows = conn.execute("""
        SELECT DISTINCT strftime(bucket::DATE, '%Y-%m-%d')
        FROM bars_1min
        WHERE instrument = ?
        ORDER BY 1
    """, [instrument]).fetchall()
    conn.close()
    return [r[0] for r in rows]


def fetch_bars(db_path, date, start_hour, start_min, end_hour, end_min, instrument):
    """Fetch 1-minute bars from a DuckDB database for the given time range."""
    conn = duckdb.connect(str(db_path))
    conn.execute("SET TIMEZONE = 'UTC'")

    start_total_min = start_hour * 60 + start_min
    end_total_min = end_hour * 60 + end_min
    rows = conn.execute(f"""
        SELECT bucket, open, high, low, close, volume, vwap
        FROM bars_1min
        WHERE instrument = ?
          AND bucket::DATE = ?::DATE
          AND (EXTRACT(HOUR FROM bucket) * 60 + EXTRACT(MINUTE FROM bucket)) >= ?
          AND (EXTRACT(HOUR FROM bucket) * 60 + EXTRACT(MINUTE FROM bucket)) <= ?
        ORDER BY bucket
    """, [instrument, date, start_total_min, end_total_min]).fetchall()

    conn.close()
    return rows


def main():
    args = parse_args()

    start_str = f"{args.start_hour:02d}:{args.start_min:02d}"
    end_str = f"{args.end_hour:02d}:{args.end_min:02d}"

    print(f"Comparing 1min bars for {args.date} {start_str}-{end_str} UTC ({args.instrument})")

    # Coverage check: a real comparison needs the date in BOTH databases
    hist_dates = covered_dates(HIST_DB, args.instrument)
    replay_dates = covered_dates(REPLAY_DB, args.instrument)
    hist_has_date = args.date in hist_dates
    replay_has_date = args.date in replay_dates
    if not hist_has_date or not replay_has_date:
        missing = []
        if not hist_has_date:
            missing.append("historicaldata.duckdb")
        if not replay_has_date:
            missing.append("replaydata.duckdb")
        print(f"  ERROR: date {args.date} is absent from {' and '.join(missing)} — cannot compare.")
        if not hist_has_date:
            covered = ", ".join(hist_dates) if hist_dates else "(none)"
            print(f"  historicaldata.duckdb covers ({len(hist_dates)} dates): {covered}")
        else:
            print(f"  historicaldata.duckdb covers {args.date}.")
        if not replay_has_date:
            covered = ", ".join(replay_dates) if replay_dates else "(none)"
            print(f"  replaydata.duckdb covers ({len(replay_dates)} dates): {covered}")
        else:
            print(f"  replaydata.duckdb covers {args.date}.")
        print("  No overlapping date for the requested day; a head-to-head comparison requires a date present in both stores.")
        return

    # Fetch from both databases
    hist_rows = fetch_bars(HIST_DB, args.date, args.start_hour, args.start_min,
                           args.end_hour, args.end_min, args.instrument)
    replay_rows = fetch_bars(REPLAY_DB, args.date, args.start_hour, args.start_min,
                             args.end_hour, args.end_min, args.instrument)

    print(f"  Historical: {len(hist_rows)} bars")
    print(f"  Replay:     {len(replay_rows)} bars")

    # Build lookup by timestamp
    hist_map = {r[0]: r for r in hist_rows}
    replay_map = {r[0]: r for r in replay_rows}

    # Find common timestamps
    common_ts = sorted(set(hist_map.keys()) & set(replay_map.keys()))
    print(f"  Common timestamps: {len(common_ts)}")

    # Compute differences
    comparisons = []
    for ts in common_ts:
        h = hist_map[ts]
        r = replay_map[ts]
        # h: (bucket, open, high, low, close, volume, vwap)
        # r: (bucket, open, high, low, close, volume, vwap)
        close_diff = r[4] - h[4]  # replay close - historical close
        vwap_diff = (r[6] - h[6]) if r[6] and h[6] else None
        vol_ratio = (r[5] / h[5]) if h[5] and r[5] else None
        comparisons.append({
            "timestamp": ts,
            "hist_open": h[1], "hist_high": h[2], "hist_low": h[3], "hist_close": h[4],
            "hist_vol": h[5], "hist_vwap": h[6],
            "replay_open": r[1], "replay_high": r[2], "replay_low": r[3], "replay_close": r[4],
            "replay_vol": r[5], "replay_vwap": r[6],
            "close_diff": close_diff,
            "vwap_diff": vwap_diff,
            "vol_ratio": vol_ratio,
        })

    # Compute summary stats
    if comparisons:
        close_diffs = [c["close_diff"] for c in comparisons]
        vwap_diffs = [c["vwap_diff"] for c in comparisons if c["vwap_diff"] is not None]
        vol_ratios = [c["vol_ratio"] for c in comparisons if c["vol_ratio"] is not None]

        avg_close_diff = sum(close_diffs) / len(close_diffs)
        max_close_diff = max(close_diffs, key=abs)
        avg_vwap_diff = sum(vwap_diffs) / len(vwap_diffs) if vwap_diffs else 0
        avg_vol_ratio = sum(vol_ratios) / len(vol_ratios) if vol_ratios else 0
        max_vol_ratio = max(vol_ratios, key=abs) if vol_ratios else 0
    else:
        avg_close_diff = max_close_diff = avg_vwap_diff = avg_vol_ratio = max_vol_ratio = 0

    # Generate Markdown
    md_lines = []
    md_lines.append(f"# Historical vs Replay Comparison — {args.date} {start_str}-{end_str} UTC")
    md_lines.append("")
    md_lines.append(f"**Instrument:** {args.instrument}  ")
    md_lines.append(f"**Time range:** {start_str}–{end_str} UTC  ")
    md_lines.append(f"**Common timestamps:** {len(common_ts)}")
    md_lines.append("")
    md_lines.append("## Summary")
    md_lines.append("")
    md_lines.append(f"| Metric | Value |")
    md_lines.append(f"|--------|-------|")
    md_lines.append(f"| Avg close diff (replay - hist) | {avg_close_diff:+.2f} |")
    md_lines.append(f"| Max abs close diff | {max_close_diff:+.2f} |")
    md_lines.append(f"| Avg VWAP diff | {avg_vwap_diff:+.2f} |")
    md_lines.append(f"| Avg volume ratio (replay/hist) | {avg_vol_ratio:.1f}x |")
    md_lines.append(f"| Max volume ratio | {max_vol_ratio:.1f}x |")
    md_lines.append("")
    md_lines.append("## Detailed Comparison")
    md_lines.append("")
    md_lines.append("| Time | Hist Close | Replay Close | Diff | Hist Vol | Replay Vol | Vol Ratio | Hist VWAP | Replay VWAP | VWAP Diff |")
    md_lines.append("|------|-----------|-------------|------|---------|-----------|-----------|-----------|------------|-----------|")

    for c in comparisons:
        ts_str = c["timestamp"].strftime("%H:%M")
        vol_ratio_str = f"{c['vol_ratio']:.1f}x" if c["vol_ratio"] else "N/A"
        vwap_diff_str = f"{c['vwap_diff']:+.2f}" if c["vwap_diff"] is not None else "N/A"
        hist_vwap_str = f"{c['hist_vwap']:.2f}" if c["hist_vwap"] else "NULL"
        replay_vwap_str = f"{c['replay_vwap']:.2f}" if c["replay_vwap"] else "NULL"
        md_lines.append(
            f"| {ts_str} | {c['hist_close']:.2f} | {c['replay_close']:.2f} | "
            f"{c['close_diff']:+.2f} | {c['hist_vol']} | {c['replay_vol']} | "
            f"{vol_ratio_str} | {hist_vwap_str} | {replay_vwap_str} | {vwap_diff_str} |"
        )

    md_lines.append("")
    md_lines.append("## Key Observations")
    md_lines.append("")
    md_lines.append(f"- **Volume:** Replay data has significantly higher volume (avg {avg_vol_ratio:.1f}x) because it includes full order book reconstruction with buy/sell side data, while historical data only has Last-tick prices.")
    md_lines.append(f"- **Price:** Close prices differ by an average of {avg_close_diff:+.2f} points, with a max absolute difference of {max_close_diff:+.2f} points.")
    md_lines.append(f"- **VWAP:** Average VWAP difference is {avg_vwap_diff:+.2f} points.")
    md_lines.append(f"- **Microstructure:** Historical data has NULL for delta, CVD, buy/sell volume, and book depth columns (no side data available).")
    md_lines.append("")

    md_content = "\n".join(md_lines)

    # Write output
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = OUTPUT_DIR / f"comparison_{args.date}_{start_str.replace(':', '')}-{end_str.replace(':', '')}.md"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(md_content, encoding="utf-8")
    print(f"\n  Written to: {output_path}")
    print(f"\n{md_content}")


if __name__ == "__main__":
    main()
