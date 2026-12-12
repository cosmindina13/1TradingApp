"""Stage -- assemble: per-section archived session docs from trades + blocks.

PURE LEAF (like wrap/render): returns the SAME trades list object, never mutates
a trade or block dict. Output channel: ctx.rendered["section_docs"] =
{filename: markdown}; the orchestrator owns the file writes (archive/ dir).

Grouping (owner 2026-12-12, STEP9 plan): trades by entry clock, blocks by lock
clock, into clock sections (7-9am … 1-2:30pm, clamped outside 07:00-14:30 to the
nearest section — same rule as wrap's Window line). Region: EU for clocks before
14:30, US from 14:30 (MID merged into EU; owner-confirmed). Token blocks
(POST-SESSION / N/A start) group under the `post-session` section (EU).
Filename: `<date>_<REGION>_<section>.md` (DB session_id remains `<date>_NQ`).

Each section doc combines, in one archived file: header, Measured Facts
(HELD placeholder until the presession producer exists), the section's blocks
(rendered via wrap's block renderers, claim numbering = wrap numbering),
the section's trades table (render.trade_row), and a script-computed
Arithmetic line (section net + day net — must sum to the day total).
"""
import sys
from pathlib import Path

_TR = Path(__file__).resolve().parents[1]          # the trades_report directory
if str(_TR) not in sys.path:
    sys.path.insert(0, str(_TR))

from .load_predictions import window_for_lock       # noqa: E402
from .render import HEADER, SEPARATOR, render_markdown, trade_row    # noqa: E402
from .wrap_predictions import _block_lines, _hhmm, _observation_lines  # noqa: E402

NAME = "assemble"

_SECTION_ORDER = {"7-9am": 420, "9-10am": 540, "10-11am": 600, "11-12am": 660,
                  "12-1pm": 720, "1-2:30pm": 780, "post-session": 9999}


def _section_region(clock):
    """(section, region) for a clock/token: clamp outside 07:00-14:30; US from 14:30."""
    hhmm = _hhmm(clock)
    try:
        hh, mm = hhmm.split(":")[:2]
        minutes = int(hh) * 60 + int(mm)
    except (ValueError, TypeError):
        return "post-session", "EU"
    section = window_for_lock(hhmm) or ("7-9am" if minutes < 420 else "1-2:30pm")
    return section, ("US" if minutes >= 14 * 60 + 30 else "EU")


def _pnl(trade):
    try:
        return float(trade.get("pnl_usd") or 0.0)
    except (TypeError, ValueError):
        return 0.0


