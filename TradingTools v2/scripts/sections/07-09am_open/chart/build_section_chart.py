"""
07-09am SECTION OVERLAY CHART
=============================

One self-contained HTML file. Run it, open it, the file is the chart forever --
no server, no network, plotly.js is embedded.

What it draws, top to bottom:

  1. PRICE  the chosen session's 1-min NQ close across 07:00-09:00
  2. VOLUME raw bars, with the spike threshold marked
  3. SPIKE RATIO vs a CROSS-DAY HOUR-SLOT baseline (each minute compared to the
     same clock minute on the OTHER days, leave-one-out)
  4. RECURRENCE how many of the 17 sessions spike in each minute -- the
     cross-day memory, drawn as the same x-axis so it lines up with price

The point of panel 4 sitting directly under panel 1: you can see whether the
minutes that spike every day line up with the moves on the day you traded.

WHY CROSS-DAY HOUR-SLOT AND NOT A TRAILING BASELINE
  A trailing baseline straddles dead air at session boundaries and reports
  FAKE PERFECT spikes at every round hour (06:00,07:00,08:00,09:00 all 17/17).
  The cross-day hour-slot baseline has zero perfect round hours while keeping
  the real ones (08:00 stays 15/17, 07:30 stays 13/17).

Usage:
    python build_section_chart.py                      # default session
    python build_section_chart.py --date 2026-09-16# your trading day
    python build_section_chart.py --date 2026-09-16 --spike-x 2.0
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# the .md table is the mark source: one bar per documented cluster
from report_parser import parse_section1

# rollover population comes from the shared owner, never restated here
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from shared.population import ROLLOVER_SESSIONS

# NOTE: this module no longer writes anything. It is imported by
# build_section1_marks.py, which owns the output path and the only write.
# the chart is a REPORT artifact
DB = Path(r"E:\1TradingApp\TradingTools v2\data\duckdb\replaydata.duckdb")
INSTRUMENT = "NQ"
WIN_START = 6 * 60 + 45  # 06:45 -- start early enough to show the buildup
WIN_END = 9 * 60  # 09:00
DAY_SECONDS = 24 * 3600

EXCLUDE = set(ROLLOVER_SESSIONS)  # overnight rollover, 0 bars


def load(limit: str | None = None) -> pd.DataFrame:
    con = duckdb.connect(str(DB), read_only=True)
    df = con.execute(
        """
        SELECT CAST(bucket AS DATE) AS date,
               bucket,
               CAST(EXTRACT(epoch FROM bucket) AS BIGINT) AS t,
               open, high, low, close, volume
        FROM bars_1min
        WHERE instrument = ?
        ORDER BY bucket
        """,
        [INSTRUMENT],
    ).fetchdf()
    con.close()

    df = df[df["volume"].notna() & df["close"].notna()]

    if limit:
        df = df[df["date"] <= pd.Timestamp(limit)]

    # Completeness is judged INSIDE the 07:00-09:00 window (120 bars), not on
    # the whole day. The section's population is 17 sessions; a date that does
    # not fill the window is excluded rather than silently contributing a
    # partial cross-day baseline.
    tod_all = (df["t"] % DAY_SECONDS) // 60
    inw = df[(tod_all >= WIN_START) & (tod_all < WIN_END)]
    counts = inw.groupby("date").size()
    complete = counts[counts >= 115].index
    df = df[df["date"].isin(complete) & ~df["date"].isin(EXCLUDE)]
    return df.reset_index(drop=True)


def window(df: pd.DataFrame) -> pd.DataFrame:
    tod = (df["t"] % DAY_SECONDS) // 60
    return df[(tod >= WIN_START) & (tod < WIN_END)].copy()


def add_cross_day_ratio(w: pd.DataFrame, spike_x: float) -> pd.DataFrame:
    """Ratio vs the same clock minute on every OTHER day (leave-one-out)."""
    w["tod"] = (w["t"] % DAY_SECONDS) // 60
    grp = w.groupby("tod")["volume"]
    # sum across days per minute-of-day, minus this session, over n-1 days
    tot = grp.transform("sum")
    cnt = grp.transform("count")
    loo_n = (cnt - 1).clip(lower=1)
    loo_mean = (tot - w["volume"]) / loo_n
    w["ratio"] = w["volume"] / loo_mean.replace(0, np.nan)
    w["spike"] = w["ratio"] >= spike_x
    return w


# Named windows, straight from findings/*.json. Nothing here is invented by
# this script -- every row is a published rate with its denominator.
NAMED_WINDOWS = [
    # (start, end, label, kind, days, of, note)
    ("06:55", "07:15", "OPENING SHAPE LADDER", "tool",   15, 17,
     "1_ONLY 3/15 - 1_THEN_1 5/15 - MANY 7/15. 2_SAME impossible by construction"),
    ("06:45", "07:50", "pre-London event window", "tool",   17, 17,
     "buildup -> peak -> resistance tag -> coordinated sell"),
    ("07:00", "07:03", "round hour", "artifact",           17, 17,
     "17/17 BUT on a session boundary -- structural until proven otherwise"),
    ("07:24", "07:30", "strongest early cluster", "both",   14, 17,
     "mean 35.9 pt - highest recurrence before 08:00"),
    ("07:29", "07:31", "volume ramp", "signal",            16, 17,
     "1.49x local - NOT a round hour, two methods agree"),
    ("07:55", "08:01", "08:00 setup", "both",               13, 17,
     "mean 48.2 pt, max 108 -- the window the 08:00 cell sits in"),
    ("07:58", "07:59", "pre-08:00 ramp", "signal",          14, 17,
     "1.44x local, 13 local spikes"),
    ("08:00", "08:03", "round hour", "artifact",           17, 17,
     "17/17 on a boundary -- real signals read 13-15/17"),
    ("08:20", "08:26", "late cluster", "both",              13, 17,
     "mean 37.0 pt"),
    ("08:32", "08:37", "late cluster", "both",              10, 17,
     "mean 49.8 pt, max 98.8"),
    ("08:56", "08:59", "section decay", "decay",             5, 17,
     "mean 15.6 pt, max 22 -- the section is dying"),
]

KIND_STYLE = {
    #name:(fill, line, label colour)
    "tool":     ("rgba(147,197,253,0.10)", "#93c5fd", "#bfdbfe"),
    "signal":   ("rgba(16,185,129,0.13)", "#10b981", "#6ee7b7"),
    "both":     ("rgba(251,191,36,0.11)", "#fbbf24", "#fcd34d"),
    "artifact": ("rgba(248,113,113,0.09)", "#f87171", "#fca5a5"),
    "decay":    ("rgba(100,116,139,0.10)", "#64748b", "#94a3b8"),
}


def hm_to_min(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


def recurrence(w: pd.DataFrame) -> pd.Series:
    """sessions with a spike / sessions present, per minute-of-day."""
    days = w["date"].nunique()
    hits = w.groupby("tod")["spike"].sum()
    present = w.groupby("tod")["date"].nunique()
    return (hits / present).sort_index()


def published_metrics() -> dict:
    """Published cluster metrics keyed by (start, end) clock window.

    Straight from findings/07-09am_scan.json -- nothing is recomputed here.
    A missing window means NO PUBLISHED CLUSTER, never a zero. Every rate
    keeps the numerator it was measured on.
    """
    f = Path(__file__).parent.parent / "findings" / "07-09am_scan.json"
    if not f.exists():
        return {}
    doc = json.loads(f.read_text(encoding="utf-8"))
    out = {}
    for rows in (doc.get("clusters") or {}).values():
        for r in rows:
            out[(r["start"], r["end"])] = r
    return out


def published_denominator() -> int | None:
    """The `of` the published rates were measured over (17), read from the
    findings JSON so the hover can never quote a truncated run's count."""
    f = Path(__file__).parent.parent / "findings" / "07-09am_scan.json"
    if not f.exists():
        return None
    doc = json.loads(f.read_text(encoding="utf-8"))
    pop = (doc.get("population") or {})
    for key in ("n_sessions", "sessions", "of", "n_days"):
        if isinstance(pop.get(key), int):
            return pop[key]
    # fall back to the widest `of` any published row was measured against
    vals = [r.get("of") for rows in (doc.get("clusters") or {}).values()
            for r in rows if isinstance(r.get("of"), int)]
    return max(vals) if vals else None


