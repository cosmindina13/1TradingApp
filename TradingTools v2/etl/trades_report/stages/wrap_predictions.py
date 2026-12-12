"""Stage 4 -- wrap_predictions: locked predictions joined to their trades.

PURE LEAF -- no paths, no DB, no sinks, no prints:
  * run(trades, ctx) returns the SAME list object and never mutates a trade dict or a
    prediction dict, so the wrap SHA equals the enrich SHA (rows are unchanged).
  * Input channel: ctx.predictions (getattr, `[]` when absent).
  * Output channel: ctx.rendered["predictions_md"] -- absent for the empty case.
  * Provenance stays in ctx only: `WRAP predictions=<p> linked=<found>` plus one
    `WRAP duplicate trade #<id> shared` per duplicated id; unresolved trade ids land in
    ctx.held with reason `trade_num not in session`.
  * The orchestrator owns the file write (predictions_render.md).

Format (frozen -- reproduces the hand-built 2026-11-26 report, no redesign):

    ## 🎯 Predictions

    ### Prediction #<n> — <HH:MM> UTC (<window>)
    Status: <status>[ — <status_note>]
    Prediction (≤15 words): "<prediction>"
    Entry rationale: <rationale>
    Key levels: <key_levels>
    Scenario: <scenario>
    Outcome: <outcome>

    Linked trades (<k>):
    | # | Entry | Exit | Dir | Ticks | P&L | Pot2m ticks | Pot2m $ | MaxAdv2m | ExitQual | Ref |
    | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
    | ... one trade_row(trade) per FOUND trade, sorted by trade_num ...
    ⚠ trade #<id> not in session

    Facts (script): net <net:+.2f> (<k> trades, <w>W/<l>L) · #<n> <Dir> exit <HH:MM:SS> @ <price>; ...

Predictions sort by the lock_time time-part, ties broken by input index, then renumber
1..N. Optional lines (status/note, rationale, key levels, scenario, outcome) appear only
when present and non-empty; the Linked-trades block appears only when `trade_ids` is
non-empty. A trade without exit_price contributes no Facts fragment (it cannot be formed)
but still counts in k/W/L. Exit prices carry thousands commas (`26,209.25`).
"""
import sys
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

from .render import HEADER, SEPARATOR, trade_row    # noqa: E402  (read-only leaves)

NAME = "wrap_predictions"

HEADING = "## 🎯 Predictions"
MISSING_TEMPLATE = "⚠ trade #%s not in session"
FACTS_TEMPLATE = "Facts (script): net %+.2f (%d trades, %dW/%dL)"
MIDDLE_DOT = " · "


def _value(item, key):
    """item.get(key) for a dict, None for anything else (never a KeyError/AttributeError)."""
    if not isinstance(item, dict):
        return None
    return item.get(key)


def _text(value):
    """Display text: None -> '', everything else str().strip() (empty -> line omitted)."""
    if value is None:
        return ""
    return str(value).strip()


def _time_part(lock_time):
    """The time-of-day part of 'HH:MM', 'HH:MM:SS', 'YYYY-MM-DDTHH:MM:SS' or ISO-with-space.

    The T-split is guarded to ISO-date shapes only (len>10, [4]=='-'): token starts
    like POST-SESSION contain a stray T and must pass through whole (BUILD_LOG 41).
    """
    text = _text(lock_time)
    if "T" in text and len(text) > 10 and text[4:5] == "-":
        return text.split("T", 1)[1]
    if " " in text:
        return text.rsplit(" ", 1)[1]
    return text


def _hhmm(lock_time):
    """`08:36` from any accepted lock_time shape."""
    return _time_part(lock_time)[:5]


def _window_text(item, lock_value):
    """Window display: script section (from the lock clock) first, source label in parens.

    Sections mirror load_predictions.window_for_lock (07-09, 09-10, ..., 1-2:30pm);
    the section label determines where a trade happened, the source label (any
    random designation: `London Open`, `Pre-London`, `EU`, ...) is kept
    parenthetically when present and different. Locks outside 07:00-14:30 clamp to
    the nearest section (pre-7am -> `7-9am`, post-14:30 -> `1-2:30pm`) so EVERY
    Window line leads with a section. A raw label equal to the section, or `N/A`,
    is never repeated.
    """
    raw = _text(_value(item, "window"))
    if raw == "N/A":
        raw = ""
    from .load_predictions import window_for_lock  # local import: no load-order coupling
    hhmm = _hhmm(lock_value)
    section = window_for_lock(hhmm) or ""
    if not section:
        try:
            hh, mm = hhmm.split(":")[:2]
            minutes = int(hh) * 60 + int(mm)
        except (ValueError, TypeError):
            minutes = None
        if minutes is not None:
            section = "7-9am" if minutes < 7 * 60 else "1-2:30pm"
    if section and raw and raw != section:
        return "%s (%s)" % (section, raw)
    return section or raw


