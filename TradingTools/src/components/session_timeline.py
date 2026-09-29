"""
Market Session Timeline — Reusable Streamlit Component
======================================================
Renders the Global Market Session Timeline as a formatted table
plus a Plotly Gantt-style overlap chart showing where time zones
intersect.

Usage:
    from components.session_timeline import render_session_timeline
    render_session_timeline()
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta


# ── Corrected session data (London timezone: BST/GMT) ──────────────────
# Format: (region_name, open_time, close_time, activity, impact_on_es_nq)
# Times are in London local time.
SESSIONS = [
    ("Asia (Tokyo)",       "00:00", "05:00", "Nikkei, Hang Seng, ASX open",         "Minor bump – overnight sentiment"),
    ("China & Asia",       "02:00", "07:00", "Macro data releases",                   "Slow drift or reaction"),
    ("Europe (Frankfurt)", "06:00", "14:30", "DAX, CAC, Eurostoxx open",            "Noticeable bump – risk tone"),
    ("London",             "07:00", "15:30", "FTSE & major banks online",           "Second bump – liquidity surge"),
    ("US Pre-Market",      "12:00", "13:30", "CME desks warm up",                   "Gradual rise in volume"),
    ("US Cash Market Open","13:30", "20:00", "NYSE/Nasdaq open",                    "🔥 Biggest spike – volatility surge"),
    ("US Close",           "20:00", "21:00", "Cash market shuts",                   "Volume fades, spreads widen"),
]

# Dimmer color palette for dark theme (20% reduction in intensity)
COLORS = [
    "#2b6cb0",  # blue   – Asia
    "#6d4ed5",  # purple – China
    "#8b5cf6",  # violet – Europe
    "#c08497",  # pink   – London
    "#d97706",  # amber  – US Pre-Market
    "#dc2626",  # red    – US Cash Open
    "#7f1d1d",  # dark red – US Close
]

# Background gradient colors (dimmed for dark theme) — matching COLORS
BG_GRADIENTS = [
    "linear-gradient(90deg,#0f172a,#1e3a8a)",   # blue     – Asia
    "linear-gradient(90deg,#1e3a8a,#3b82f6)",   # lighter blue – China
    "linear-gradient(90deg,#312e81,#6d28d9)",   # purple   – Europe
    "linear-gradient(90deg,#6d28d9,#8b5cf6)",   # lighter purple – London
    "linear-gradient(90deg,#7f1d1d,#b91c1c)",   # red      – US Pre-Market
    "linear-gradient(90deg,#b91c1c,#ef4444)",   # lighter red – US Cash Open
    "linear-gradient(90deg,#ef4444,#991b1b)",   # dark red – US Close
]


def _to_hour_min(timestr: str) -> int:
    """Convert 'HH:MM' to total minutes since midnight."""
    h, m = timestr.split(":")
    return int(h) * 60 + int(m)


def _format_duration(start: str, end: str) -> str:
    """Return a human-readable duration string like '6h' or '1h 30m'."""
    start_min = _to_hour_min(start)
    end_min = _to_hour_min(end)
    if end_min < start_min:
        end_min += 24 * 60  # crosses midnight
    total = end_min - start_min
    hours = total // 60
    minutes = total % 60
    if minutes == 0:
        return f"{hours}h"
    return f"{hours}h {minutes}m"


def render_session_timeline():
    """Render the market session timeline — overlap chart first, then table."""
    fig = go.Figure()

    for i, (name, open_t, close_t, activity, impact) in enumerate(SESSIONS):
        start_min = _to_hour_min(open_t)
        end_min = _to_hour_min(close_t)
        if end_min < start_min:
            end_min += 24 * 60  # crosses midnight

        if end_min > 24 * 60:
            # First segment: start to midnight
            fig.add_trace(go.Bar(
                y=[name],
                x=[24 * 60 - start_min],
                base=[start_min],
                orientation="h",
                marker_color=COLORS[i % len(COLORS)],
                name=name,
                hovertemplate=f"<b>{name}</b><br>Open: {open_t}<br>Close: {close_t}<br>{activity}<extra></extra>",
                showlegend=False,
            ))
            # Second segment: midnight to end
            fig.add_trace(go.Bar(
                y=[name],
                x=[end_min - 24 * 60],
                base=[0],
                orientation="h",
                marker_color=COLORS[i % len(COLORS)],
                name=name,
                hovertemplate=f"<b>{name}</b><br>Open: {open_t}<br>Close: {close_t}<br>{activity}<extra></extra>",
                showlegend=False,
            ))
        else:
            fig.add_trace(go.Bar(
                y=[name],
                x=[end_min - start_min],
                base=[start_min],
                orientation="h",
                marker_color=COLORS[i % len(COLORS)],
                name=name,
                hovertemplate=f"<b>{name}</b><br>Open: {open_t}<br>Close: {close_t}<br>{activity}<extra></extra>",
                showlegend=False,
            ))

    # Overlap zone highlights
    fig.add_vrect(
        x0=12 * 60, x1=13.5 * 60,
        fillcolor="rgba(251, 191, 36, 0.12)",  # gold
        layer="above", line_width=0,
        annotation_text="London + US Pre-Market",
        annotation_position="top left",
        annotation_font=dict(color="#fbbf24", size=9),
    )
    fig.add_vrect(
        x0=7 * 60, x1=14.5 * 60,
        fillcolor="rgba(168, 85, 247, 0.08)",  # light purple
        layer="above", line_width=0,
    )
    fig.add_vline(
        x=13.5 * 60,
        line_dash="dash",
        line_color="#ef4444",
        line_width=1,
        annotation_text="US Cash Open",
        annotation_font=dict(color="#ef4444", size=9),
        annotation_position="top",
    )

    tick_vals = list(range(0, 25, 2))
    tick_labels = [f"{h:02d}:00" for h in tick_vals]

    fig.update_layout(
        title="Market Session Overlaps (London Time)",
        xaxis_title="Time of Day",
        yaxis_title="",
        height=224,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            tickvals=[v * 60 for v in tick_vals],
            ticktext=tick_labels,
            range=[0, 24 * 60],
            dtick=2 * 60,
        ),
        yaxis=dict(autorange="reversed"),
        barmode="overlay",
        bargap=0.25,
        margin=dict(l=120, r=40, t=50, b=30),
    )

    st.plotly_chart(fig, width="stretch")
    st.caption("🟦 Asia → 🟪 Europe → 🔴 America. Overlap zones highlighted in gold/purple.")

    # ── Table (with colored row backgrounds like original HTML) ────────
    st.markdown(
        "<h3 style='margin-top:16px;margin-bottom:8px;'>📋 Session Schedule</h3>",
        unsafe_allow_html=True
    )

    # Original message from Market pre-check.html
    st.markdown(
        "<div style='font-size:0.8rem;color:#9ca3af;margin-bottom:12px;'>"
        "Asia sets tone 🟦 → Europe refines it 🟪 → America detonates it 🔴. "
        "Use these color bands to time your ES/NQ prep visually."
        "</div>",
        unsafe_allow_html=True
    )

    # Build HTML table with gradient backgrounds per row
    # Use st.markdown with a single f-string to avoid escaping issues
    table_parts = []
    table_parts.append(
        '<table style="width:100%;border-collapse:collapse;font-size:0.85rem;margin-top:8px;">'
    )
    table_parts.append(
        '<thead><tr style="background:#111827;color:#f9fafb;">'
        '<th style="padding:8px;border:1px solid #1f2937;">Time (London)</th>'
        '<th style="padding:8px;border:1px solid #1f2937;">Region</th>'
        '<th style="padding:8px;border:1px solid #1f2937;">Market Activity</th>'
        '<th style="padding:8px;border:1px solid #1f2937;">Impact on ES/NQ</th>'
        '</tr></thead><tbody>'
    )

    for i, (name, open_t, close_t, activity, impact) in enumerate(SESSIONS):
        bg = BG_GRADIENTS[i % len(BG_GRADIENTS)]
        table_parts.append(
            f'<tr style="background:{bg};">'
            f'<td style="padding:8px;border:1px solid #1f2937;font-size:0.85rem;">{open_t}–{close_t}</td>'
            f'<td style="padding:8px;border:1px solid #1f2937;font-size:0.85rem;">{name}</td>'
            f'<td style="padding:8px;border:1px solid #1f2937;font-size:0.85rem;">{activity}</td>'
            f'<td style="padding:8px;border:1px solid #1f2937;font-size:0.85rem;">{impact}</td>'
            f'</tr>'
        )

    table_parts.append('</tbody></table>')
    table_html = ''.join(table_parts)

    st.markdown(table_html, unsafe_allow_html=True)
    st.caption("All times in London (BST/GMT). Times are references for opening — not exact exchange hours.")
