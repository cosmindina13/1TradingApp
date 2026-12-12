"""handoff stage — end-prep last step (S7 §8 stage 10, BUILD_LOG 48).

Pure run(trades, ctx) -> trades (same list object, dicts untouched).
Builds ONE rendered doc from ctx.handoff blocks (loader-routed **Kind:** handoff
fragments): knowledge carried to the next session only — BUG/OBS + tomorrow
pointer, NO trade records (session-folder isolation rule). The orchestrator
writes it to processed/journal/<date>/handoff.md. No handoff blocks -> no doc,
note only. Provenance lives in ctx.notes/rendered only.
"""
import sys  # noqa: E402,F401  (path anchored by stages/__init__)

NAME = "handoff"


def run(trades, ctx):
    notes = getattr(ctx, "notes", None)
    if not isinstance(notes, list):
        notes = []
        setattr(ctx, "notes", notes)
    rendered = getattr(ctx, "rendered", None)
    if not isinstance(rendered, dict):
        rendered = {}
        setattr(ctx, "rendered", rendered)

    blocks = getattr(ctx, "handoff", None) or []
    if not blocks:
        notes.append("HANDOFF none (no kind=handoff blocks)")
        return trades

    date = getattr(ctx, "date", "?")
    lines = [
        "# Handoff — %s session" % date,
        "",
        "Knowledge carried forward only — no trade records (isolation rule).",
        "Next session: read this before trading; today's records stay in today's folder.",
        "",
    ]
    for block in blocks:
        lines.append("## %s UTC" % block.get("start_time", "N/A"))
        lines.append("")
        for key, label in (("user_read", "User's read"),
                           ("locked_read", "Locked read"),
                           ("interpretation", "Interpretation")):
            value = block.get(key)
            if value:
                lines.append("- **%s:** %s" % (label, value))
        lines.append("")
    rendered["handoff_doc"] = "\n".join(lines) + "\n"
    rendered["handoff_name"] = "handoff.md"
    notes.append("HANDOFF blocks=%d -> processed/journal/%s/handoff.md"
                 % (len(blocks), date))
    return trades
