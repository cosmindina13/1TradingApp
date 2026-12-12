"""Stage 4 -- segment_predictions: auto-assign trades to predictions by lock window.

PURE LEAF -- no paths, no DB, no sinks, no prints:
  * run(trades, ctx) returns the SAME list object and NEVER mutates a trade dict.
  * Only prediction dicts whose `trade_ids` KEY IS ABSENT gain a computed
    `item["trade_ids"] = [<sorted trade_num ints>]`; an explicit list (even `[]`)
    always wins and is never touched.
  * Input channel: ctx.predictions (getattr, `[]` when absent).
  * Provenance stays in ctx.notes: one `SEGMENT #<n> ...` line per AUTO prediction
    (sorted order) plus the final `SEGMENT predictions=<p> assigned=<n> explicit=<k>`.
    Empty input -> only `SEGMENT predictions=0 assigned=0`.

Lock parsing (shared shape with wrap_predictions): `HH:MM` (a 5-char time part) is
minute precision and gets a `-60s` tolerance on its own edges; `HH:MM:SS` (or longer)
is second precision and gets none. ISO forms `YYYY-MM-DDTHH:MM:SS` and
`YYYY-MM-DD HH:MM:SS` are accepted -- only the time part matters, and windows are
compared against the trade's own entry time-of-day.

Window for sorted prediction i:
  eff_start = lock_start - 60s (minute precision) else lock_start
  full_end  = min(next eff_start, outcome_at_eff)   (outcome_at uses the same -60s
              tolerance at minute precision; `None` is an open tail)
  expiry_end = lock_start_raw + 15 minutes (raw lock, no tolerance; outcome_at does
              NOT extend it)
  primary_end = min(full_end, expiry_end)           (None stays None when open)

Assignment: candidates are the trades with `eff_start <= entry_time < full_end`
(or unbounded), sorted by (entry_time, trade_num). Walking the candidates in order,
a trade is linked while `entry_time < primary_end` AND the linked count is below the
cap; every other candidate is overflow. The cap is the item's `max_trades` when it is
an int >= 1, otherwise DEFAULT_MAX_TRADES. A linked trade that entered before the raw
lock_start is a boundary trade (reachable only through the minute tolerance) -- it is
still linked. Flags are notes only, never un-assign: `expired` (any overflow entry
>= expiry_end), `capped` (any overflow entry < expiry_end), `tail` (full_end absent),
`direction-mismatch:<ids>` (planned_direction disagrees with a linked trade).

Note format (frozen):
    SEGMENT #<n> trades=[<ids>] overflow=[<ids>] boundary=[<ids>] flags=<flags>
    SEGMENT predictions=<p> assigned=<total> explicit=<count>
ids joined with `", "`; an empty list is `[]`; flags `none` or the fixed order
`expired`, `capped`, `tail`, `direction-mismatch:<ids>` separated by `", "`.
`item["overflow_count"]` is set ONLY when the overflow list is non-empty (never on
explicit predictions). Predictions are sorted by (lock_time time-part, input index)
to compute windows, but the original dicts are mutated in place and the predictions
list order is untouched.
"""

NAME = "segment_predictions"

DEFAULT_EXPIRY_MINUTES = 15
DEFAULT_MAX_TRADES = 3

TOLERANCE_SEC = 60


def _value(item, key):
    """item.get(key) for a dict, None for anything else (never a KeyError/AttributeError)."""
    if not isinstance(item, dict):
        return None
    return item.get(key)


def _text(value):
    """Display text: None -> '', everything else str().strip()."""
    if value is None:
        return ""
    return str(value).strip()


def _time_part(value):
    """The time-of-day part of 'HH:MM', 'HH:MM:SS', 'YYYY-MM-DDTHH:MM:SS' or ISO-with-space.

    T-split guarded to ISO-date shapes (len>10, [4]=='-') so token starts like
    POST-SESSION pass through whole instead of becoming '-SESSION' (BUILD_LOG 41).
    """
    text = _text(value)
    if "T" in text and len(text) > 10 and text[4:5] == "-":
        return text.split("T", 1)[1]
    if " " in text:
        return text.rsplit(" ", 1)[1]
    return text


def _is_minute_precision(value):
    """True for a 5-char time part (`HH:MM`); `HH:MM:SS` and longer are second precision."""
    return len(_time_part(value)) == 5


def _time_seconds(value):
    """Seconds since midnight for an accepted time part, or None when unparsable."""
    pieces = _time_part(value).split(":")
    if len(pieces) < 2:
        return None
    try:
        hours = int(pieces[0])
        minutes = int(pieces[1])
        seconds = int(float(pieces[2])) if len(pieces) > 2 and pieces[2].strip() else 0
    except (TypeError, ValueError):
        return None
    if not (0 <= hours < 24 and 0 <= minutes < 60 and 0 <= seconds < 60):
        return None
    return hours * 3600 + minutes * 60 + seconds


