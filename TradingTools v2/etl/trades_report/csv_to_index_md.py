"""
Convert NinjaTrader Grid CSV to Trading_Index.md format.

Reads a Grid CSV export, enriches with 15-sec bar exit quality data,
and merges into Trading_Index.md using fingerprint matching to preserve
manual edits (grades, rules, notes, patterns).

Usage:
    python csv_to_index_md.py                          # latest CSV, update Index.md
    python csv_to_index_md.py "file.csv"               # specific CSV
    python csv_to_index_md.py --commit                 # update Index.md + commit to DB
    python csv_to_index_md.py --dry-run                # preview changes

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Editing This Script (when format changes or things break)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Key sections to touch when the format changes:

  SESSION DERIVATION  →  derive_session_suffix()  (line ~80)
      Maps entry time → _EU / _MID / _US suffix.
      Boundaries: EU < 11:30, MID < 14:00, US >= 14:00 UTC.
      If session windows change, edit the minutes thresholds here.

  SESSION HEADER PARSING  →  parse_index_md() + parse_full_index_md()
      Regex: r'##\\s+.*?(2026-\\d{2}-\\d{2}_\\w+)'
      Captures full session_id (e.g. 2026-08-03_NQ_EU).
      If header format changes, update both regexes (they must match).

  HEADER SUFFIX DERIVATION  →  derive_session_suffix_from_header()
      Parses time range from header text (e.g. "7:00-11:30 UTC").
      Falls back to time-based derivation if header has no time range.

  FINGERPRINT MATCHING  →  make_fingerprint()  (line ~120)
      Uses (entry_time_HH:MM:SS, entry_price, exit_price, direction).
      Time-of-day only — matches trades across different session dates.
      If the CSV format changes (new columns, different price precision),
      update this function AND the column index assumptions in parse_csv().

  COLUMN LAYOUT (21 columns)  →  parse_csv() + format_trade_row()
      Indices: 0=session_id, 1=trade_num, 2=entry_time, 3=exit_time,
      4=direction, 5=entry_price, 6=exit_price, 7=ticks, 8=pnl_usd,
      9=exit_type, 10=duration_min, 11=mae_usd, 12=mfe_usd,
      13=potential_ticks_2min, 14=potential_pnl_2min,
      15=max_adverse_2min, 16=exit_timing_quality, 17=grade,
      18=rules_followed, 19=rules_violated, 20=notes.
      If columns are added/removed, update: parse_csv(), parse_index_md(),
      parse_full_index_md(), format_trade_row(), and migrate_index_md.py
      (they all share this layout — fix in all 5 places).

  WRITE  →  write_index_md()
      Rebuilds the entire file from scratch each run.
      Session headers lose the "(Session N — HH:MM-HH:MM UTC)" description.
      If you want those back, add a description lookup here.

  DB COMMIT  →  main() --commit flag
      Delegates to migrate_index_md.py --commit --replace.
      See migrate_index_md.py for DB-side logic.

Related docs:
  • E:\\1TradingApp\\INSTRUCTIONS.md          — master instruction index
  • E:\\1TradingApp\\TradingTools\\etl\\trades_report\\README.md
  • E:\\1TradingApp\\TradingTools\\etl\\trades_report\\PLAN.md
  • Trading_Index.md (in Trading sessons/) — the target file
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
import csv
import json
import os
import re
import sys
import glob
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # v2 root: _paths.py
import _paths  # noqa: E402

# ── Paths ────────────────────────────────────────────────────────────────────
# P1.2: the dirname(dirname(SCRIPT_DIR)) hops from TradingTools v2/etl/trades_report
# land on 'TradingTools v2', so TRADING_TOOLS_DIR/miniend/... and
# TRADING_TOOLS_DIR/data/perf.db are both DEAD. Every constant below now comes
# from _paths.py (the single reader for the v2 tree).
import pathlib as _pl
_HERE = _pl.Path(__file__).resolve()
_V2_ROOT = _HERE.parents[2]
if str(_V2_ROOT) not in sys.path:
    sys.path.insert(0, str(_V2_ROOT))
from _paths import (                                  # noqa: E402
    PERF_DB as _PERF_DB,
    REPLAY_DB as _REPLAY_DB,
    V2_TRADING_WORKFLOW_ROOT as _V2_TRADING_WORKFLOW_ROOT,
    V2_TRADING_SESSONS as _V2_TRADING_SESSONS,
    V2_INDEX_MD as _V2_INDEX_MD,
    GRID_CSV_DIR as _GRID_CSV_DIR,
)
SCRIPT_DIR = str(_HERE.parent)
# CSV_DIR must point at a directory that ACTUALLY CONTAINS Grid CSVs.
# GRID_CSV_DIR is populated (Old TradingSessons, 6 CSVs); V2_TRADING_SESSONS is empty.
# A dead dir returns an empty glob and raises nothing -- see tests/test_paths_resolve.py.
CSV_DIR = str(_GRID_CSV_DIR) if os.path.isdir(str(_GRID_CSV_DIR)) \
    else str(_V2_TRADING_SESSIONS) if os.path.isdir(str(_V2_TRADING_SESSIONS)) \
    else str(_V2_TRADING_WORKFLOW_ROOT)
INDEX_MD = str(_V2_INDEX_MD)
REPLAY_DB = str(_REPLAY_DB)
PERF_DB = str(_PERF_DB)

# ── Config ───────────────────────────────────────────────────────────────────
TICKS_PER_POINT = 4      # NQ: 0.25 tick = 1 point
TICK_VALUE = 5.0         # NQ: $5 per tick
EXIT_SCAN_BARS = 8       # 2 minutes of 15-sec bars
COMMISSION_USD = 5.16

# ── Helpers ──────────────────────────────────────────────────────────────────

def clean_money(val):
    """Strip $ and commas, handle (615.16) format."""
    if val is None:
        return 0.0
    s = str(val).replace('$', '').replace(',', '').strip()
    if s.startswith('(') and s.endswith(')'):
        s = '-' + s[1:-1]
    return float(s)


def parse_timestamp(ts_str):
    """Parse NinjaTrader timestamp like '7/28/2026 9:02:00 AM' — already UTC."""
    return datetime.strptime(ts_str.strip(), '%m/%d/%Y %I:%M:%S %p')


def extract_session_date_from_filename(filename):
    """Extract YYYY-MM-DD from filename like 'NinjaTrader Grid 2026-08-04 11-37 PM.csv'.

    Fallback only — the real session date comes from the trade entry_time.
    """
    m = re.search(r'(\d{4}-\d{2}-\d{2})', filename)
    return m.group(1) if m else None


def extract_session_date_from_trades(trades):
    """Derive the actual session date from the first trade's entry_time.

    The CSV filename date is the export date (when the file was saved),
    NOT the date the trades were executed.  Using the trade's entry_time
    ensures session_id matches the actual trading session — critical for
    replay sessions where the export happens days later.
    """
    if not trades:
        return None
    first = trades[0].get('entry_time', '')
    if not first:
        return None
    # entry_time is ISO format: "2026-08-03T07:24:08"
    return first[:10]  # YYYY-MM-DD


def derive_session_suffix(entry_time_str):
    """Derive session suffix (_EU, _MID, _US) from entry time.

    Session boundaries (UTC):
      EU:  7:00  – 11:30
      MID: 11:30 – 14:00
      US:  14:00 – 17:00
    """
    if 'T' in entry_time_str:
        time_part = entry_time_str.split('T')[1][:8]
    else:
        time_part = entry_time_str[:8]

    parts = time_part.split(':')
    hh, mm = int(parts[0]), int(parts[1])
    minutes = hh * 60 + mm

    if minutes < 11 * 60 + 30:
        return '_EU'
    elif minutes < 14 * 60:
        return '_MID'
    else:
        return '_US'


def derive_session_suffix_from_header(header_text):
    """Derive session suffix from section header text.

    Parses the time range from headers like:
      '## 📈 2026-08-03_NQ (Session 1 — 7:00-11:30 UTC)'
    """
    m = re.search(r'(\d{1,2}):(\d{2})-(\d{1,2}):(\d{2})', header_text)
    if not m:
        return None
    start_h, start_m = int(m.group(1)), int(m.group(2))
    start_minutes = start_h * 60 + start_m

    if start_minutes < 11 * 60 + 30:
        return '_EU'
    elif start_minutes < 14 * 60:
        return '_MID'
    else:
        return '_US'


def make_fingerprint(trade):
    """Unique fingerprint for a trade: (entry_time_of_day, entry_price, exit_price, direction).
    
    Uses only time-of-day (HH:MM:SS) to match trades across different session dates
    (e.g., practice date 2026-07-28 vs real date 2026-08-04).
    """
    entry = trade.get('entry_time', '')
    # Extract time-of-day only (HH:MM:SS)
    if 'T' in entry:
        entry = entry.split('T')[1][:8]  # "2026-07-28T08:12:15" -> "08:12:15"
    elif len(entry) >= 8 and ':' in entry:
        entry = entry[:8]  # Already HH:MM:SS format
    return (trade.get('session_id', ''), entry, trade.get('entry_price'),
            trade.get('exit_price'), trade.get('direction'))


def parse_csv(filepath):
    """Parse NinjaTrader Grid CSV into list of trade dicts with UTC timestamps."""
    trades = []
    filename = os.path.basename(filepath)
    session_date = extract_session_date_from_filename(filename)  # fallback: export date
    session_id = f"{session_date}_NQ" if session_date else "unknown_NQ"

    with open(filepath, 'r', newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            entry_time = parse_timestamp(row['Entry time'])
            exit_time = parse_timestamp(row['Exit time'])

            direction = row['Market pos.'].strip()
            entry_price = float(row['Entry price'])
            exit_price = float(row['Exit price'])

            # Calculate ticks (signed: positive = profit)
            if direction == 'Long':
                ticks = (exit_price - entry_price) * TICKS_PER_POINT
            else:
                ticks = (entry_price - exit_price) * TICKS_PER_POINT

            profit = clean_money(row['Profit'])
            mae = clean_money(row['MAE'])
            mfe = clean_money(row['MFE'])
            etd = clean_money(row['ETD'])

            trade = {
                'session_id': session_id,
                'trade_num': int(row['Trade number']),
                'instrument': row['Instrument'].split()[0],
                'direction': direction,
                'qty': int(row['Qty']),
                'entry_price': entry_price,
                'exit_price': exit_price,
                'entry_time': entry_time.isoformat(),  # UTC, keep as-is
                'exit_time': exit_time.isoformat(),
                'entry_name': row['Entry name'],
                'exit_name': row['Exit name'],
                'profit': profit,
                'pnl_usd': profit,
                'commission_usd': COMMISSION_USD,
                'mae_usd': mae,
                'mfe_usd': mfe,
                'duration_sec': int(etd),
                'exit_type': row['Exit name'],
                'ticks': round(ticks, 1),
                # Manual fields (will be filled from Index.md or left blank)
                'grade': '',
                'rules_followed': [],
                'rules_violated': [],
                'pattern_tags': [],
                'notes': '',
                'confidence': 0.5,
                # Exit quality (enriched later)
                'potential_ticks_2min': None,
                'potential_pnl_2min': None,
                'max_adverse_2min': None,
                'exit_timing_quality': None,
            }
            trades.append(trade)

    # CSV is reverse chronological (newest first), sort chronologically
    trades.sort(key=lambda t: t['entry_time'])
    # Renumber trade_num sequentially
    for i, t in enumerate(trades):
        t['trade_num'] = i + 1

    return trades


def enrich_exit_quality(trades, conn):
    """Add exit timing quality metrics from 15-sec bars."""
    for trade in trades:
        exit_time = trade['exit_time']
        direction = trade['direction']
        exit_price = trade['exit_price']
        qty = trade.get('qty', 1)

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
                high, low = row[2], row[3]
                if direction == 'Long':
                    favorable = high - exit_price
                    adverse = exit_price - low
                else:
                    favorable = exit_price - low
                    adverse = high - exit_price
                max_favorable = max(max_favorable, favorable)
                max_adverse = max(max_adverse, adverse)

            trade['potential_ticks_2min'] = round(max_favorable * TICKS_PER_POINT, 1)
            trade['potential_pnl_2min'] = round(max_favorable * qty * TICK_VALUE * TICKS_PER_POINT, 2)
            trade['max_adverse_2min'] = round(max_adverse * qty * TICK_VALUE * TICKS_PER_POINT, 2)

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
    """Parse Trading_Index.md and return dict: fingerprint -> trade_dict (with manual fields)."""
    if not os.path.exists(filepath):
        return {}

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    trades_by_fingerprint = {}
    current_session_id = None

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Session header — capture full session_id including suffix (e.g. 2026-08-03_NQ_EU)
        session_match = re.match(r'##\s+.*?(2026-\d{2}-\d{2}_\w+)', line)
        if session_match:
            current_session_id = session_match.group(1)
            # Derive suffix from header time range for pattern matching
            header_suffix = derive_session_suffix_from_header(line)
            if header_suffix:
                current_session_id = f"{current_session_id}{header_suffix}"
            i += 1
            continue

        # Trade table header
        if line.startswith('| session_id |') or line.startswith('| session_id|'):
            i += 2  # skip header + separator
            while i < len(lines):
                line = lines[i].strip()
                if not line or not line.startswith('|'):
                    break
                cells = [c.strip().replace('**', '') for c in line.split('|')[1:-1]]
                # Support both old (17) and new (21) column formats
                while len(cells) < 21:
                    cells.append('')
                if len(cells) < 17:
                    i += 1
                    continue
                if 'Total' in cells[0] or 'Metric' in cells[0]:
                    break

                try:
                    session_id = cells[0]
                    trade_num = int(cells[1])
                    entry_time = cells[2]
                    exit_time = cells[3]
                    direction = cells[4]
                    entry_price = float(cells[5])
                    exit_price = float(cells[6])
                    # New enrichment columns at indices 13-16 (0-based after session_id, trade_num, entry_time, exit_time, direction, entry_price, exit_price, ticks, pnl_usd, exit_type, duration_min, mae_usd, mfe_usd)
                    # Old format: grade at 13, rules_followed at 14, rules_violated at 15, notes at 16
                    # New format: potential_ticks_2min at 13, potential_pnl_2min at 14, max_adverse_2min at 15, exit_timing_quality at 16, grade at 17, rules_followed at 18, rules_violated at 19, notes at 20
                    if len(cells) >= 21:
                        # New 21-column format
                        grade = cells[17]
                        rules_followed = cells[18]
                        rules_violated = cells[19]
                        notes = cells[20] if len(cells) > 20 else ''
                    else:
                        # Old 17-column format
                        grade = cells[13]
                        rules_followed = cells[14]
                        rules_violated = cells[15]
                        notes = cells[16] if len(cells) > 16 else ''

                    # Parse rules
                    def parse_rules(s):
                        if s == '—' or not s:
                            return []
                        return [r.strip() for r in s.split(',') if r.strip()]

                    # Build fingerprint using time-of-day only (HH:MM:SS) to match across dates
                    # Fingerprint MUST match make_fingerprint(): session_id first.
                    fingerprint = (session_id, entry_time, entry_price, exit_price, direction)

                    trades_by_fingerprint[fingerprint] = {
                        'session_id': session_id,
                        'trade_num': trade_num,
                        'grade': grade,
                        'rules_followed': parse_rules(rules_followed),
                        'rules_violated': parse_rules(rules_violated),
                        'notes': notes,
                        'pattern_tags': [],  # patterns parsed separately
                    }
                except (ValueError, IndexError):
                    pass
                i += 1
            continue

        # Pattern tags section
        if 'Pattern Tags' in line or 'Pattern Tags (' in line:
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('|'):
                j += 1
            pattern_start = j
            pattern_end = pattern_start
            while pattern_end < len(lines):
                pline = lines[pattern_end].strip()
                if pline.startswith('|'):
                    pattern_end += 1
                else:
                    break
            # Parse patterns for current session
            patterns = parse_pattern_tags(lines, pattern_start, pattern_end)
            if current_session_id and patterns:
                for pattern_name, trade_nums in patterns.items():
                    for fp, tdata in trades_by_fingerprint.items():
                        if tdata['session_id'] == current_session_id and tdata['trade_num'] in trade_nums:
                            if pattern_name not in tdata['pattern_tags']:
                                tdata['pattern_tags'].append(pattern_name)
            i = pattern_end
            continue

        i += 1

    return trades_by_fingerprint


def parse_pattern_tags(lines, start_idx, end_idx):
    """Parse pattern tag table: | `pattern-name` | #1, #2 | count |"""
    patterns = {}
    for i in range(start_idx, min(end_idx, len(lines))):
        line = lines[i].strip()
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.split('|')[1:-1]]
        if len(cells) < 2:
            continue
        pattern_match = re.match(r'`(.+)`', cells[0])
        if not pattern_match:
            continue
        pattern_name = pattern_match.group(1)
        trade_refs = cells[1]
        trade_nums = parse_trade_refs(trade_refs)
        if pattern_name not in patterns:
            patterns[pattern_name] = set()
        patterns[pattern_name].update(trade_nums)
    return patterns


