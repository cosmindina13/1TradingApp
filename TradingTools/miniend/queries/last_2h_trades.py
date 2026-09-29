"""
Query: Last 2h of NQ 07-24 trades
==================================
Returns all trades from the last 2 hours of the NQ 07-24 session.
Includes time spent open (in seconds) for each trade.
"""
from lib import get_session_trades, add_time_spent_open

trades = get_session_trades('NQ 07-24', time_range_hours=2)
return add_time_spent_open(trades)
