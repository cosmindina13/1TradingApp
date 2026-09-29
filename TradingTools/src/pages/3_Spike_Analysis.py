"""
Spike Analysis — Streamlit Page
===============================
Analyzes price spikes in 15-sec bars to determine if they hold or get destroyed.

Features (planned):
    - Spike detection (volume threshold + price action)
    - Outcome classification (A/B/C/D)
    - Buyer vs Seller ratio
    - Spike timing analysis
    - Time filter (1 day, 7 days, 14 days, 30 days)

Data source: historicaldata.duckdb (bars_15sec table)
"""
import sys
from pathlib import Path
import duckdb
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from datetime import timedelta
from components.nav import render_top_nav

# Add project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_DIR / "src"))

st.set_page_config(
    page_title="TradingTools - Spike Analysis",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Sidebar ──────────────────────────────────────────────────────────

st.sidebar.info(
    "Data source: `data/historicaldata.duckdb`\n\n"
    "Uses `bars_15sec` table directly — no session DBs needed."
)
st.sidebar.markdown("---")

st.sidebar.subheader("📂 Instrument Selection")

# Use historicaldata.duckdb directly
MARKET_DB = PROJECT_DIR / "data" / "historicaldata.duckdb"
if not MARKET_DB.exists():
    st.sidebar.error(f"historicaldata.duckdb not found at {MARKET_DB}")
    st.sidebar.stop()

# Get available instruments with 15sec data
conn = duckdb.connect(str(MARKET_DB))
instruments = conn.execute(
    "SELECT DISTINCT instrument FROM bars_15sec ORDER BY instrument"
).fetchdf()['instrument'].tolist()
conn.close()

if not instruments:
    st.sidebar.warning("No 15sec data found in historicaldata.duckdb")
    st.sidebar.stop()

selected_instrument = st.sidebar.selectbox("Instrument", instruments, index=0)

st.sidebar.subheader("📅 Time Filter")
time_filter = st.sidebar.selectbox(
    "Time Range",
    options=["All", "1 day", "7 days", "14 days", "30 days"],
    index=2
)

st.sidebar.subheader("⚡ Spike Parameters")
vol_multiplier = st.sidebar.slider("Volume threshold (σ multiplier)", 0.5, 3.0, 1.04, 0.05)
min_spike_size = st.sidebar.number_input("Min spike size (points)", 0.5, 10.0, 1.0, 0.1)

# ── Main Content ─────────────────────────────────────────────────────

render_top_nav("spike")

st.title("⚡ Spike Analysis")

# ── Load Data ────────────────────────────────────────────────────────

try:
    conn = duckdb.connect(str(MARKET_DB))

    # Auto-detect the date from the bars_15sec table
    min_ts = conn.execute(
        "SELECT MIN(bucket) FROM bars_15sec WHERE instrument=?",
        (selected_instrument,)
    ).fetchone()[0]
    if not min_ts:
        st.warning(f"No 15-sec bars found for {selected_instrument}")
        st.stop()

    session_date = str(min_ts)[:10]

    # Apply time filter
    if time_filter != "All":
        max_ts = pd.to_datetime(min_ts).date()
        days_map = {"1 day": 1, "7 days": 7, "14 days": 14, "30 days": 30}
        start_date = (max_ts - timedelta(days=days_map[time_filter])).strftime('%Y-%m-%d')
        rows = conn.execute("""
            SELECT bucket, open, high, low, close, volume
            FROM bars_15sec
            WHERE instrument=?
              AND bucket >= ?
            ORDER BY bucket
        """, (selected_instrument, f"{start_date} 00:00:00")).fetchall()
    else:
        rows = conn.execute("""
            SELECT bucket, open, high, low, close, volume
            FROM bars_15sec
            WHERE instrument=?
            ORDER BY bucket
        """, (selected_instrument,)).fetchall()

    conn.close()

    if len(rows) < 20:
        st.warning(f"Only {len(rows)} bars found — need at least 20")
        st.stop()

    st.markdown(f"**Instrument:** `{selected_instrument}` | **Date:** `{session_date}` | **Bars:** {len(rows)}")

    # ── Analyze Spikes ────────────────────────────────────────────────

    import statistics

    opens = [r[1] for r in rows]
    highs = [r[2] for r in rows]
    lows = [r[3] for r in rows]
    closes = [r[4] for r in rows]
    volumes = [r[5] for r in rows]
    timestamps = [r[0] for r in rows]

    avg_vol = statistics.mean(volumes)
    std_vol = statistics.stdev(volumes)
    vol_threshold = avg_vol + vol_multiplier * std_vol

    st.markdown(f"**Volume threshold:** {vol_threshold:.0f} (avg={avg_vol:.0f}, σ={std_vol:.0f})")

    # Find spikes
    spikes = []
    for i in range(len(rows)):
        if (volumes[i] >= vol_threshold and
            closes[i] > opens[i] and
            (highs[i] - lows[i]) > min_spike_size):
            spikes.append({
                'idx': i,
                'ts': timestamps[i],
                'open': opens[i],
                'high': highs[i],
                'low': lows[i],
                'close': closes[i],
                'volume': volumes[i],
                'spike_pts': closes[i] - opens[i]
            })

    st.markdown(f"**Spikes found:** {len(spikes)}")

    if len(spikes) < 3:
        st.warning("Too few spikes for meaningful analysis")
        st.stop()

    # ── 5-Minute Outcome Analysis ────────────────────────────────────

    results_5min = {'A': 0, 'B': 0, 'C': 0, 'D': 0}

    for s in spikes:
        idx = s['idx']
        if idx + 20 >= len(rows):
            continue
        spike_up = s['close'] - s['open']
        if spike_up <= 0:
            continue

        pre_spike = s['open']
        window = closes[idx+1:idx+21]
        min_5 = min(window)
        final_5 = window[-1]

        fully_consumed = min_5 <= pre_spike

        if fully_consumed and final_5 > s['close']:
            results_5min['C'] += 1
        elif fully_consumed and final_5 <= pre_spike:
            results_5min['A'] += 1
        elif not fully_consumed and final_5 >= s['close']:
            results_5min['D'] += 1
        else:
            results_5min['B'] += 1

    total_5min = sum(results_5min.values())

    # ── Display Results ──────────────────────────────────────────────

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Sellers Win (A)", f"{results_5min['A']}/{total_5min}")
    with col2:
        st.metric("Mixed (B)", f"{results_5min['B']}/{total_5min}")
    with col3:
        st.metric("V-Bottom (C)", f"{results_5min['C']}/{total_5min}")
    with col4:
        st.metric("Buyers Win (D)", f"{results_5min['D']}/{total_5min}")

    # ── Outcome Chart ────────────────────────────────────────────────

    outcomes_desc = {
        'A': 'Consumed → kept selling BELOW pre-spike',
        'B': 'Partly consumed → held ABOVE pre-spike',
        'C': 'Consumed → recovered ABOVE spike close',
        'D': 'NOT consumed → price went HIGHER'
    }

    fig = go.Figure(data=[
        go.Bar(
            x=list(outcomes_desc.keys()),
            y=list(results_5min.values()),
            marker_color=['#ef5350', '#d29922', '#26a69a', '#58a6ff'],
            text=[f"{v}/{total_5min}" for v in results_5min.values()],
            textposition='auto',
        )
    ])

    fig.update_layout(
        title="Spike Outcomes (5-min)",
        xaxis_title="Outcome",
        yaxis_title="Count",
        height=400,
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
    )

    st.plotly_chart(fig, width='stretch')

    # ── Key Ratio ────────────────────────────────────────────────────

    seller_ratio = 100 * results_5min['A'] // total_5min if total_5min else 0
    buyer_ratio = 100 * results_5min['D'] // total_5min if total_5min else 0

    st.subheader("🦝 Raccoon Bottom Line")

    if buyer_ratio > 0 and seller_ratio > 0:
        ratio = seller_ratio / buyer_ratio
        st.markdown(f"**Sellers are {ratio:.1f}x more likely to destroy the spike than buyers are to hold it.**")

    if seller_ratio > 50:
        st.warning("⚠️ This session is **SELLER DOMINATED** — buying spikes is a losing game.")
    elif buyer_ratio > 40:
        st.success("✅ This session is **BUYER DOMINATED** — buying spikes has a real edge.")
    else:
        st.info("🔄 Mixed session — neither side has strong control.")

except Exception as e:
    st.error(f"Error loading spike data: {e}")
st.info("Make sure historicaldata.duckdb has 15-sec bars for the selected instrument.")

# ── Footer ───────────────────────────────────────────────────────────

st.markdown("---")
st.markdown(
    "💡 **Note:** This page is a work in progress. "
    "The standalone `spike_analyzer.py` has more detailed output."
)