def parse_trade_refs(refs_str):
    """Parse '#4, #5, #7' or '#15-35' into list of ints."""
    nums = []
    for part in refs_str.split(','):
        part = part.strip().lstrip('#').strip()
        if '-' in part:
            try:
                start, end = map(int, part.split('-'))
                nums.extend(range(start, end + 1))
            except ValueError:
                pass
        else:
            try:
                nums.append(int(part))
            except ValueError:
                pass
    return nums


def parse_full_index_md(filepath):
    """Parse Trading_Index.md and return list of complete trade dicts (for other sessions)."""
    if not os.path.exists(filepath):
        return []

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    all_trades = []
    current_session_id = None
    current_patterns = {}

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Session header — capture full session_id including suffix (e.g. 2026-08-03_NQ_EU)
        session_match = re.match(r'##\s+.*?(2026-\d{2}-\d{2}_\w+)', line)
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

        # Trade table header
        if line.startswith('| session_id |') or line.startswith('| session_id|'):
            i += 2  # skip header + separator
            while i < len(lines):
                line = lines[i].strip()
                if not line or not line.startswith('|'):
                    break
                cells = [c.strip().replace('**', '') for c in line.split('|')[1:-1]]
                # Support both old (17) and new (21) column formats
                while len(cells) < 21:
                    cells.append('')
                if len(cells) < 17:
                    i += 1
                    continue
                if 'Total' in cells[0] or 'Metric' in cells[0]:
                    break

                try:
                    session_id = cells[0]
                    trade_num = int(cells[1])
                    entry_time = cells[2]
                    exit_time = cells[3]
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
                        grade = cells[17]
                        rules_followed = cells[18]
                        rules_violated = cells[19]
                        notes = cells[20] if len(cells) > 20 else ''
                    else:
                        # Old 17-column format
                        grade = cells[13]
                        rules_followed = cells[14]
                        rules_violated = cells[15]
                        notes = cells[16] if len(cells) > 16 else ''

                    # Parse rules
                    def parse_rules(s):
                        if s == '—' or not s:
                            return []
                        return [r.strip() for r in s.split(',') if r.strip()]

                    # Parse ticks sign
                    if cells[7].startswith('-'):
                        ticks = -ticks
                    # Parse pnl sign
                    if cells[8].startswith('-'):
                        pnl_usd = -pnl_usd

                    # Convert time to ISO format
                    date_part = session_id.split('_')[0]
                    entry_time_iso = f"{date_part}T{entry_time}"
                    exit_time_iso = f"{date_part}T{exit_time}"
                    duration_sec = int(duration_min * 60)

                    trade = {
                        'session_id': session_id,
                        'trade_num': trade_num,
                        'entry_time': entry_time_iso,
                        'exit_time': exit_time_iso,
                        'direction': direction,
                        'entry_price': entry_price,
                        'exit_price': exit_price,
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
                        'pattern_tags': [],
                        'notes': notes,
                        'confidence': 1.0 if grade else 0.5,
                        'potential_ticks_2min': None,
                        'potential_pnl_2min': None,
                        'max_adverse_2min': None,
                        'exit_timing_quality': None,
                    }
                    all_trades.append(trade)
                except (ValueError, IndexError):
                    pass
                i += 1
            continue

        # Pattern tags section
        if 'Pattern Tags' in line or 'Pattern Tags (' in line:
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('|'):
                j += 1
            pattern_start = j
            pattern_end = pattern_start
            while pattern_end < len(lines):
                pline = lines[pattern_end].strip()
                if pline.startswith('|'):
                    pattern_end += 1
                else:
                    break
            patterns = parse_pattern_tags(lines, pattern_start, pattern_end)
            if current_session_id and patterns:
                for pattern_name, trade_nums in patterns.items():
                    for t in all_trades:
                        if t['session_id'] == current_session_id and t['trade_num'] in trade_nums:
                            if pattern_name not in t['pattern_tags']:
                                t['pattern_tags'].append(pattern_name)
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


