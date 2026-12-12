"""
Migrate historical trades from Trading_Index.md into perf.db.

Parses the markdown tables in Trading_Index.md, extracts trade data
(including manually-assigned grades, rules, and patterns), enriches with
exit quality metrics from DuckDB, and outputs a JSON file that
commit_trades.py can consume.

Usage:
    python migrate_index_md.py                          # parse + output JSON
    python migrate_index_md.py --commit                 # parse + commit to DB
    python migrate_index_md.py --commit --replace       # overwrite existing
"""
import json
import os
import re
import sys
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402

# ── Paths ────────────────────────────────────────────────────────────────────
# P1.2: the dirname(dirname(SCRIPT_DIR)) hop sequence landed on 'TradingTools v2'
# and appended 'miniend/TradingWorkflow/Trading sessons' -> a v2 node that does
# NOT exist (the corpus is either the v1 tree or v2's data/raw/TradingWorkflow).
# Everything now resolves through _paths.py.
import pathlib as _pl
_HERE = _pl.Path(__file__).resolve()
_V2_ROOT = _HERE.parents[2]
if str(_V2_ROOT) not in sys.path:
    sys.path.insert(0, str(_V2_ROOT))
from _paths import (                                  # noqa: E402
    PERF_DB as _PERF_DB,
    REPLAY_DB as _REPLAY_DB,
    V2_TRADING_SESSONS as _V2_TRADING_SESSONS,
    V2_INDEX_MD as _V2_INDEX_MD,
)
SCRIPT_DIR = str(_HERE.parent)
INDEX_MD = str(_V2_INDEX_MD)
REPLAY_DB = str(_REPLAY_DB)
PERF_DB = str(_PERF_DB)
OUTPUT_JSON = os.path.join(SCRIPT_DIR, 'migrated_trades.json')

# ── Config ───────────────────────────────────────────────────────────────────
TICKS_PER_POINT = 4  # NQ: 0.25 tick = 1 point
TICK_VALUE = 5.0     # NQ: $5 per tick
EXIT_SCAN_BARS = 8   # 2 minutes of 15-sec bars