def spike_hover_rows(spikes: pd.DataFrame, mrows: dict, denom: int) -> list:
    """One customdata row per spike marker.

    Column order matches the hovertemplate index order: exact spike clock, the
    owning cluster's UTC range, n/days, up-first, consumption, and the
    give-back start (scan_07_09am.py: "when does the give-back START?").

    `denom` is the PUBLISHED session count from the findings JSON, not this
    chart run's n_days -- a --until-truncated run has fewer sessions and would
    otherwise print a rate that was never measured.
    """
    # Build the clock from each spike's OWN minute-of-day. The chart-level hhmm
    # pads minutes but not hours (it renders "7:30"), and reusing it would
    # mislabel every marker; tod is already aligned to the spike row.
    tod_sp = spikes["tod"].astype(int)
    clocks = (tod_sp // 60).map("{:02d}".format).astype(str) + ":" + \
             (tod_sp % 60).map("{:02d}".format).astype(str)
    wins = sorted(mrows.items(), key=lambda kv: hm_to_min(kv[0][0]))
    rows = []
    for tod, hh, close in zip(spikes["tod"], clocks, spikes["close"]):
        hit = next((r for (st, en), r in wins
                    if hm_to_min(st) <= int(tod) <= hm_to_min(en)), None)
        if hit is None:
            rows.append([hh, "not in a published cluster", "-", "-", "-", "-", "-",
                         f"{close:.2f}"])
            continue
        t = hit.get("timing") or {}
        med = hit.get("consumed_median_pct")
        ncon = hit.get("n_consumed_measured")
        cons = (f"{med:.1f}% median (n={ncon})" if med is not None and ncon else "-")
        gbs = (f"{t['cons_start_median_hm']} median (n={t.get('n_timed')})"
               if t.get("cons_start_median_hm") else "not timed")
        lag = (f"{t['lag_median_min']}m median"
               if t.get("lag_median_min") is not None else "-")
        rows.append([hh, f"{hit['start']}-{hit['end']}",
                     f"{hit.get('n_days')}/{denom}", hit.get("up_first") or "-",
                     cons, gbs, lag, f"{close:.2f}"])
    return rows


def build(df: pd.DataFrame, focus: str | None, spike_x: float) -> tuple[str, Path]:
    """Base chart for ONE session.

    price, volume, ratio, the spike markers and the recurrence panel all come
    from the single `focus` session. The cross-session aggregates live in
    build_section1_marks.py, which wraps this figure rather than replacing it.
    """
    w = add_cross_day_ratio(window(df), spike_x)
    dates = sorted(w["date"].dt.strftime("%Y-%m-%d").unique())
    if not dates:
        raise SystemExit("no complete sessions in range")

    n_days = w["date"].nunique()
    _pub_denom = published_denominator()

    # default to the most recent complete session when --date is omitted
    if focus and focus not in dates:
        focus = dates[-1]
    if focus is None:
        focus = dates[-1]
    ses = w[w["date"].dt.strftime("%Y-%m-%d") == focus].copy()
    base = ses["t"].min()
    ses["min"] = ((ses["t"] - base) // 60).astype(int)
    hhmm = (ses["tod"] // 60).astype(int).astype(str) + ":" + (
        ses["tod"] % 60
    ).astype(int).astype(str).str.zfill(2)
    spikes = ses[ses["spike"]]
    _pub_denom_used = _pub_denom or n_days

    rec = recurrence(w)
    rec_x = ((rec.index - rec.index.min()) // 1).astype(float)
    rec_y = [rec[v] for v in rec.index]

    fig = make_subplots(
        rows=4,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.045,
        row_heights=[0.44, 0.20, 0.16, 0.20],
        subplot_titles=(
            f"PRICE  {INSTRUMENT} 1-min · {focus}",
            "VOLUME  (bars) · dashed = spike threshold",
            f"SPIKE RATIO vs cross-day hour-slot baseline · threshold {spike_x}x",
            f"RECURRENCE  sessions spiking / {n_days} sessions  · the cross-day memory",
        ),
    )

    # 1 price  (median, not one session)
    fig.add_trace(
        go.Scatter(
            x=ses["min"], y=ses["close"], mode="lines",
            line=dict(color="#60a5fa", width=1.7),
            name=f"{focus} close",
            hovertemplate="%{y:.2f}<extra></extra>",
        ),
        row=1, col=1,
    )
    for m in spikes["min"]:
        fig.add_trace(
            go.Scatter(
                x=[m, m], y=[float(ses["close"].min()), float(ses["close"].max())],
                mode="lines", line=dict(color="#f87171", width=1, dash="dot"),
                showlegend=False, hoverinfo="skip",
            ),
            row=1, col=1,
        )
    if len(spikes):
        fig.add_trace(
            go.Scatter(
                x=spikes["min"], y=spikes["close"], mode="markers",
                marker=dict(size=8, color="#f87171", symbol="triangle-down",
                            line=dict(width=1, color="white")),
                name="SPIKE",
                customdata=spike_hover_rows(spikes, published_metrics(),
                                            _pub_denom or n_days),
                hovertemplate=(
                    "<b>SPIKE %{customdata[0]} UTC</b><br>"
                    "range: %{customdata[1]}<br>"
                    "n/days: %{customdata[2]}<br>"
                    "up-first: %{customdata[3]}<br>"
                    "consumed: %{customdata[4]}<br>"
                    "give-back start: %{customdata[5]}<br>"
                    "lag from spike: %{customdata[6]}<br>"
                    "close: %{customdata[7]}<extra></extra>"),
            ),
            row=1, col=1,
        )

    # 2 volume  (median bar per clock minute)
    col = spikes["volume"].mean() if len(spikes) else ses["volume"].mean() * 2
    fig.add_trace(
        go.Bar(
            x=ses["min"], y=ses["volume"],
            marker_color=np.where(ses["spike"], "#f87171", "#64748b"),
            name="volume", showlegend=False,
            hovertemplate="%{y:,}<extra></extra>",
        ),
        row=2, col=1,
    )
    fig.add_hline(y=col, line_dash="dash", line_color="#f87171",
                  row=2, col=1)
    fig.update_yaxes(title_text="", row=2, col=1)

    # freeze the price range FIRST so no annotation can stretch it
    _p_lo, _p_hi = float(ses["close"].min()), float(ses["close"].max())
    _pad = (_p_hi - _p_lo) * 0.14 or 1.0
    fig.update_yaxes(range=[_p_lo - _pad * 0.6, _p_hi + _pad], row=1, col=1,
                     fixedrange=False)

    # 3 ratio  (this session's leave-one-out ratio vs the cross-day baseline)
    fig.add_trace(
        go.Scatter(
            x=ses["min"], y=ses["ratio"], mode="lines",
            line=dict(color="#22d3ee", width=1.5), name="ratio",
            hovertemplate="%{y:.2f}x<extra></extra>",
        ),
        row=3, col=1,
    )
    fig.add_hline(y=spike_x, line_dash="dash", line_color="#dc2626", row=3, col=1)
    fig.update_yaxes(title_text="x", row=3, col=1)

    # 4 recurrence  (sessions spiking / total, per clock minute)
    fig.add_trace(
        go.Bar(
            x=rec_x, y=[v * 100 for v in rec_y],
            marker_color=np.where(np.array(rec_y) >= 0.75, "#10b981",
                                  np.where(np.array(rec_y) >= 0.5, "#fbbf24", "#475569")),
            name="recurrence", showlegend=False,
            hovertemplate="%{y:.0f}%<extra></extra>",
        ),
        row=4, col=1,
    )
    fig.add_hline(y=75, line_dash="dot", line_color="#10b981", row=4, col=1)
    fig.add_hline(y=50, line_dash="dot", line_color="#fbbf24", row=4, col=1)
    fig.update_yaxes(title_text="% of sessions", range=[0, 105], row=4, col=1)

    # ---- named event windows, shaded on EVERY panel so they line up
    lo, hi = ses["min"].min(), ses["min"].max()
    for st, en, label, kind, days, of, note in NAMED_WINDOWS:
        x0, x1 = hm_to_min(st) - (base % DAY_SECONDS) // 60, hm_to_min(en) - (base % DAY_SECONDS) // 60
        if x1 < lo or x0 > hi:
            continue
        fill, edge, txt = KIND_STYLE[kind]
        fig.add_vrect(x0=x0, x1=x1, fillcolor=fill, line_width=0,
                      layer="below", row="all", col=1)
        fig.add_vline(x=x0, line_width=1, line_dash="dash", line_color=edge,
                      opacity=0.55, row="all", col=1)

    # Labels use PRICE coordinates for y and MINUTE-INDEX for x. Mixing the two
    # collapses the price axis -- that is what broke the price panel once.
    p_lo, p_hi = float(ses["close"].min()), float(ses["close"].max())
    pad = (p_hi - p_lo) * 0.06 or 1.0
    y_top, y_bot = p_hi + pad, p_lo - pad * 0.6

    # one label per distinct window, price panel only, stacked in rows so
    # narrow windows do not print on top of each other
    seen = set()
    lane = 0
    for st, en, label, kind, days, of, note in NAMED_WINDOWS:
        key = (st, en)
        if key in seen:
            continue
        seen.add(key)
        x0 = hm_to_min(st) - (base % DAY_SECONDS) // 60
        x1 = hm_to_min(en) - (base % DAY_SECONDS) // 60
        if x1 < lo or x0 > hi:
            continue
        _, edge, txt = KIND_STYLE[kind]
        ytxt = y_top - lane * ((p_hi - p_lo) * 0.062)
        fig.add_annotation(
            x=(x0 + x1) / 2, y=ytxt,
            text=(f"<b>{label}</b>"
                  f"<br><span style='font-size:8px'>{days}/{of} days</span>"),
            showarrow=False, font=dict(size=9, color=txt),
            bgcolor="rgba(8,9,10,0.78)", bordercolor=edge, borderwidth=1,
            borderpad=3, row=1, col=1,
        )
        lane = (lane + 1) % 3

    # x ticks are UTC clock read off the panel's own minute-of-day. The old
    # hardcoded [0,15,...,134] list only ever labelled row 4, so the PRICE panel
    # -- where the markers live -- had no axis at all and lone spikes read as
    # nothing. Every panel now carries the same UTC labels.
    ticks = sorted(set(int(v) for v in ses["min"]))[::15]
    if ticks and ticks[-1] != int(ses["min"].max()):
        ticks.append(int(ses["min"].max()))
    ticktext = []
    for t in ticks:
        tot = base + t * 60
        hm = datetime.utcfromtimestamp(tot).strftime("%H:%M")
        n = int((ses["min"] == t).sum())
        ticktext.append(f"{hm}" + (f"\n{n}spk" if n else ""))

    for r in (1, 2, 3, 4):
        fig.update_xaxes(tickvals=ticks, ticktext=ticktext,
                         showticklabels=(r == 4), row=r, col=1)
    fig.update_xaxes(range=[float(ses["min"].min()), float(ses["min"].max())],
                     row=4, col=1)

    n_sp = int(ses["spike"].sum())
    fig.update_layout(
        title=dict(
            text=(
                f"<b>07-09am section overlay</b> · {focus} · "
                f"{n_sp} spike minute(s) in this session"
                f"<br><sup>red = spike vs cross-day hour-slot baseline · "
                f"green panel = fires on >=75% of the {n_days} sessions · "
                f"{len(dates)} complete sessions in range</sup>"
            ),
            x=0.01,
        ),
        height=1000,
        paper_bgcolor="#08090a",
        plot_bgcolor="#08090a",
        font=dict(color="#e5e7eb"),
        margin=dict(l=60, r=30, t=110, b=50),
        template="plotly_dark",
        hovermode="x unified",
        bargap=0.15,
        legend=dict(orientation="h", y=1.06, x=0),
    )
    # NOTE: added AFTER update_layout on purpose. Passing annotations= to
    # update_layout REPLACES fig.layout.annotations and silently deletes every
    # per-panel window label added earlier.
    fig.add_annotation(
        xref="paper", yref="paper", x=0, y=1.10, showarrow=False, xanchor="left",
        text="WINDOWS:  <span style='color:#93c5fd'>tool</span> · "
             "<span style='color:#10b981'>signal ≥13/17</span> · "
             "<span style='color:#fbbf24'>spike+break</span> · "
             "<span style='color:#f87171'>round-hour artifact</span> · "
             "<span style='color:#94a3b8'>decay</span>",
        font=dict(size=10, color="#94a3b8"),
    )

    for r in (1, 2, 3, 4):
        fig.update_xaxes(showgrid=True, gridcolor="#1f2937", row=r, col=1)
        fig.update_yaxes(showgrid=True, gridcolor="#111827", zeroline=False,
                         row=r, col=1)

    return focus, fig