def format_trade_row(trade):
    """Format a trade dict as a markdown table row."""
    # Time format: HH:MM:SS (from ISO)
    entry_time = trade['entry_time'].split('T')[1][:8] if 'T' in trade['entry_time'] else trade['entry_time']
    exit_time = trade['exit_time'].split('T')[1][:8] if 'T' in trade['exit_time'] else trade['exit_time']

    # Ticks with sign
    ticks = trade.get('ticks', 0)
    ticks_str = f"+{ticks}" if ticks > 0 else str(ticks)

    # P&L with sign
    pnl = trade.get('pnl_usd', 0)
    pnl_str = f"+{pnl:.2f}" if pnl > 0 else f"{pnl:.2f}"

    # Duration in minutes
    duration_min = round(trade.get('duration_sec', 0) / 60, 1)

    # Enrichment fields
    pot_ticks = trade.get('potential_ticks_2min')
    pot_pnl = trade.get('potential_pnl_2min')
    max_adv = trade.get('max_adverse_2min')
    exit_qual = trade.get('exit_timing_quality', '')

    pot_ticks_str = f"{pot_ticks:.1f}" if pot_ticks is not None else ''
    pot_pnl_str = f"{pot_pnl:.2f}" if pot_pnl is not None else ''
    max_adv_str = f"{max_adv:.2f}" if max_adv is not None else ''

    # Rules
    def fmt_rules(rules):
        if not rules:
            return '—'
        return ', '.join(rules)

    # Notes
    notes = trade.get('notes', '')

    return (f"| {trade['session_id']} | {trade['trade_num']} | {entry_time} | {exit_time} | "
            f"{trade['direction']} | {trade['entry_price']:.2f} | {trade['exit_price']:.2f} | "
            f"{ticks_str} | {pnl_str} | {trade.get('exit_type', '')} | {duration_min} | "
            f"{trade.get('mae_usd', 0):.0f} | {trade.get('mfe_usd', 0):.0f} | "
            f"{pot_ticks_str} | {pot_pnl_str} | {max_adv_str} | {exit_qual} | "
            f"{trade.get('grade', '')} | {fmt_rules(trade.get('rules_followed'))} | "
            f"{fmt_rules(trade.get('rules_violated'))} | {notes} |")