def parse_trade_table(lines, start_idx):
    """Parse a markdown trade table starting at start_idx.

    Returns (list_of_trade_dicts, next_section_start_idx).
    """
    trades = []
    i = start_idx

    # Skip header row and separator row
    # Header: | session_id | trade_num | entry_time | ...
    # Separator: |------------|-----------|------------|...
    i += 2  # skip header + separator

    while i < len(lines):
        line = lines[i].strip()
        if not line or not line.startswith('|'):
            break

        # Parse table row — strip markdown bold (**) from all cells
        cells = [c.strip().replace('**', '') for c in line.split('|')[1:-1]]
        # Support both old (17) and new (21) column formats
        while len(cells) < 21:
            cells.append('')
        if len(cells) < 17:
            i += 1
            continue

        # Skip if this looks like a summary row (not a trade)
        if 'Total' in cells[0] or 'Metric' in cells[0]:
            break

        try:
            session_id = cells[0]
            trade_num = int(cells[1])
            entry_time_str = cells[2]
            exit_time_str = cells[3]
            direction = cells[4]
            entry_price = float(cells[5])
            exit_price = float(cells[6])
            ticks = float(cells[7].replace('+', '').replace('-', ''))
            pnl_usd = float(cells[8].replace('+', '').replace('-', ''))
            exit_type = cells[9].strip()
            duration_min = float(cells[10])
            mae_usd = float(cells[11])
            mfe_usd = float(cells[12])
            
            # New enrichment columns at indices 13-16
            if len(cells) >= 21:
                # New 21-column format: enrichment at 13-16, grade at 17, rules at 18-19, notes at 20
                potential_ticks_2min = cells[13] if cells[13] else None
                potential_pnl_2min = cells[14] if cells[14] else None
                max_adverse_2min = cells[15] if cells[15] else None
                exit_timing_quality = cells[16] if cells[16] else None
                grade = cells[17]
                rules_followed = cells[18]
                rules_violated = cells[19]
                notes = cells[20] if len(cells) > 20 else ''
            else:
                # Old 17-column format
                potential_ticks_2min = None
                potential_pnl_2min = None
                max_adverse_2min = None
                exit_timing_quality = None
                grade = cells[13]
                rules_followed = cells[14]
                rules_violated = cells[15]
                notes = cells[16] if len(cells) > 16 else ''

            # Parse rules (comma-separated, "—" means none)
            def parse_rules(s):
                if s == '—' or not s:
                    return []
                return [r.strip() for r in s.split(',') if r.strip()]

            # Parse ticks sign (positive = profit)
            if cells[7].startswith('-'):
                ticks = -ticks

            # Parse pnl sign
            if cells[8].startswith('-'):
                pnl_usd = -pnl_usd

            # Convert time to ISO format (already UTC in Index.md)
            # entry_time_str is like "07:04:47"
            date_part = session_id.split('_')[0]  # "2026-07-27"
            entry_time = f"{date_part}T{entry_time_str}"
            exit_time = f"{date_part}T{exit_time_str}"

            # Calculate duration_sec
            duration_sec = int(duration_min * 60)

            # Parse enrichment values
            def parse_float(val):
                if val is None or val == '':
                    return None
                try:
                    return float(val)
                except ValueError:
                    return None

            trade = {
                'session_id': session_id,
                'trade_num': trade_num,
                'entry_time': entry_time,
                'exit_time': exit_time,
                'direction': direction,
                'entry_price': entry_price,
                'exit_price': exit_price,
                'qty': 1,
                'ticks': ticks,
                'pnl_usd': pnl_usd,
                'commission_usd': 5.16,
                'exit_type': exit_type,
                'duration_sec': duration_sec,
                'mae_usd': mae_usd,
                'mfe_usd': mfe_usd,
                'grade': grade,
                'rules_followed': parse_rules(rules_followed),
                'rules_violated': parse_rules(rules_violated),
                'pattern_tags': [],  # filled in by pattern parsing
                'notes': notes,
                'confidence': 1.0,  # manually graded
                # Exit quality metrics — read from Markdown
                'potential_ticks_2min': parse_float(potential_ticks_2min),
                'potential_pnl_2min': parse_float(potential_pnl_2min),
                'max_adverse_2min': parse_float(max_adverse_2min),
                'exit_timing_quality': exit_timing_quality,
            }
            trades.append(trade)
        except (ValueError, IndexError) as e:
            print(f"  ⚠️  Skipping malformed row at line {i+1}: {e}")
        i += 1

    return trades, i


def parse_pattern_tags(lines, start_idx, end_idx):
    """Parse pattern tag sections to map patterns to trade numbers.

    Format:
    | `pattern-name` | #1, #2, #3 | 3 |
    | `pattern-name` | #1-5 | 5 |
    | `pattern-name` | #1-3, #5-7 | 2 clusters |
    """
    patterns = {}  # pattern_name -> set of trade_nums

    for i in range(start_idx, min(end_idx, len(lines))):
        line = lines[i].strip()
        if not line.startswith('|'):
            continue

        cells = [c.strip() for c in line.split('|')[1:-1]]
        if len(cells) < 2:
            continue

        # First cell should be a pattern name in backticks
        pattern_match = re.match(r'`(.+)`', cells[0])
        if not pattern_match:
            continue

        pattern_name = pattern_match.group(1)
        trade_refs = cells[1]  # e.g., "#4, #5, #7" or "#15-35" or "#11-13, #15-23"

        trade_nums = parse_trade_refs(trade_refs)
        if pattern_name not in patterns:
            patterns[pattern_name] = set()
        patterns[pattern_name].update(trade_nums)

    return patterns


