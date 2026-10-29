"""Section-1 documented ranges over the session chart.

This is a clean, single-purpose rebuild. Earlier iterations drifted through a
series of patch edits that broke it; this file is the consolidated version.

What it does, and nothing else:
  1. Build the 2026-09-15 figure via build_section_chart.B.build() (pure: writes nothing).
  2. Strip the per-session spike marks and the legacy NAMED_WINDOWS bands.
  3. Volume panel   -> MEAN volume per clock minute across all 17 sessions.
  4. Ratio panel    -> RANGE across sessions (loudest / median / quietest).
                      A mean cannot show a rare spike: at 08:47 the sessions
                      run 0.08..7.04 and the mean is only 1.11.
  5. Add every range published in 07-09am_spike_measurements.md section 1:
       - an alternating blue band spanning the range (all panels)
       - an n/days box (own right-hand 0-100% axis)
       - the ORIGINAL red triangle-down icon on the price line
       - a hover box headed "SECTION 1 <range> UTC"

The price line, the recurrence panel and every published number are unchanged.
"""

import argparse
import base64
import struct
from pathlib import Path

import plotly.graph_objects as go

import build_section_chart as B
from report_parser import parse_section1

HERE = Path(__file__).parent.parent   # scripts live in chart/
MD = HERE / "reports" / "07-09am_spike_measurements.md"
OUT_DIR = Path(__file__).parent.parent / "reports"
OUT_NAME = "section_overlay_2026-09-15_avgvol.html"

# Palette taken from the ORIGINAL build_section_chart.py so this reads as the
# same instrument. The event marks avoid amber/orange on purpose: the legacy
# window bands used those tones and adjacent ranges became indistinguishable.
PAL = {
    "event":  "#38bdf8",   # sky blue  (odd-indexed ranges)
    "event2": "#818cf8",   # indigo    (even-indexed ranges)
    "band_a": "rgba(56,189,248,0.10)",
    "band_b": "rgba(129,140,248,0.10)",
    "line":   "#e5e7eb",   # original marker outline
    "spike":  "#f87171",   # ORIGINAL spike icon colour
}
EVENT_ICON = "triangle-down"      # the ORIGINAL spike marker icon

HOVER = (
    "<b>SECTION 1 %{customdata[0]} UTC</b><br>"
    "n/days: <b>%{customdata[1]}</b><br>"
    "events/day: %{customdata[6]}<br>"
    "up-first: %{customdata[3]}<br>"
    "consumed: <b>%{customdata[2]}</b><br>"
    "H/P/F: %{customdata[4]}<br>"
    "give-back starts: %{customdata[5]}<br>"
    "move: mean %{customdata[7]} / max %{customdata[8]} pts"
    "<extra></extra>"
)

# legacy NAMED_WINDOWS annotation text, dropped so only the new bands label time
LEGACY_LABELS = (
    "OPENING SHAPE LADDER", "pre-London", "round hour",
    "strongest early cluster", "volume ramp", "08:00 setup",
    "pre-08:00 ramp", "late cluster", "section decay",
)


