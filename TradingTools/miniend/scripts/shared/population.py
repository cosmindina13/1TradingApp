"""Session population — ONE query, shared by every section tool.

THE BUG THIS FIXES
------------------
Eleven scripts across 09-10am and 10-11am hardcoded:

    WHERE instrument='NQ' AND bucket >= '2026-07-30' AND bucket < '2026-08-22'

That range still returns SEVENTEEN dates, which is why nobody noticed -- but
it is the WRONG seventeen. It swaps the three real September sessions
(09-01, 09-02, 09-15) for three overnight-rollover days (07-31, 08-05,
08-11) that contain ZERO 07:00-09:00 bars. Those days emit `SKIP: no data`,
so `event_leg_segmenter.py --all-dates` printed "Done. 14 sessions" while
appearing complete. A silently wrong population is worse than a small one:
you cannot see the missing rows in a count that looks right.

THE RULE
--------
Population is queried HERE and never restated as literals. A section that
needs a different population says so in its own config; it does not edit a
date range inside a function.

    usable_sessions(conn, table="bars_1min")
    -> (["2026-07-30", ...], {"excluded_rollover": [...], "complete": 17})
"""
from __future__ import annotations

from typing import Any

#: Sessions whose bars roll over past 00:00. They contain overnight data,
#: not an intraday NQ session, so they are NOT missing data -- they are not
#: sessions at all for our purposes. This is the list every section shares;
#: keeping it here is what stops the populations drifting apart again.
ROLLOVER_SESSIONS = ("2026-07-31", "2026-08-05", "2026-08-11")

INSTRUMENT = "NQ"


def usable_sessions(conn, table: str = "bars_1min",
                    instrument: str = INSTRUMENT) -> tuple[list[str], dict]:
    """Every session with data in the requested table, rollover days removed.

    Returns the dates and a provenance dict that callers should store
    alongside their results, so a report always states the population it
    actually measured.
    """
    rows = conn.execute(
        f"SELECT DISTINCT CAST(bucket AS DATE) FROM {table} "
        f"WHERE instrument = ? ORDER BY 1",
        [instrument]).fetchall()
    all_days = sorted(str(r[0]) for r in rows)
    usable = [d for d in all_days if d not in ROLLOVER_SESSIONS]
    return usable, {
        "query": f"SELECT DISTINCT CAST(bucket AS DATE) FROM {table} "
                 f"WHERE instrument = '{instrument}'",
        "table": table,
        "all_dates_in_table": len(all_days),
        "excluded_rollover": [d for d in all_days
                              if d in ROLLOVER_SESSIONS],
        "n_sessions": len(usable),
        "sessions": usable,
    }


def stamp_population(payload: dict[str, Any], prov: dict[str, Any],
                      **extra: Any) -> dict[str, Any]:
    """Attach population provenance to a result record."""
    payload = dict(payload)
    payload["population"] = prov
    payload.update(extra)
    return payload