def parse_trade_refs(refs_str):
    """Parse trade number references like '#4, #5, #7' or '#15-35' or '#11-13, #15-23'.

    Returns a list of trade numbers.
    """
    nums = []
    # Split by comma
    parts = refs_str.split(',')
    for part in parts:
        part = part.strip()
        # Remove # prefix
        part = part.lstrip('#').strip()
        if '-' in part:
            # Range like "15-35"
            range_parts = part.split('-')
            if len(range_parts) == 2:
                try:
                    start = int(range_parts[0])
                    end = int(range_parts[1])
                    nums.extend(range(start, end + 1))
                except ValueError:
                    pass
        else:
            try:
                nums.append(int(part))
            except ValueError:
                pass
    return nums


def enrich_exit_quality(trades, conn):
    """Query DuckDB for 15-sec bar data to calculate exit quality metrics.

    For each trade, scans 8 × 15-sec bars (2 minutes) after exit time.
    """
    for trade in trades:
        exit_time = trade['exit_time']
        direction = trade['direction']
        exit_price = trade['exit_price']
        qty = trade.get('qty', 1)

        # Query 15-sec bars for 2 minutes post-exit
        rows = conn.execute("""
            SELECT bucket, open, high, low, close, volume, delta, vwap
            FROM main.bars_15sec
            WHERE bucket > ?
            ORDER BY bucket ASC
            LIMIT ?
        """, (exit_time, EXIT_SCAN_BARS)).fetchall()

        if rows:
            max_favorable = 0
            max_adverse = 0

            for row in rows:
                high = row[2]
                low = row[3]

                if direction == 'Long':
                    favorable = high - exit_price
                    adverse = exit_price - low
                else:
                    favorable = exit_price - low
                    adverse = high - exit_price

                max_favorable = max(max_favorable, favorable)
                max_adverse = max(max_adverse, adverse)

            trade['potential_ticks_2min'] = round(max_favorable * TICKS_PER_POINT, 1)
            trade['potential_pnl_2min'] = round(max_favorable * qty * TICK_VALUE, 2)
            trade['max_adverse_2min'] = round(max_adverse * qty * TICK_VALUE, 2)

            # Classify exit timing
            actual_ticks = abs(trade['ticks'])
            if max_favorable > 0:
                if actual_ticks >= max_favorable * TICKS_PER_POINT * 0.8:
                    trade['exit_timing_quality'] = 'just_right'
                elif actual_ticks < max_favorable * TICKS_PER_POINT * 0.5:
                    trade['exit_timing_quality'] = 'early'
                else:
                    trade['exit_timing_quality'] = 'late'
            else:
                trade['exit_timing_quality'] = 'neutral'
        else:
            trade['potential_ticks_2min'] = 0
            trade['potential_pnl_2min'] = 0
            trade['max_adverse_2min'] = 0
            trade['exit_timing_quality'] = 'neutral'