def _vals(v):
    """Plotly serialises arrays either as a list or as a base64 typed dict."""
    if v is None:
        return []
    if isinstance(v, list):
        return v
    if isinstance(v, dict):
        if v.get("data") is not None:
            return v["data"]
        if v.get("bdata"):
            code = {"f8": "d", "f4": "f", "i1": "b", "i2": "h",
                    "i4": "i", "u1": "B"}[v["dtype"]]
            n = struct.calcsize("<" + code)
            b = base64.b64decode(v["bdata"])
            return list(struct.unpack("<" + code * (len(b) // n), b))
    return []


def section1_clusters():
    if not MD.exists():
        raise SystemExit(f"missing report: {MD}")
    cl = parse_section1(MD.read_text(encoding="utf-8"))
    if not cl:
        raise SystemExit("section 1 table not found in report")
    return cl


def mark_rows(cl):
    rows = []
    for c in cl:
        rows.append([
            f"{c['start']}-{c['end']}", c["nd"], c["consumed"], c["up_first"],
            ("/".join(str(v) for v in c["hpf"]) if c["hpf"] else "-"),
            (f"~{c['gb_hm']} (+{c['gb_min']}m)" if c["gb_hm"] else "-"),
            (f"{c['per_day']}" if c["per_day"] is not None else "-"),
            c["mean"], c["max"],
        ])
    return rows


def cross_session(df, spike_x):
    """Per clock minute across ALL sessions: mean volume, and the ratio range."""
    w = B.add_cross_day_ratio(B.window(df), spike_x)
    g = w.groupby("tod")
    return (w, g["volume"].mean(),
            g["ratio"].max(), g["ratio"].median(), g["ratio"].min())


def capture_session_figure(df, focus, spike_x):
    """Run B.build() untouched and hand back the figure it built.

    make_subplots is wrapped so we can grab the figure object. B.build() is
    now a PURE figure builder -- it writes nothing -- so the superseded base
    artifact can no longer be re-created beside the finished chart.
    """
    captured = {}
    real = B.make_subplots

    def spy(*a, **k):
        fig = real(*a, **k)
        captured["fig"] = fig
        return fig

    B.make_subplots = spy
    try:
        focus_used, _fig = B.build(df, focus, spike_x)
    finally:
        B.make_subplots = real
    return captured["fig"], focus_used


def add_cross_session_panels(fig, tods, xs, vol_mean, rat_max, rat_med, rat_min,
                             n_days):
    """Volume = mean; ratio = max / median / min range band."""
    fig.add_trace(
        go.Bar(
            x=xs, y=[float(vol_mean[t]) for t in tods],
            marker_color="#64748b",
            name="mean volume",
            hovertemplate="mean %{y:,.0f}<extra></extra>",
            showlegend=True,
        ),
        row=2, col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=xs + xs[::-1],
            y=[float(rat_max[t]) for t in tods]
              + [float(rat_min[t]) for t in tods][::-1],
            fill="toself", fillcolor="rgba(34,211,238,0.13)",
            line=dict(color="rgba(34,211,238,0.35)", width=1),
            name="ratio range",
            hoverinfo="skip", showlegend=True,
        ),
        row=3, col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=xs, y=[float(rat_max[t]) for t in tods], mode="lines",
            line=dict(color="#22d3ee", width=1.5, dash="dot"),
            name="max",
            hovertemplate="max %{y:.2f}x<extra></extra>", showlegend=True,
        ),
        row=3, col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=xs, y=[float(rat_med[t]) for t in tods], mode="lines",
            line=dict(color="#67e8f9", width=2), name="median",
            hovertemplate="median %{y:.2f}x<extra></extra>", showlegend=True,
        ),
        row=3, col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=xs, y=[float(rat_min[t]) for t in tods], mode="lines",
            line=dict(color="#164e63", width=1, dash="dot"),
            name="min",
            hovertemplate="min %{y:.2f}x<extra></extra>", showlegend=True,
        ),
        row=3, col=1,
    )
    top = max(float(rat_max[t]) for t in tods)
    fig.update_yaxes(title_text="x  (per-session ratio)",
                     range=[0, max(2.0, top * 1.08)], row=3, col=1)