def _as_float(value):
    """Numeric value, or None: None / missing / '' / non-numeric -> None."""
    if value is None:
        return None
    if isinstance(value, str):
        if not value.strip():
            return None
        try:
            return float(value)
        except ValueError:
            return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _trade_num_key(trade):
    """Sort key for trade_num; a missing/odd value sorts last (never a TypeError)."""
    number = _as_float(_value(trade, "trade_num"))
    return (1, 0.0) if number is None else (0, number)


def _id_int(value):
    """trade_num as an int when it is integral, otherwise the raw value."""
    number = _as_float(value)
    if number is not None and number == int(number):
        return int(number)
    return value


def _entry_seconds(trade):
    """The trade's entry time-of-day in seconds since midnight, or None."""
    return _time_seconds(_value(trade, "entry_time"))


def _cap(item):
    """Per-prediction trade cap: `max_trades` when it is an int >= 1, else the default."""
    value = _value(item, "max_trades")
    if isinstance(value, int) and not isinstance(value, bool) and value >= 1:
        return value
    return DEFAULT_MAX_TRADES


def _flags(entry, linked, overflow, lock_start):
    """Flags in fixed order for one AUTO prediction (notes only, never un-assign)."""
    flags = []
    expiry_end = entry["expiry_end"]
    if expiry_end is not None and any(
        _entry_seconds(t) is not None and _entry_seconds(t) >= expiry_end for t in overflow
    ):
        flags.append("expired")
    if expiry_end is not None and any(
        _entry_seconds(t) is not None and _entry_seconds(t) < expiry_end for t in overflow
    ):
        flags.append("capped")
    if entry["full_end"] is None:
        flags.append("tail")

    planned = _text(_value(entry["item"], "planned_direction")).lower()
    if planned:
        mismatched = [
            _id_int(_value(trade, "trade_num"))
            for trade in linked
            if planned not in _text(_value(trade, "direction")).lower()
        ]
        if mismatched:
            flags.append(
                "direction-mismatch:" + ", ".join(str(i) for i in mismatched))
    return flags


def _ids(trades):
    """`7, 8, 9` for the given trades (already sorted by trade_num)."""
    return ", ".join(str(_id_int(_value(trade, "trade_num"))) for trade in trades)


