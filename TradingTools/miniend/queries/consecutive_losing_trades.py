"""
Query: Consecutive losing trades detail
========================================
Displays the actual losing trades from each consecutive losing streak.
This shows the individual trades (not just the streak summary) so you can
see what went wrong in each trade of the streak.
"""
from lib import get_session_trades, get_consecutive_losses, add_time_spent_open

trades = get_session_trades('NQ 07-24')
trades = add_time_spent_open(trades)
streaks = get_consecutive_losses(trades)

# Expand each streak into individual trades
results = []
for streak in streaks:
    for idx in streak['trade_indices']:
        t = trades[idx]
        results.append({
            'entry_time': t.get('entry_time', ''),
            'exit_time': t.get('exit_time', ''),
            'direction': t.get('direction', ''),
            'profit': t.get('profit', 0),
            'entry_price': t.get('entry_price', 0),
            'exit_price': t.get('exit_price', 0),
            'time_spent_open': t.get('time_spent_open', 0),
            'streak_start': streak['streak_start'],
            'streak_length': streak['streak_length'],
            'streak_total_loss': streak['total_loss'],
        })

return results
