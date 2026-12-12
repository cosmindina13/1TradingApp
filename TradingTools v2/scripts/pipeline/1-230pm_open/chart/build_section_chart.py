"""Pure chart builder for the 1-230pm section. Writes NOTHING.

Dataviz reference: three stacked panels sharing a minute-of-day x axis.
Panels: price + spike markers, volume + spike threshold, and the count of
live-computed sessions spiking at each minute (no parsed recurrence table).
"""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

X0_MIN = 780  # 13:00
X1_MIN = 870  # 14:30


def _hhmm(minute: int) -> str:
    m = int(minute)
    return f"{m // 60:02d}:{m % 60:02d}"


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
    work = df.copy()
    work["session_date"] = work["session_date"].astype(str)
    work = work.sort_values(["session_date", "minute"])
    work["t30"] = _trailing_mean(work)
    work["is_spike"] = work["volume"] >= spike_x * work["t30"]

    focus_df = work[(work["session_date"] == str(focus)) & (work["minute"].between(X0_MIN, X1_MIN))]
    recon_spikes = int(focus_df["is_spike"].sum())

    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.50, 0.20, 0.30],
        vertical_spacing=0.03,
        subplot_titles=("Price (1-min close)", "Volume vs spike threshold", "Sessions spiking at each minute (live)"),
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
        fig.add_trace(
            go.Scatter(
                x=sp["minute"],
                y=sp["close"],
                mode="markers",
                name="spike minute",
                marker=dict(color="#f87171", size=8, line=dict(color="#fecaca", width=1)),
                text=[f"{_hhmm(m)}" for m in sp["minute"]],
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
        title=f"1-230pm open - {focus} - focus session vs {nsessions} canonical sessions",
    )

    checks = {
        "parsed_rows": 0,
        "recomputed_spikes": recon_spikes,
        "parsed_matches_recomputed": "n/a (recurrence table retired)",
    }
    return focus, fig, checks