def write_index_md(trades_by_session, output_path):
    """Write trades grouped by session to Trading_Index.md."""
    lines = [
        "# Trading Index — Session Trade Log",
        "",
        "> **Purpose:** Simple index of all trades across sessions for pattern tracking until DuckDB schema is finalized.",
        "> **Format:** One row per trade. Append new sessions at bottom.",
        "> **Source:** NinjaTrader Grid exports + rule-based grading.",
        "",
        "---",
        "",
        "## 📊 Index Schema",
        "",
        "| Field | Description |",
        "|-------|-------------|",
        "| `session_id` | YYYY-MM-DD_INSTRUMENT |",
        "| `trade_num` | Sequential within session |",
        "| `entry_time` | UTC entry timestamp |",
        "| `exit_time` | UTC exit timestamp |",
        "| `direction` | Long / Short |",
        "| `entry_price` | Entry price |",
        "| `exit_price` | Exit price |",
        "| `ticks` | Net ticks (positive = profit) |",
        "| `pnl_usd` | Net P&L including commission |",
        "| `exit_type` | Target1 / Stop1 / Close / Stop |",
        "| `duration_min` | Hold time in minutes |",
        "| `mae_usd` | Max Adverse Excursion |",
        "| `mfe_usd` | Max Favorable Excursion |",
        "| `potential_ticks_2min` | Max favorable ticks in 2 min post-exit |",
        "| `potential_pnl_2min` | Max favorable P&L in 2 min post-exit |",
        "| `max_adverse_2min` | Max adverse P&L in 2 min post-exit |",
        "| `exit_timing_quality` | early / just_right / late / neutral |",
        "| `grade` | A+ / A / B+ / B / B- / C+ / C / C- / D / F |",
        "| `rules_followed` | Comma-separated rule IDs |",
        "| `rules_violated` | Comma-separated rule IDs |",
        "| `notes` | Key observation |",
        "",
        "---",
        ""
    ]

    for session_id in sorted(trades_by_session.keys()):
        trades = trades_by_session[session_id]
        if not trades:
            continue

        lines.append(f"## 📈 {session_id}")
        lines.append("")
        lines.append("| session_id | trade_num | entry_time | exit_time | direction | entry_price | exit_price | ticks | pnl_usd | exit_type | duration_min | mae_usd | mfe_usd | potential_ticks_2min | potential_pnl_2min | max_adverse_2min | exit_timing_quality | grade | rules_followed | rules_violated | notes |")
        lines.append("|------------|-----------|------------|-----------|-----------|-------------|------------|-------|---------|-----------|--------------|---------|---------|----------------------|--------------------|------------------|---------------------|-------|----------------|----------------|-------|")

        for trade in trades:
            lines.append(format_trade_row(trade))

        lines.append("")
        lines.append("---")
        lines.append("")

    # Template section
    lines.extend([
        "## 📝 Template for New Sessions",
        "",
        "Copy this template when adding a new session:",
        "",
        "```markdown",
        "## 📈 YYYY-MM-DD_INSTRUMENT (Session N — Description)",
        "",
        "| session_id | trade_num | entry_time | exit_time | direction | entry_price | exit_price | ticks | pnl_usd | exit_type | duration_min | mae_usd | mfe_usd | potential_ticks_2min | potential_pnl_2min | max_adverse_2min | exit_timing_quality | grade | rules_followed | rules_violated | notes |",
        "|------------|-----------|------------|-----------|-----------|-------------|------------|-------|---------|-----------|--------------|---------|---------|----------------------|--------------------|------------------|---------------------|-------|----------------|----------------|-------|",
        "| YYYY-MM-DD_INSTRUMENT | 1 | HH:MM:SS | HH:MM:SS | Long/Short | XXXXX.XX | XXXXX.XX | +X.XX | +XXX.XX | Target1/Stop1/Close | X.X | XXX | XXX | XX.X | XX.XX | XX.XX | early/just_right/late | A | R-ENTRY-XX, R-MGMT-XX | — / R-ENTRY-XX | Description |",
        "```",
        "",
        "**Rules:**",
        "- `session_id` format: `YYYY-MM-DD_INSTRUMENT` (e.g., `2026-07-29_NQ`) or `YYYY-MM-DD_INSTRUMENT_HHMM` for multiple sessions same day",
        "- `trade_num` sequential within session starting at 1",
        "- Times in **UTC** (HH:MM:SS)",
        "- `rules_violated`: use `—` for none, comma-separated for multiple",
        "- `notes`: keep concise, one line",
        "",
        "---",
        "",
        f"*Index updated: {datetime.now().strftime('%Y-%m-%d')}*",
        "*Source: NinjaTrader Grid exports + rule-based grading* ✨"
    ])

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


