"""Daily OpenCode free-tier usage report.

Run:  python "opencode files/usage_report.py"            # today
      python "opencode files/usage_report.py" 2026-11-12  # a specific date

Tokens live in session_v2 (aggregate columns), NOT in session_message.data.
time_created is epoch MILLISECONDS in both tables.
"""
import sqlite3
import sys
import datetime

DB = "C:/Users/cosmin/.local/share/opencode/opencode.db"


def main() -> int:
    day = sys.argv[1] if len(sys.argv) > 1 else None
    if day:
        d = datetime.datetime.strptime(day, "%Y-%m-%d").replace(
            tzinfo=datetime.timezone.utc)
    else:
        d = datetime.datetime.now(datetime.timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0)
    start = int(d.timestamp() * 1000)

    db = sqlite3.connect(DB)
    c = db.cursor()

    c.execute("""
        SELECT COUNT(*), SUM(tokens_input), SUM(tokens_output),
               SUM(tokens_reasoning), SUM(tokens_cache_read), SUM(cost)
        FROM session_v2 WHERE time_created >= ?
    """, (start,))
    sessions, inp, outp, reas, cache, cost = c.fetchone()
    inp = inp or 0
    outp = outp or 0
    reas = reas or 0
    cache = cache or 0

    c.execute("""SELECT COUNT(*) FROM session_message
                 WHERE type='assistant' AND time_created >= ?""", (start,))
    calls = c.fetchone()[0]

    c.execute("""SELECT COUNT(*) FROM session_message
                 WHERE type='assistant' AND json_extract(data,'$.finish')='tool-calls'
                   AND time_created >= ?""", (start,))
    tool_turns = c.fetchone()[0]

    c.execute("""SELECT COUNT(*) FROM session_message
                 WHERE type='assistant' AND json_extract(data,'$.finish')='error'
                   AND time_created >= ?""", (start,))
    errors = c.fetchone()[0]

    print(f"Date:            {d.date()}")
    print(f"Sessions:        {sessions}")
    print(f"Assistant calls: {calls}")
    print(f"Tool-calling:    {tool_turns}")
    print(f"Errors (quota):  {errors}")
    print(f"Billed tokens:   {inp + outp + reas:,}")
    print(f"  input:         {inp:,}")
    print(f"  output:        {outp:,}")
    print(f"  reasoning:     {reas:,}")
    print(f"Cache read:      {cache:,}")
    print(f"Cost:            ${cost or 0:.4f}")
    print()

    c.execute("""
        SELECT agent, COUNT(*), SUM(tokens_input), SUM(tokens_output),
               SUM(tokens_reasoning)
        FROM session_v2 WHERE time_created >= ?
        GROUP BY agent ORDER BY SUM(tokens_input) DESC
    """, (start,))
    print(f"{'agent':<20}{'sess':>5}{'input':>11}{'output':>10}{'reason':>10}")
    print("-" * 56)
    for a, s, i, o, r in c.fetchall():
        print(f"{str(a):<20}{s:>5}{(i or 0):>11,}{(o or 0):>10,}{(r or 0):>10,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())