def _after_t(value):
    """ISO time -> the part after the first `T`; anything else passes through whole."""
    text = "" if value is None else str(value)
    idx = text.find("T")
    return text[idx + 1:] if idx >= 0 else text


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


def _pnl(trade):
    """pnl_usd as a float, 0.0 when absent/non-numeric (Facts arithmetic only)."""
    number = _as_float(_value(trade, "pnl_usd"))
    return 0.0 if number is None else number


def _trade_num_key(trade):
    """Sort key for trade_num; a missing/odd value sorts last (never a TypeError)."""
    number = _as_float(_value(trade, "trade_num"))
    return (1, 0.0) if number is None else (0, number)


def _price_cell(value):
    """Exit price with thousands commas (`26,209.25`); None when absent/non-numeric."""
    number = _as_float(value)
    if number is None:
        return None
    return format(number, ",.2f")


def _fragment(trade):
    """One Facts fragment, or None when exit_price is missing (cannot be formed)."""
    price = _price_cell(_value(trade, "exit_price"))
    if price is None:
        return None
    return "#%s %s exit %s @ %s" % (
        _text(_value(trade, "trade_num")),
        _text(_value(trade, "direction")),
        _after_t(_value(trade, "exit_time")),
        price,
    )


def _block_lines(number, item, trade_index, session_total):
    """The lines of one prediction block -> (lines, found trades, missing ids)."""
    heading = "### Prediction #%d — %s UTC" % (number, _hhmm(_value(item, "lock_time")))
    lines = [heading]
    time_line = "**Time:** %s UTC" % _hhmm(_value(item, "lock_time"))
    window = _window_text(item, _value(item, "lock_time"))
    if window:
        time_line += " | **Window:** %s" % window
    lines.append(time_line)

    status = _text(_value(item, "status"))
    if status:
        line = "**Status:** %s" % status
        note = _text(_value(item, "status_note"))
        if note:
            line += " — %s" % note
        lines.append(line)

    lines.append('**Prediction** (≤15 words): "%s"' % _text(_value(item, "prediction")))

    for label, key in (
        ("Entry rationale", "rationale"),
        ("Key levels", "key_levels"),
        ("Scenario analysis", "scenario"),
        ("Risk plan", "risk_plan"),
        ("Rules checked", "rules_checked"),
        ("Outcome", "outcome"),
    ):
        text = _text(_value(item, key))
        if text:
            lines.append("**%s:** %s" % (label, text))

    raw_ids = _value(item, "trade_ids") or []
    trade_ids = list(raw_ids) if isinstance(raw_ids, (list, tuple)) else []

    found = []
    missing = []
    for trade_id in trade_ids:
        trade = trade_index.get(trade_id)
        if trade is None:
            missing.append(trade_id)
        else:
            found.append(trade)
    found.sort(key=_trade_num_key)

    if trade_ids:
        lines.append("")
        lines.append("Linked trades (%d):" % len(found))
        lines.append(HEADER)
        lines.append(SEPARATOR)
        lines.extend(trade_row(trade) for trade in found)
        lines.extend(MISSING_TEMPLATE % trade_id for trade_id in missing)

        overflow_count = _value(item, "overflow_count")
        if isinstance(overflow_count, int) and not isinstance(overflow_count, bool) \
                and overflow_count > 0:
            lines.append("+%d more in window - see trades_render.md "
                         "(session total %d trades)" % (overflow_count, session_total))

        net = sum(_pnl(trade) for trade in found)
        wins = sum(1 for trade in found if _pnl(trade) > 0)
        losses = sum(1 for trade in found if _pnl(trade) < 0)
        facts = FACTS_TEMPLATE % (net, len(found), wins, losses)
        fragments = [f for f in (_fragment(t) for t in found) if f]
        if fragments:
            facts += MIDDLE_DOT + "; ".join(fragments)
        lines.append("")
        lines.append(facts)

    return lines, found, missing


