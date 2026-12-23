"""
Manual CLI review of enriched trades.

Reads enriched_trades.json (from parse_grid_csv.py), displays each trade
with full context, and prompts for manual grading: grade, rules followed,
rules violated, pattern tags, notes, and confidence.

No automatic rule detection — all grading is manual, using Trading_Index.md
as a reference for consistent grading.

Usage:
    python review_trades.py enriched_trades.json
    python review_trades.py enriched_trades.json --output reviewed_trades.json
"""
import json
import os
import sys
from datetime import datetime

# ── Paths ────────────────────────────────────────────────────────────────────
# v2 strip (S7 Step 1): the v1 dirname() hops land on 'TradingTools v2' and then
# look for a miniend/ node that does not exist in v2 -- a dead path. Resolve through
# _paths.py (the v2 root anchor), exactly like the sibling ETL scripts in this dir.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_V2_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))  # 'TradingTools v2'
if _V2_ROOT not in sys.path:
    sys.path.insert(0, _V2_ROOT)
import _paths  # noqa: E402
INDEX_MD = str(_paths.OUT_ROOT / "Trading_Index.md")

# ── Valid grades ─────────────────────────────────────────────────────────────
VALID_GRADES = ['A+', 'A', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F']

# ── Reference rules from TradingRuleBook ─────────────────────────────────────
ALL_RULES = [
    'R-LIQ-01', 'R-LIQ-02', 'R-LIQ-03', 'R-LIQ-04', 'R-LIQ-05',
    'R-LIQ-06', 'R-LIQ-07',
    'R-ENTRY-01', 'R-ENTRY-02', 'R-ENTRY-03', 'R-ENTRY-04', 'R-ENTRY-05',
    'R-ENTRY-06', 'R-ENTRY-07', 'R-ENTRY-08', 'R-ENTRY-09',
    'R-MGMT-01', 'R-MGMT-02', 'R-MGMT-03', 'R-MGMT-04', 'R-MGMT-05', 'R-MGMT-06',
    'R-MISTAKE-01', 'R-MISTAKE-02', 'R-MISTAKE-03', 'R-MISTAKE-04',
    'R-SESSION-01', 'R-SESSION-02', 'R-SESSION-03',
]

# ── Common pattern tags ──────────────────────────────────────────────────────
COMMON_PATTERNS = [
    'clean-scalp', 'early-entry-anticipation', 'averaging-into-loser',
    'trading-levels-backwards', 'correct-level-trade', 'manual-close-violation',
    'revenge-trade', 'hope-trade', 'structure-break', 'range-trade',
    'trend-follow', 'fade-trade', 'exhaustion-long', 'exhaustion-short',
    'pre-london-range-fade', 'london-open-bias-fight', 'digestion-violation',
    'whipsaw', 'revenge-cluster', '12:00-selloff-long',
    'post-12:30-trend-short', 'structural-short', 'structural-long',
    'transition-period', 'late-session-tilt',
]


def load_reference_trades():
    """Load trades from Trading_Index.md for reference during review.

    Returns a dict mapping (direction, time_of_day) → list of similar trades.
    """
    if not os.path.exists(INDEX_MD):
        return {}

    try:
        with open(INDEX_MD, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        return {}

    # Simple extraction: find trade rows and group by direction + hour
    references = {}
    lines = content.split('\n')
    for line in lines:
        if not line.strip().startswith('|') or line.strip().startswith('|---'):
            continue
        cells = [c.strip() for c in line.split('|')[1:-1]]
        if len(cells) < 17:
            continue
        if cells[0].startswith('**') or 'Total' in cells[0] or 'Metric' in cells[0]:
            continue
        try:
            direction = cells[4]
            entry_time = cells[2]
            hour = entry_time.split(':')[0]
            key = (direction, hour)
            if key not in references:
                references[key] = []
            references[key].append({
                'trade_num': cells[1],
                'direction': direction,
                'entry_price': cells[5],
                'exit_price': cells[6],
                'pnl_usd': cells[8],
                'grade': cells[13],
                'rules_violated': cells[15],
                'notes': cells[16] if len(cells) > 16 else '',
            })
        except (ValueError, IndexError):
            continue

    return references


def show_reference(trade, references):
    """Show similar trades from Trading_Index.md for reference."""
    direction = trade.get('direction', '')
    entry_time = trade.get('entry_time', '')
    try:
        hour = entry_time.split('T')[1].split(':')[0]
    except (IndexError, AttributeError):
        hour = ''

    key = (direction, hour)
    similar = references.get(key, [])
    if similar:
        print(f"  📚 Reference trades (same direction + hour from Index.md):")
        for ref in similar[:3]:  # show up to 3
            print(f"    #{ref['trade_num']} {ref['direction']} "
                  f"{ref['entry_price']}→{ref['exit_price']} "
                  f"P&L:{ref['pnl_usd']} Grade:{ref['grade']} "
                  f"Violations:{ref['rules_violated']}")
            if ref['notes']:
                print(f"      Notes: {ref['notes']}")


def display_trade(trade, index, total):
    """Display a trade with full context for review."""
    print(f"\n{'='*70}")
    print(f"  Trade #{trade.get('trade_num', '?')} — {trade.get('direction', '?')} "
          f"{trade.get('instrument', 'NQ')} @ {trade.get('entry_price', '?')} "
          f"→ {trade.get('exit_price', '?')} "
          f"(${trade.get('pnl_usd', 0):+,.2f})")
    print(f"  [{index+1}/{total}]")
    print(f"  Entry: {trade.get('entry_time', '?')} UTC | "
          f"Exit: {trade.get('exit_time', '?')} UTC")
    print(f"  Duration: {trade.get('duration_sec', '?')}s | "
          f"MAE: ${trade.get('mae_usd', 0):,.2f} | "
          f"MFE: ${trade.get('mfe_usd', 0):,.2f}")
    print(f"  Exit type: {trade.get('exit_type', '?')} | "
          f"Exit timing: {trade.get('exit_timing_quality', 'N/A')}")

    # Bar context
    if trade.get('entry_bar_bucket'):
        print(f"  Bar context (15-sec @ entry):")
        print(f"    Bucket: {trade.get('entry_bar_bucket')}")
        print(f"    O:{trade.get('entry_bar_open')} H:{trade.get('entry_bar_high')} "
              f"L:{trade.get('entry_bar_low')} C:{trade.get('entry_bar_close')}")
        print(f"    Vol:{trade.get('entry_bar_volume')} Δ:{trade.get('entry_bar_delta')} "
              f"VWAP:{trade.get('entry_bar_vwap')}")

    # Exit quality
    if trade.get('potential_pnl_2min') is not None:
        print(f"  Exit quality (2-min post-exit):")
        print(f"    Potential P&L: ${trade.get('potential_pnl_2min', 0):+,.2f} | "
              f"Max adverse: ${trade.get('max_adverse_2min', 0):,.2f} | "
              f"Timing: {trade.get('exit_timing_quality', 'N/A')}")

    # Show reference trades
    show_reference(trade, load_reference_trades())


def prompt_with_default(prompt, default=''):
    """Prompt user with a default value. Returns default if empty input."""
    if default:
        result = input(f"  {prompt} [{default}]: ").strip()
        return result if result else default
    else:
        return input(f"  {prompt}: ").strip()


def prompt_grade(default=''):
    """Prompt for a valid grade."""
    while True:
        result = prompt_with_default("Grade (A+/A/B+/B/B-/C+/C/C-/D/F)", default)
        if result in VALID_GRADES:
            return result
        print(f"    ❌ Invalid grade '{result}'. Valid: {', '.join(VALID_GRADES)}")


def prompt_rules(prompt, default=None):
    """Prompt for comma-separated rule IDs."""
    default_str = ', '.join(default) if default else ''
    result = prompt_with_default(prompt, default_str)
    if not result:
        return []
    return [r.strip() for r in result.split(',') if r.strip()]


def prompt_patterns(default=None):
    """Prompt for comma-separated pattern tags."""
    default_str = ', '.join(default) if default else ''
    result = prompt_with_default("Pattern tags (comma-sep)", default_str)
    if not result:
        return []
    return [p.strip() for p in result.split(',') if p.strip()]


def prompt_confidence(default=0.85):
    """Prompt for a confidence score between 0.0 and 1.0."""
    while True:
        result = prompt_with_default("Confidence (0.0-1.0)", str(default))
        try:
            val = float(result)
            if 0.0 <= val <= 1.0:
                return val
            print(f"    ❌ Must be between 0.0 and 1.0")
        except ValueError:
            print(f"    ❌ Invalid number '{result}'")


def review_trade(trade, total, index):
    """Interactive review of a single trade. Returns the reviewed trade dict."""
    display_trade(trade, index, total)

    print(f"\n  ── Manual Review ──")

    # Grade
    grade = prompt_grade(trade.get('grade', ''))

    # Rules followed
    rules_followed = prompt_rules("Rules followed (comma-sep)",
                                   trade.get('rules_followed'))

    # Rules violated
    rules_violated = prompt_rules("Rules violated (comma-sep)",
                                   trade.get('rules_violated'))

    # Pattern tags
    pattern_tags = prompt_patterns(trade.get('pattern_tags'))

    # Notes
    notes = prompt_with_default("Notes", trade.get('notes', ''))

    # Confidence
    confidence = prompt_confidence(trade.get('confidence', 0.85))

    # Build reviewed trade
    reviewed = dict(trade)  # copy all existing fields
    reviewed['grade'] = grade
    reviewed['rules_followed'] = rules_followed
    reviewed['rules_violated'] = rules_violated
    reviewed['pattern_tags'] = pattern_tags
    reviewed['notes'] = notes
    reviewed['confidence'] = confidence

    return reviewed


def main():
    if len(sys.argv) < 2:
        print("Usage: python review_trades.py <enriched_trades.json> [--output <file>]")
        sys.exit(1)

    filepath = sys.argv[1]
    output_file = os.path.join(SCRIPT_DIR, 'reviewed_trades.json')

    if '--output' in sys.argv:
        idx = sys.argv.index('--output')
        output_file = sys.argv[idx + 1]

    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        sys.exit(1)

    with open(filepath, 'r') as f:
        trades = json.load(f)

    print(f"📂 Loading {len(trades)} trades from {os.path.basename(filepath)}")
    print(f"📋 Manual review — no auto-grading, no rule detection")
    print(f"   Reference: Trading_Index.md for consistent grading")
    print(f"   Press Enter to accept defaults, 'skip' to skip a trade")

    reviewed = []
    skipped = 0

    for i, trade in enumerate(trades):
        try:
            result = review_trade(trade, len(trades), i)
            reviewed.append(result)
        except KeyboardInterrupt:
            print(f"\n\n⚠️  Review interrupted at trade {i+1}")
            # Save what we have so far
            with open(output_file, 'w') as f:
                json.dump(reviewed, f, indent=2, default=str)
            print(f"💾 Partial results saved to {output_file}")
            sys.exit(0)
        except EOFError:
            # Non-interactive mode — use defaults
            reviewed_trade = dict(trade)
            reviewed_trade.setdefault('grade', 'C')
            reviewed_trade.setdefault('rules_followed', [])
            reviewed_trade.setdefault('rules_violated', [])
            reviewed_trade.setdefault('pattern_tags', [])
            reviewed_trade.setdefault('notes', '')
            reviewed_trade.setdefault('confidence', 0.5)
            reviewed.append(reviewed_trade)
            skipped += 1

    # Save reviewed trades
    with open(output_file, 'w') as f:
        json.dump(reviewed, f, indent=2, default=str)

    print(f"\n✅ Reviewed trades written to {output_file}")
    print(f"   Reviewed: {len(reviewed)} | Skipped (non-interactive): {skipped}")

    # Print summary
    total_pnl = sum(t.get('pnl_usd', 0) for t in reviewed)
    wins = sum(1 for t in reviewed if t.get('pnl_usd', 0) > 0)
    losses = len(reviewed) - wins
    grades = {}
    for t in reviewed:
        g = t.get('grade', 'C')
        grades[g] = grades.get(g, 0) + 1

    print(f"\n📈 Review Summary:")
    print(f"   Total Trades: {len(reviewed)}")
    print(f"   Wins/Losses: {wins}/{losses}")
    print(f"   Net P&L: ${total_pnl:+,.2f}")
    print(f"   Grade Distribution: {dict(sorted(grades.items()))}")


if __name__ == '__main__':
    main()