def find_latest_csv():
    """Find latest NinjaTrader Grid CSV in Trading sessons folder."""
    pattern = os.path.join(CSV_DIR, 'NinjaTrader Grid *.csv')
    files = glob.glob(pattern)
    if not files:
        return None
    return max(files, key=os.path.getmtime)


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Convert Grid CSV to Trading_Index.md')
    parser.add_argument('csv_file', nargs='?', help='Path to CSV file (default: latest)')
    parser.add_argument('--commit', action='store_true', help='Also commit to perf.db via migrate_index_md.py')
    parser.add_argument('--dry-run', action='store_true', help='Preview changes without writing')
    parser.add_argument('--index', default=None, help='Target Trading_Index.md path (default: v1 corpus)')
    args = parser.parse_args()

    if args.index:
        global INDEX_MD
        INDEX_MD = args.index

    # Find CSV
    if args.csv_file:
        csv_path = args.csv_file
        if not os.path.isabs(csv_path):
            csv_path = os.path.join(CSV_DIR, csv_path)
    else:
        csv_path = find_latest_csv()
        if not csv_path:
            print("❌ No NinjaTrader Grid CSV found in Trading sessons folder")
            sys.exit(1)

    print(f"📂 Reading: {os.path.basename(csv_path)}")

    # Parse CSV
    csv_trades = parse_csv(csv_path)
    print(f"📊 Parsed {len(csv_trades)} trades from CSV")

    # Override session_id with actual trade date + session suffix (not export date from filename)
    real_date = extract_session_date_from_trades(csv_trades)
    if real_date:
        old_sid = csv_trades[0].get('session_id', '')
        for t in csv_trades:
            suffix = derive_session_suffix(t['entry_time'])
            t['session_id'] = f"{real_date}_NQ{suffix}"
        if old_sid != f"{real_date}_NQ":
            print(f"📅 Corrected session date: {old_sid} → {real_date}_NQ (from trade entry_time)")
        else:
            print(f"📅 Session date: {real_date}_NQ (from trade entry_time)")

    # Enrich with exit quality
    try:
        import duckdb
        conn = duckdb.connect(REPLAY_DB)
        enrich_exit_quality(csv_trades, conn)
        conn.close()
        print(f"📈 Enriched with 15-sec bar exit quality")
    except Exception as e:
        print(f"⚠️  Bar enrichment skipped: {e}")

    # Parse existing Index.md BEFORE any writes
    existing_by_fp = parse_index_md(INDEX_MD)
    full_existing_trades = parse_full_index_md(INDEX_MD)
    print(f"📚 Loaded {len(existing_by_fp)} existing trades from Trading_Index.md")

    # Merge: match by fingerprint
    merged_by_session = {}
    new_count = 0
    updated_count = 0
    matched_fingerprints = set()

    for trade in csv_trades:
        fp = make_fingerprint(trade)
        if fp in existing_by_fp:
            # Existing trade: preserve manual fields, but use NEW session_id (real date)
            existing = existing_by_fp[fp]
            trade['grade'] = existing.get('grade', '')
            trade['rules_followed'] = existing.get('rules_followed', [])
            trade['rules_violated'] = existing.get('rules_violated', [])
            trade['pattern_tags'] = existing.get('pattern_tags', [])
            trade['notes'] = existing.get('notes', '')
            trade['confidence'] = 1.0  # manually graded
            updated_count += 1
            matched_fingerprints.add(fp)
        else:
            # New trade: manual fields stay blank
            new_count += 1

        # Group by session_id (from filename date - real date)
        sid = trade['session_id']
        if sid not in merged_by_session:
            merged_by_session[sid] = []
        merged_by_session[sid].append(trade)

    # Also include any existing trades not in CSV (other sessions)
    for trade in full_existing_trades:
        fp = make_fingerprint(trade)
        if fp in matched_fingerprints:
            continue  # already handled, moved to new session
        # Also check if this trade is already in merged_by_session (from CSV)
        already_merged = False
        for sid, trades in merged_by_session.items():
            for t in trades:
                if make_fingerprint(t) == fp:
                    already_merged = True
                    break
            if already_merged:
                break
        if already_merged:
            continue
        sid = trade['session_id']
        if sid not in merged_by_session:
            merged_by_session[sid] = []
        merged_by_session[sid].append(trade)

    # Sort trades within each session by trade_num
    for sid in merged_by_session:
        merged_by_session[sid].sort(key=lambda t: t.get('trade_num', 0))

    # Deduplicate: remove trades with same fingerprint within each session
    for sid in merged_by_session:
        seen = set()
        deduped = []
        for trade in merged_by_session[sid]:
            fp = make_fingerprint(trade)
            if fp not in seen:
                seen.add(fp)
                deduped.append(trade)
        merged_by_session[sid] = deduped

    print(f"\n📋 Merge Summary:")
    print(f"   New trades: {new_count}")
    print(f"   Updated (preserved manual): {updated_count}")
    print(f"   Sessions: {list(merged_by_session.keys())}")

    if args.dry_run:
        print("\n🔍 DRY RUN — would write to Trading_Index.md")
        for sid, trades in merged_by_session.items():
            print(f"   {sid}: {len(trades)} trades")
        return

    # Write updated Index.md
    write_index_md(merged_by_session, INDEX_MD)
    print(f"\n✅ Updated Trading_Index.md")

    # Optionally commit to DB
    if args.commit:
        print(f"\n📥 Committing to perf.db...")
        sys.path.insert(0, SCRIPT_DIR)
        from migrate_index_md import main as migrate_main
        # Temporarily replace sys.argv for migrate script
        old_argv = sys.argv
        sys.argv = ['migrate_index_md.py', '--commit', '--replace']
        try:
            migrate_main()
        finally:
            sys.argv = old_argv


if __name__ == '__main__':
    main()