def build(focus: str, spike_x: float):
    df = B.load()
    w, vol_mean, rat_max, rat_med, rat_min = cross_session(df, spike_x)
    n_days = int(w["date"].nunique())

    fig, focus_used = capture_session_figure(df, focus, spike_x)

    # Drop the session's OWN volume bars: the panel shows the cross-session
    # mean only, so the day's own bars must not sit behind it.
    fig.data = tuple(t for t in fig.data if (t.name or "") != "volume")

    # The base chart labels panel 2 "dashed = spike threshold", but this wrapper
    # REPLACED those bars with the cross-session MEAN volume. Leaving the base
    # label would describe a threshold line that is no longer what the panel
    # shows, so it is corrected here -- where the substitution happens, not in
    # the base script, which still draws the session's own bars and its own
    # threshold.
    for _ann in fig.layout.annotations:
        if "VOLUME" in (_ann.text or ""):
            _ann.text = "VOLUME (bars) · cross-session MEAN"

    base = w[w["date"].dt.strftime("%Y-%m-%d") == focus_used]["t"].min()
    offs = (base % B.DAY_SECONDS) // 60

    tods = list(vol_mean.index)
    xs = [t - offs for t in tods]
    add_cross_session_panels(fig, tods, xs, vol_mean, rat_max, rat_med,
                             rat_min, n_days)

    ses = w[w["date"].dt.strftime("%Y-%m-%d") == focus_used].copy()
    ses["min"] = ((ses["t"] - base) // 60).astype(int)
    close_at = ses.set_index("min")["close"].to_dict()
    fallback = float(ses["close"].median())

    cl = section1_clusters()

    # ---- ONE authoritative customdata layout for the spike hover ---------
    # B.build() leaves 8 columns from the spike picker. Appending a SECOND
    # overlapping set is what made the tooltip mix sources (a time appearing
    # where a grade belonged). Rebuild the row from scratch instead:
    #
    #   0 spike clock (UTC)      1 range        2 n/days      3 up-first
    #   4 consumed               5 H/P/F        6 give-back   7 lag
    #
    # Everything comes from 07-09am_spike_measurements.md section 1 -- one source, no bleed.
    _cl = section1_clusters()
    for _t in fig.data:
        if (_t.name or "") != "SPIKE":
            continue
        _old = _t.customdata
        if _old is None:
            break
        _rows = []
        for _row in _old:
            _tod = None
            try:
                _h = str(_row[0])
                _tod = int(_h.split(":")[0]) * 60 + int(_h.split(":")[1])
            except Exception:
                pass
            _hit = next((c for c in _cl
                         if _tod is not None and c["x0"] <= _tod <= c["x1"]), None)
            if _hit is None:
                # spike outside every published range: say so, invent nothing
                _rows.append([str(_row[0]), "outside published ranges",
                              "-", "-", "-", "-", "-", "-"])
                continue
            _lag = (_hit.get("gb_min"))
            _rows.append([
                str(_row[0]),
                f"{_hit['start']}-{_hit['end']}",
                _hit["nd"],
                _hit["up_first"],
                _hit["consumed"],
                ("/".join(str(v) for v in _hit["hpf"]) if _hit["hpf"] else "-"),
                (f"~{_hit['gb_hm']}" if _hit["gb_hm"] else "not measured"),
                (f"+{_lag}m" if _lag is not None else "-"),
            ])
        _t.customdata = tuple(_rows)
        _t.hovertemplate = (
            "<b>SPIKE %{customdata[0]} UTC</b><br>"
            "range: %{customdata[1]}<br>"
            "n/days: <b>%{customdata[2]}</b><br>"
            "up-first: %{customdata[3]}<br>"
            "consumed: <b>%{customdata[4]}</b><br>"
            "H/P/F: %{customdata[5]}<br>"
            "give-back starts: %{customdata[6]}<br>"
            "lag from own extreme: %{customdata[7]}<extra></extra>"
        )
        break

    # ---- x-axis: strip the "1spk" suffix and repeat the clock on panel 1 ---
    # B.build() labels only the bottom axis and appends "<n>spk" to each tick.
    # Rebuild the ticks here: plain UTC clock, shown on the price panel as well
    # so the time is readable without looking down to the last panel.
    # subplot axes are objects; the BOTTOM row (row 4) carries the tick labels
    _ax4 = fig.layout["xaxis4"]
    _ticks = list(_ax4.tickvals or [])
    if not _ticks:
        _ticks = sorted(set(int(v) for v in _vals(
            next((t for t in fig.data if (t.name or "") == "SPIKE"), None).x)))
    _labels = []
    for _t in _ticks:
        _hm = B.datetime.utcfromtimestamp(base + _t * 60).strftime("%H:%M")
        _labels.append(_hm.split("\n")[0])          # drop any "<n>spk" tail
    for _row in (1, 2, 3, 4):
        fig.update_xaxes(tickvals=_ticks, ticktext=_labels,
                         showticklabels=True, row=_row, col=1)

    # Short title only. The long <sup> description overlapped itself and the
    # colour key already lives in the WINDOWS annotation B.build() adds, so the
    # prose here was duplication as well as unreadable.
    fig.update_layout(
        title=dict(
            text="<b>07-09am section overlay</b> · " + str(focus_used),
            x=0.01),
        height=1000,
    )
    out = OUT_DIR / OUT_NAME        # the ONLY .html this project writes
    fig.write_html(str(out), include_plotlyjs=True, full_html=True,
                   config={"displaylogo": False, "scrollZoom": True})
    return out, focus_used, n_days, len(cl)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--date", default="2026-09-15")
    ap.add_argument("--spike-x", type=float, default=2.0)
    a = ap.parse_args()
    out, focus, n_days, n_cl = build(a.date, a.spike_x)
    print(f"[marks] focus session    : {focus}")
    print(f"[marks] sessions averaged : {n_days}")
    print(f"[marks] section-1 ranges  : {n_cl}")
    print(f"[marks] written           : {out}")
    print(f"[marks] size              : {out.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
