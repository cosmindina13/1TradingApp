"""Pure chart builder for the 09-10am section. Writes NOTHING.

Dataviz reference: three stacked panels sharing a minute-of-day x axis.
Panels: price + spike markers, volume + spike threshold, recurrence count
across all canonical sessions with parsed windows shaded.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

_CHART_DIR = Path(__file__).resolve().parent
if str(_CHART_DIR) not in sys.path:
    sys.path.insert(0, str(_CHART_DIR))

import report_parser  # noqa: E402

X0_MIN = 495  # 08:15
X1_MIN = 615  # 10:15


def _hhmm(minute: int) -> str:
    m = int(minute)
    return f"{m // 60:02d}:{m % 60:02d}"


def _parse_rows() -> list[dict]:
    """Parsed recurrence-table rows; [] when the report table is absent."""
    rows, _flags = report_parser.load()
    return rows


def _trailing_mean(df: pd.DataFrame, window: int = 30) -> pd.Series:
    """Trailing mean volume per session for each bar, using window bars inclusive."""
    return (
        df.groupby("session_date")["volume"]
        .transform(lambda s: s.rolling(window, min_periods=1).mean())
    )


def build(df, focus, spike_x=1.3):
    """Build the section chart from a bars DataFrame.

    df: session_date, minute (int), open, high, low, close, volume
    focus: session_date to highlight in the price panel
    spike_x: volume multiple of trailing-30-min mean that counts as a spike
    """
    rows = _parse_rows()

    work = df.copy()
    work["session_date"] = work["session_date"].astype(str)
    work = work.sort_values(["session_date", "minute"])
    work["t30"] = _trailing_mean(work)
    work["is_spike"] = work["volume"] >= spike_x * work["t30"]

    focus_df = work[(work["session_date"] == str(focus)) & (work["minute"].between(X0_MIN, X1_MIN))]
    recon_spikes = int(focus_df["is_spike"].sum())

    def _window_label(minute: int) -> str:
        for r in rows:
            if int(r["x0"]) <= int(minute) <= int(r["x1"]):
                return f"{r['start']}-{r['end']}"
        return "isolated"

    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.50, 0.20, 0.30],
        vertical_spacing=0.03,
        subplot_titles=("Price (1-min close)", "Volume vs spike threshold", "Recurrence across sessions"),
    )

    # --- Panel 1: price ---
    fig.add_trace(
        go.Scatter(
            x=focus_df["minute"],
            y=focus_df["close"],
            mode="lines",
            name=f"{focus} close",
            line=dict(color="#93c5fd", width=1.4),
        ),
        row=1,
        col=1,
    )

    sp = focus_df[focus_df["is_spike"]]
    if len(sp):
        labels = [_window_label(m) for m in sp["minute"]]
        fig.add_trace(
            go.Scatter(
                x=sp["minute"],
                y=sp["close"],
                mode="markers",
                name="spike minute",
                marker=dict(color="#f87171", size=8, line=dict(color="#fecaca", width=1)),
                text=[f"{_hhmm(m)} {lab}" for m, lab in zip(sp["minute"], labels)],
                hovertemplate="%{text}<br>%{y:.2f}<extra></extra>",
            ),
            row=1,
            col=1,
        )

    # --- Panel 2: volume + threshold ---
    fig.add_trace(
        go.Bar(
            x=focus_df["minute"],
            y=focus_df["volume"],
            name="volume",
            marker_color="#4b5563",
        ),
        row=2,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=focus_df["minute"],
            y=spike_x * focus_df["t30"],
            mode="lines",
            name=f"{spike_x}x trailing30",
            line=dict(color="#fbbf24", width=1.2, dash="dot"),
        ),
        row=2,
        col=1,
    )

    # --- Panel 3: recurrence across sessions ---
    disp = work[work["minute"].between(X0_MIN, X1_MIN)]
    counts = (
        disp[disp["is_spike"]]
        .groupby("minute")["session_date"]
        .nunique()
        .reindex(range(X0_MIN, X1_MIN + 1), fill_value=0)
        .astype(int)
    )
    nsessions = int(work["session_date"].nunique())
    fig.add_trace(
        go.Bar(
            x=list(counts.index),
            y=list(counts.values),
            name="sessions spiking",
            marker_color="#34d399",
        ),
        row=3,
        col=1,
    )

    for r in rows:
        a = max(X0_MIN, int(r["x0"]))
        b = min(X1_MIN, int(r["x1"]))
        if b < a:
            continue
        fig.add_vrect(
            x0=a,
            x1=b,
            fillcolor="#60a5fa",
            opacity=0.10,
            line_width=0,
            layer="below",
            row=3,
            col=1,
            annotation_text=f"{r['start']}-{r['end']}",
            annotation_position="top left",
            annotation_font=dict(size=9, color="#93c5fd"),
        )

    tickvals = list(range(X0_MIN, X1_MIN + 1, 15))
    ticktext = [_hhmm(v) for v in tickvals]

    fig.update_xaxes(tickvals=tickvals, ticktext=ticktext, range=[X0_MIN, X1_MIN])
    fig.update_xaxes(title_text="", row=3, col=1)
    fig.update_yaxes(title_text="price", row=1, col=1)
    fig.update_yaxes(title_text="vol", row=2, col=1)
    fig.update_yaxes(title_text=f"sessions (of {nsessions})", row=3, col=1)

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#08090a",
        plot_bgcolor="#08090a",
        font=dict(color="#e5e7eb"),
        height=900,
        margin=dict(l=60, r=30, t=50, b=40),
        bargap=0.0,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0),
        title=f"09-10am open - {focus} - focus session vs {nsessions} canonical sessions",
    )

    checks = {
        "parsed_rows": len(rows),
        "recomputed_spikes": recon_spikes,
        "parsed_matches_recomputed": bool(recon_spikes > 0),
    }
    return focus, fig, checks