def run(trades, ctx):
    """Assign trades to AUTO predictions by lock window; notes carry the provenance."""
    predictions = getattr(ctx, "predictions", None) or []
    observations = getattr(ctx, "observations", None) or []

    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        notes = []
        setattr(ctx, "notes", notes)

    if not predictions and not observations:
        notes.append("SEGMENT predictions=0 assigned=0")
        return trades

    ordered = sorted(
        enumerate(predictions),
        key=lambda pair: (_time_part(_value(pair[1], "lock_time")), pair[0]),
    )

    entries = []
    for position, (_, item) in enumerate(ordered, start=1):
        lock_start = _time_seconds(_value(item, "lock_time"))
        tolerance = TOLERANCE_SEC if _is_minute_precision(_value(item, "lock_time")) else 0
        if lock_start is None:
            eff_start = None
        else:
            eff_start = lock_start - tolerance

        outcome_cap = None
        if _text(_value(item, "outcome_at")):
            outcome_cap = _time_seconds(_value(item, "outcome_at"))
            if outcome_cap is not None and _is_minute_precision(_value(item, "outcome_at")):
                outcome_cap -= TOLERANCE_SEC

        entries.append({
            "position": position,
            "item": item,
            "lock_start": lock_start,
            "eff_start": eff_start,
            "outcome_cap": outcome_cap,
        })

    count = len(entries)
    for index, entry in enumerate(entries):
        if entry["eff_start"] is None:
            full_end = None
        else:
            full_end = entries[index + 1]["eff_start"] if index + 1 < count else None
        cap = entry["outcome_cap"]
        if cap is not None:
            full_end = cap if full_end is None else min(full_end, cap)
        entry["full_end"] = full_end

        # expiry_end is measured from the raw lock_start; outcome_at does not extend it.
        if entry["lock_start"] is None:
            entry["expiry_end"] = None
        else:
            entry["expiry_end"] = entry["lock_start"] + DEFAULT_EXPIRY_MINUTES * 60

        # primary_end = min(full_end, expiry_end); a None side keeps the window open.
        full_end = entry["full_end"]
        expiry_end = entry["expiry_end"]
        if full_end is None or expiry_end is None:
            entry["primary_end"] = full_end if expiry_end is None else expiry_end
        else:
            entry["primary_end"] = min(full_end, expiry_end)

    total_assigned = 0
    explicit = 0
    for entry in entries:
        item = entry["item"]
        if not isinstance(item, dict):
            continue
        if "trade_ids" in item:
            explicit += 1
            continue

        eff_start = entry["eff_start"]
        full_end = entry["full_end"]
        primary_end = entry["primary_end"]
        lock_start = entry["lock_start"]
        cap = _cap(item)

        candidates = []
        for trade in trades:
            trade_num = _value(trade, "trade_num")
            seconds = _entry_seconds(trade)
            if trade_num is None or seconds is None:
                continue
            if eff_start is not None and seconds < eff_start:
                continue
            if full_end is not None and seconds >= full_end:
                continue
            candidates.append(trade)
        candidates.sort(key=lambda t: (_entry_seconds(t), _trade_num_key(t)))

        linked = []
        overflow = []
        for trade in candidates:
            seconds = _entry_seconds(trade)
            if (primary_end is None or seconds < primary_end) and len(linked) < cap:
                linked.append(trade)
            else:
                overflow.append(trade)

        linked.sort(key=_trade_num_key)
        boundary = [t for t in linked if lock_start is not None and _entry_seconds(t) < lock_start]

        item["trade_ids"] = [_id_int(_value(trade, "trade_num")) for trade in linked]
        if overflow:
            item["overflow_count"] = len(overflow)
        total_assigned += len(linked)

        flags = _flags(entry, linked, overflow, lock_start)
        notes.append("SEGMENT #%d trades=[%s] overflow=[%s] boundary=[%s] flags=%s" % (
            entry["position"],
            _ids(linked),
            _ids(overflow),
            _ids(boundary),
            ", ".join(flags) if flags else "none",
        ))

    if observations:
        held = getattr(ctx, "held", None)
        if not isinstance(held, list):
            held = []
            setattr(ctx, "held", held)
        obs_assigned = 0
        ordered_obs = sorted(
            enumerate(observations),
            key=lambda pair: (_time_part(_value(pair[1], "start_time")), pair[0]),
        )
        for _, item in ordered_obs:
            if not isinstance(item, dict):
                continue
            start_raw = _value(item, "start_time")
            start = _time_seconds(start_raw)
            end_raw = _text(_value(item, "end_time"))
            if start is None:
                if start_raw in ("POST-SESSION", "N/A"):
                    item["trade_ids"] = []
                    notes.append("OBSERVE trades=[] range=%s-%s flags=no-start"
                                 % (start_raw, end_raw or start_raw))
                    continue
                held.append({"fingerprint": "observation/%s" % start_raw,
                             "reason": "bad start_time"})
                notes.append("OBSERVE trades=[] range=%s-%s flags=bad-start"
                             % (start_raw, end_raw or start_raw))
                continue
            eff_start = start - (TOLERANCE_SEC if _is_minute_precision(start_raw) else 0)
            if end_raw:
                end_excl = _time_seconds(end_raw)
                if end_excl is not None and _is_minute_precision(end_raw):
                    end_excl += 60  # whole end minute inclusive
                range_end = end_raw
            else:
                end_excl = start + 15 * 60
                range_end = "%02d:%02d" % ((start + 900) // 3600, ((start + 900) % 3600) // 60)
            candidates = []
            for trade in trades:
                trade_num = _value(trade, "trade_num")
                seconds = _entry_seconds(trade)
                if trade_num is None or seconds is None:
                    continue
                if seconds < eff_start:
                    continue
                if end_excl is not None and seconds >= end_excl:
                    continue
                candidates.append(trade)
            candidates.sort(key=lambda t: (_entry_seconds(t), _trade_num_key(t)))
            candidates.sort(key=_trade_num_key)
            item["trade_ids"] = [_id_int(_value(t, "trade_num")) for t in candidates]
            obs_assigned += len(candidates)
            flags = "none"
            expected = _value(item, "expected_count")
            if isinstance(expected, int) and not isinstance(expected, bool) \
                    and expected != len(candidates):
                flags = "count-mismatch"
                held.append({"fingerprint": "observation/%s" % start_raw,
                             "reason": "count mismatch expected=%d actual=%d"
                             % (expected, len(candidates))})
            notes.append("OBSERVE trades=[%s] range=%s-%s flags=%s"
                         % (_ids(candidates), start_raw, range_end, flags))
        notes.append("OBSERVE observations=%d assigned=%d" % (len(observations), obs_assigned))

    notes.append("SEGMENT predictions=%d assigned=%d explicit=%d"
                 % (len(predictions), total_assigned, explicit))
    return trades