def _observation_lines(item, trade_index, session_total):
    """The lines of one 🕕 observation block -> (lines, found trades, missing ids)."""
    start_raw = _text(_value(item, "start_time"))
    start = _hhmm(start_raw) if (len(start_raw) >= 5 and start_raw[:2].isdigit()
                                  and start_raw[2] == ":") else start_raw
    end = _text(_value(item, "end_time"))
    range_text = "%s–%s" % (start, _hhmm(end)) if end else start
    lines = ["### 🕕 %s UTC — Observation logged (NO prediction committed)" % range_text]
    time_line = "**Time:** %s UTC" % range_text
    expected = _value(item, "expected_count")
    if isinstance(expected, int) and not isinstance(expected, bool):
        time_line += " (%d trades)" % expected
    window = _window_text(item, _value(item, "start_time"))
    if window:
        time_line += " | **Window:** %s" % window
    lines.append(time_line)

    status = _text(_value(item, "status"))
    if status:
        line = "**Status:** %s" % status
        note = _text(_value(item, "status_note"))
        if note:
            line += " — %s" % note
        lines.append(line)

    for label, key in (
        ("User's read", "user_read"),
        ("Locked read", "locked_read"),
        ("Key levels", "key_levels"),
        ("Interpretation", "interpretation"),
        ("Scenario analysis", "scenario"),
        ("Risk plan", "risk_plan"),
        ("Rules checked", "rules_checked"),
        ("Outcome", "outcome"),
    ):
        text = _text(_value(item, key))
        if text:
            lines.append("**%s:** %s" % (label, text))

    raw_ids = _value(item, "trade_ids") or []
    trade_ids = list(raw_ids) if isinstance(raw_ids, (list, tuple)) else []

    found = []
    missing = []
    for trade_id in trade_ids:
        trade = trade_index.get(trade_id)
        if trade is None:
            missing.append(trade_id)
        else:
            found.append(trade)
    found.sort(key=_trade_num_key)

    if trade_ids:
        lines.append("")
        lines.append("Linked trades (%d):" % len(found))
        lines.append(HEADER)
        lines.append(SEPARATOR)
        lines.extend(trade_row(trade) for trade in found)
        lines.extend(MISSING_TEMPLATE % trade_id for trade_id in missing)

        net = sum(_pnl(trade) for trade in found)
        wins = sum(1 for trade in found if _pnl(trade) > 0)
        losses = sum(1 for trade in found if _pnl(trade) < 0)
        facts = FACTS_TEMPLATE % (net, len(found), wins, losses)
        fragments = [f for f in (_fragment(t) for t in found) if f]
        if fragments:
            facts += MIDDLE_DOT + "; ".join(fragments)
        lines.append("")
        lines.append(facts)

    return lines, found, missing


def run(trades, ctx):
    """Wrap ctx.predictions around `trades` into ctx.rendered["predictions_md"]."""
    predictions = getattr(ctx, "predictions", None) or []
    observations = getattr(ctx, "observations", None) or []

    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        notes = []
        setattr(ctx, "notes", notes)

    if not predictions and not observations:
        notes.append("WRAP predictions=0 linked=0")
        return trades

    trade_index = {}
    for trade in trades:
        trade_num = _value(trade, "trade_num")
        if trade_num is not None and trade_num not in trade_index:
            trade_index[trade_num] = trade

    ordered = sorted(
        enumerate(predictions),
        key=lambda pair: (_time_part(_value(pair[1], "lock_time")), pair[0]),
    )

    entries = []  # (timekey, kind_order, seq, block_text); predictions kind 0, observations 1
    linked_total = 0
    id_counts = {}
    for number, (_, item) in enumerate(ordered, start=1):
        lines, found, missing = _block_lines(number, item, trade_index, len(trades))
        entries.append((_time_part(_value(item, "lock_time")), 0, number, "\n".join(lines)))
        linked_total += len(found)

        for trade_id in (_value(item, "trade_ids") or []):
            id_counts[trade_id] = id_counts.get(trade_id, 0) + 1

        for trade_id in missing:
            held = getattr(ctx, "held", None)
            if not isinstance(held, list):
                held = []
                setattr(ctx, "held", held)
            held.append({
                "fingerprint": "prediction#%d/trade#%s" % (number, trade_id),
                "prediction": number,
                "trade_id": trade_id,
                "reason": "trade_num not in session",
            })

    ordered_obs = sorted(
        enumerate(observations),
        key=lambda pair: (_time_part(_value(pair[1], "start_time")), pair[0]),
    )
    for index, (_, item) in enumerate(ordered_obs):
        if not isinstance(item, dict):
            continue
        lines, found, missing = _observation_lines(item, trade_index, len(trades))
        entries.append((_time_part(_value(item, "start_time")), 1, index, "\n".join(lines)))
        linked_total += len(found)
        for trade_id in missing:
            held = getattr(ctx, "held", None)
            if not isinstance(held, list):
                held = []
                setattr(ctx, "held", held)
            held.append({
                "fingerprint": "observation/%s/trade#%s" % (_value(item, "start_time"), trade_id),
                "trade_id": trade_id,
                "reason": "trade_num not in session",
            })

    # Token starts (POST-SESSION/N/A) always sort after timed blocks: post-session
    # material belongs at the end of the report, never interleaved at the top.
    entries.sort(key=lambda e: (0, e[0], e[1], e[2]) if e[0][:1].isdigit() else (1, e[0], e[1], e[2]))
    blocks = [e[3] for e in entries]

    markdown = HEADING + "\n\n" + "\n\n".join(blocks) + "\n"
    rendered = getattr(ctx, "rendered", None)
    if not isinstance(rendered, dict):
        rendered = {}
        setattr(ctx, "rendered", rendered)
    rendered["predictions_md"] = markdown

    if observations:
        notes.append("WRAP predictions=%d observations=%d linked=%d"
                     % (len(predictions), len(observations), linked_total))
    else:
        notes.append("WRAP predictions=%d linked=%d" % (len(predictions), linked_total))
    for trade_id, count in id_counts.items():
        if count > 1:
            notes.append("WRAP duplicate trade #%s shared" % trade_id)
    return trades