def parse_index_md(filepath):
    """Parse the full Trading_Index.md file.

    Returns a list of trade dicts with pattern tags assigned.
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    lines = content.split('\n')

    all_trades = []
    current_patterns = {}  # pattern_name -> set of trade_nums (for current session)
    current_session_id = None

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Detect session header (e.g., "## 📈 2026-07-27_NQ (Session 1 ...)")
        session_match = re.match(r'##\s+.*?(2026-\d{2}-\d{2}(?:_\w+)(?:_\d+)?)', line)
        if session_match:
            # Stop parsing if we hit the template section
            if 'Template' in line:
                break
            # Save patterns from previous session
            if current_session_id and current_patterns:
                for pattern_name, trade_nums in current_patterns.items():
                    for t in all_trades:
                        if t['session_id'] == current_session_id and t['trade_num'] in trade_nums:
                            if pattern_name not in t['pattern_tags']:
                                t['pattern_tags'].append(pattern_name)
                current_patterns = {}

            current_session_id = session_match.group(1)
            i += 1
            continue

        # Detect trade table header
        if line.startswith('| session_id |') or line.startswith('| session_id|'):
            trades, next_i = parse_trade_table(lines, i)
            all_trades.extend(trades)
            i = next_i
            continue

        # Detect pattern tags section
        if 'Pattern Tags' in line or 'Pattern Tags (' in line:
            # Find the table start (next line with |)
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('|'):
                j += 1
            # Parse pattern table until we hit a non-table line
            # (include separator rows — parse_pattern_tags handles them)
            pattern_start = j
            pattern_end = pattern_start
            while pattern_end < len(lines):
                pline = lines[pattern_end].strip()
                if pline.startswith('|'):
                    pattern_end += 1
                else:
                    break

            current_patterns = parse_pattern_tags(lines, pattern_start, pattern_end)
            i = pattern_end
            continue

        i += 1

    # Don't forget the last session's patterns
    if current_session_id and current_patterns:
        for pattern_name, trade_nums in current_patterns.items():
            for t in all_trades:
                if t['session_id'] == current_session_id and t['trade_num'] in trade_nums:
                    if pattern_name not in t['pattern_tags']:
                        t['pattern_tags'].append(pattern_name)

    return all_trades


def main():
    if not os.path.exists(INDEX_MD):
        print(f"❌ Trading_Index.md not found: {INDEX_MD}")
        sys.exit(1)

    print(f"📂 Parsing: {os.path.basename(INDEX_MD)}")

    # Parse markdown
    trades = parse_index_md(INDEX_MD)
    print(f"📊 Parsed {len(trades)} trades from Trading_Index.md")

    # Enrich with exit quality metrics from DuckDB (only for trades missing enrichment data)
    try:
        import duckdb
        conn = duckdb.connect(REPLAY_DB)
        # Only enrich trades that don't already have enrichment data from Markdown
        trades_to_enrich = [t for t in trades if t.get('potential_ticks_2min') is None]
        if trades_to_enrich:
            enrich_exit_quality(trades_to_enrich, conn)
            print(f"📈 Enriched {len(trades_to_enrich)} trades with 15-sec bar exit quality data")
        else:
            print(f"📈 All trades already have enrichment data from Markdown")
        conn.close()
    except Exception as e:
        print(f"⚠️  Bar data enrichment skipped: {e}")

    # Save to JSON
    with open(OUTPUT_JSON, 'w') as f:
        json.dump(trades, f, indent=2, default=str)
    print(f"✅ Migrated trades written to {OUTPUT_JSON}")

    # Print summary
    sessions = {}
    for t in trades:
        sid = t['session_id']
        if sid not in sessions:
            sessions[sid] = {'count': 0, 'pnl': 0, 'wins': 0}
        sessions[sid]['count'] += 1
        sessions[sid]['pnl'] += t['pnl_usd']
        if t['pnl_usd'] > 0:
            sessions[sid]['wins'] += 1

    print(f"\n📈 Migration Summary:")
    for sid in sorted(sessions.keys()):
        s = sessions[sid]
        print(f"   {sid}: {s['count']} trades, {s['wins']}W/{s['count']-s['wins']}L, ${s['pnl']:+,.2f}")

    # Optionally commit to DB
    if '--commit' in sys.argv:
        replace = '--replace' in sys.argv
        print(f"\n📥 Committing to perf.db...")
        conn = sqlite3.connect(PERF_DB)

        # Filter trades: only commit those with grades (manually reviewed)
        # Filter trades: only commit those with grades (manually reviewed)
        valid_grades = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F', '—', '']
        trades_to_commit = [t for t in trades if t.get('grade') in valid_grades]
        skipped = len(trades) - len(trades_to_commit)
        if skipped:
            print(f"⚠️  Skipping {skipped} trades without valid grades (manual review needed)")

        # Import commit_trades function
        sys.path.insert(0, SCRIPT_DIR)
        from commit_trades import commit_trades
        count = commit_trades(trades_to_commit, conn, replace=replace)
        conn.close()

        print(f"✅ Committed {count} trades to perf.db")


if __name__ == '__main__':
    main()
