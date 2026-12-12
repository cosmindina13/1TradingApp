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

#: The only session tables a roster may be read from. The table name is
#: interpolated into SQL, so it is whitelisted here instead of trusted.
ALLOWED_TABLES = ("bars_1min", "bars_15sec", "bars")  # "bars" = global_processed mirror


def usable_sessions(conn, table: str = "bars_1min", instrument: str = INSTRUMENT, *,
                    window_utc=None, min_bars: int | None = None) -> tuple[list[str], dict]:
    """Every session with data in the requested table, rollover days removed.

    Returns the dates and a provenance dict that callers should store
    alongside their results, so a report always states the population it
    actually measured.

    Completeness rule (optional, opt-in):

    ``window_utc``
        A half-open ``[start, end)`` pair of UTC ``datetime.time`` objects,
        e.g. ``(time(7, 0), time(9, 0))``. Only bars inside that window are
        counted.
    ``min_bars``
        Drop a date whose counted bars are fewer than this. With
        ``window_utc`` the count is the in-window bars; without it the count
        is every bar that date has. Without ``min_bars`` no date is dropped
        for being incomplete.

    A date dropped by this rule is NOT a rollover day: rollover days are
    reported in ``excluded_rollover`` and never reach the completeness rule.
    Incomplete dates are reported in ``excluded_incomplete``, which only
    appears when ``window_utc`` or ``min_bars`` is given, together with
    ``window_utc`` (``["HH:MM", "HH:MM"]`` or None) and ``min_bars``.
    """
    if table not in ALLOWED_TABLES:
        raise ValueError(f"table {table!r} is not a session table; "
                         f"allowed: {', '.join(ALLOWED_TABLES)}")
    query = (f"SELECT DISTINCT CAST(bucket AS DATE) FROM {table} "
             f"WHERE instrument = ? ORDER BY 1")
    start = end = None
    counts: dict[str, int] = {}
    if window_utc is None and min_bars is None:
        rows = conn.execute(query, [instrument]).fetchall()
        all_days = sorted(str(r[0]) for r in rows)
    else:
        if window_utc is None:
            sql = (f"SELECT CAST(bucket AS DATE) AS d, count(*) FROM {table} "
                   f"WHERE instrument = ? GROUP BY 1 ORDER BY 1")
            rows = conn.execute(sql, [instrument]).fetchall()
        else:
            start, end = window_utc
            sql = (f"SELECT CAST(bucket AS DATE) AS d, "
                   f"count(*) FILTER (WHERE CAST(bucket AS TIME) >= ? "
                   f"AND CAST(bucket AS TIME) < ?) "
                   f"FROM {table} WHERE instrument = ? GROUP BY 1 ORDER BY 1")
            rows = conn.execute(sql, [start, end, instrument]).fetchall()
        all_days = sorted(str(r[0]) for r in rows)
        counts = {str(r[0]): int(r[1]) for r in rows}

    usable = [d for d in all_days if d not in ROLLOVER_SESSIONS]
    excluded_incomplete: list[str] = []
    if min_bars is not None:
        kept = []
        for d in usable:
            (kept if counts.get(d, 0) >= min_bars else excluded_incomplete).append(d)
        usable = kept

    prov = {
        "query": f"SELECT DISTINCT CAST(bucket AS DATE) FROM {table} "
                 f"WHERE instrument = '{instrument}'",
        "table": table,
        "all_dates_in_table": len(all_days),
        "excluded_rollover": [d for d in all_days if d in ROLLOVER_SESSIONS],
        "n_sessions": len(usable),
        "sessions": usable,
        "first": usable[0] if usable else None,
        "last": usable[-1] if usable else None,
    }
    if window_utc is not None or min_bars is not None:
        prov["window_utc"] = ([start.strftime("%H:%M"), end.strftime("%H:%M")]
                              if window_utc is not None else None)
        prov["min_bars"] = min_bars
        prov["excluded_incomplete"] = excluded_incomplete
    return usable, prov


def stamp_population(payload: dict[str, Any], prov: dict[str, Any],
                      **extra: Any) -> dict[str, Any]:
    """Attach population provenance to a result record."""
    payload = dict(payload)
    payload["population"] = prov
    payload.update(extra)
    return payload
