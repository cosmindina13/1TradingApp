"""
Query: Consecutive losing trade streaks in NQ 07-24
=====================================================
Finds consecutive losing trade streaks (2+ losses in a row)
from the NQ 07-24 session. These represent repeated mistakes
in the same direction or pattern.
"""
from lib import get_session_trades, get_consecutive_losses, add_time_spent_open

trades = get_session_trades('NQ 07-24')
trades = add_time_spent_open(trades)
return get_consecutive_losses(trades)