def run(trades, ctx):
    """Group trades+blocks by (region, section) into ctx.rendered["section_docs"]."""
    predictions = getattr(ctx, "predictions", None) or []
    observations = getattr(ctx, "observations", None) or []

    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        notes = []
        setattr(ctx, "notes", notes)

    trade_index = {}
    for trade in trades:
        num = trade.get("trade_num") if isinstance(trade, dict) else None
        if num is not None and num not in trade_index:
            trade_index[num] = trade

    groups = {}  # (region, section) -> {"blocks": [(timekey, kind_order, seq, text)], "trades": []}
    def _group(key):
        return groups.setdefault(key, {"blocks": [], "trades": []})

    ordered_preds = sorted(
        enumerate(predictions),
        key=lambda p: (_hhmm(p[1].get("lock_time") if isinstance(p[1], dict) else None), p[0]),
    )
    for claim_seq, (_, item) in enumerate(ordered_preds, start=1):
        if not isinstance(item, dict):
            continue
        section, region = _section_region(item.get("lock_time"))
        lines, _found, _missing = _block_lines(claim_seq, item, trade_index, len(trades))
        _group((region, section))["blocks"].append(
            (_hhmm(item.get("lock_time")), 0, claim_seq, "\n".join(lines)))

    ordered_obs = sorted(
        enumerate(observations),
        key=lambda p: (_hhmm(p[1].get("start_time") if isinstance(p[1], dict) else None), p[0]),
    )
    for index, (_, item) in enumerate(ordered_obs):
        if not isinstance(item, dict):
            continue
        section, region = _section_region(item.get("start_time"))
        lines, _found, _missing = _observation_lines(item, trade_index, len(trades))
        _group((region, section))["blocks"].append(
            (_hhmm(item.get("start_time")), 1, index, "\n".join(lines)))

    for trade in trades:
        if isinstance(trade, dict):
            section, region = _section_region(trade.get("entry_time"))
            _group((region, section))["trades"].append(trade)

    session_id = trades[0].get("session_id") if trades and isinstance(trades[0], dict) else None
    if not session_id:
        session_id = "%s_NQ" % (getattr(ctx, "date", "") or "session-date")
    date_part = str(session_id)[:10] if len(str(session_id)) >= 10 else str(session_id)
    day_net = sum(_pnl(t) for t in trades if isinstance(t, dict))

    section_docs = {}
    for (region, section) in sorted(groups, key=lambda k: (_SECTION_ORDER.get(k[1], 9999), k[0], k[1])):
        group = groups[(region, section)]
        group["blocks"].sort(key=lambda e: (e[0], e[1], e[2]))
        filename = "%s_%s_%s.md" % (date_part, region, section)
        section_trades = group["trades"]
        section_net = sum(_pnl(t) for t in section_trades)

        lines = [
            "# %s_%s_%s — trading session (archived)" % (date_part, region, section),
            "",
            "Session: %s · Region: %s · Section: %s · Assembled by script (assemble stage)" % (
                session_id, region, section),
            "",
            "## Measured Facts",
            "HELD — presession producer not built yet (cluster A); bundle text rides in "
            "sessions.presession_text until then.",
            "",
            "## Predictions",
        ]
        if group["blocks"]:
            for _tk, _ko, _seq, text in group["blocks"]:
                lines.append("")
                lines.append(text)
        else:
            lines.append("No blocks in this section.")
        lines += ["", "## Trades", HEADER, SEPARATOR]
        if section_trades:
            lines.extend(trade_row(t) for t in section_trades)
        else:
            lines.append("No trades in this section.")
        lines += [
            "",
            "## Arithmetic",
            "Section net %+.2f (%d trades) · Day net %+.2f (%d trades) — script-computed." % (
                section_net, len(section_trades), day_net, len(trades)),
        ]
        section_docs[filename] = "\n".join(lines) + "\n"
        notes.append("ASSEMBLE %s trades=%d blocks=%d net=%+.2f"
                     % (filename, len(section_trades), len(group["blocks"]), section_net))

    rendered = getattr(ctx, "rendered", None)
    if not isinstance(rendered, dict):
        rendered = {}
        setattr(ctx, "rendered", rendered)
    # Flattened one-file day doc (owner 2026-12-12): all blocks chronologically
    # (token starts last, like wrap) + full trades table + day arithmetic.
    all_entries = []
    for group in groups.values():
        for timekey, kind_order, seq, text in group["blocks"]:
            all_entries.append((timekey, kind_order, seq, text))
    all_entries.sort(key=lambda e: (0, e[0], e[1], e[2]) if e[0][:1].isdigit() else (1, e[0], e[1], e[2]))
    day_name = "%s_NQ_day.md" % date_part
    day_lines = [
        "# %s_NQ_day — trading session (flattened archive)" % date_part,
        "",
        "Session: %s · Assembled by script (assemble stage) from trades + unified blocks" % session_id,
        "",
        "## Measured Facts",
        "HELD — presession producer not built yet (cluster A); bundle text rides in "
        "sessions.presession_text until then.",
        "",
        "## Predictions",
    ]
    for _tk, _ko, _seq, text in all_entries:
        day_lines += ["", text]
    if not all_entries:
        day_lines.append("No blocks this session.")
    day_lines += [
        "",
        render_markdown(trades),
        "",
        "## Arithmetic",
        "Day net %+.2f (%d trades) — script-computed." % (day_net, len(trades)),
    ]
    day_text = "\n".join(day_lines) + "\n"
    notes.append("ASSEMBLE-DAY %s trades=%d blocks=%d net=%+.2f"
                 % (day_name, len(trades), len(all_entries), day_net))

    rendered["section_docs"] = section_docs
    rendered["day_doc_name"] = day_name
    rendered["day_doc"] = day_text
    return trades
