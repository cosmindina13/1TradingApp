"""
Shared formatting helpers for HTML report generation.
Extracted from generate_report.py to avoid duplication.
"""


def fmt(val, prefix='$', decimals=2):
    """Format a number for display."""
    if val is None:
        return '—'
    if isinstance(val, str):
        return val
    if prefix == '$':
        if val >= 0:
            return f"+${val:,.{decimals}f}"
        else:
            return f"-${abs(val):,.{decimals}f}"
    return f"{val}"


def fmt_pct(val):
    if val is None:
        return '—'
    return f"{val}%"


def fmt_time(val):
    if val is None:
        return '—'
    return val


def cell_class(val, inverse=False, pct=False, money=False):
    """Return CSS class based on value."""
    if val is None:
        return 'cell-neutral'
    if pct:
        if val >= 60: return 'cell-good'
        if val >= 40: return 'cell-warn'
        return 'cell-bad'
    if money:
        if val > 0: return 'cell-good'
        if val < 0: return 'cell-bad'
        return 'cell-neutral'
    return 'cell-neutral'


def esc(s):
    """Escape HTML special characters."""
    if not s:
        return '—'
    return str(s).replace('&', '&').replace('<', '<').replace('>', '>').replace('"', '"')
