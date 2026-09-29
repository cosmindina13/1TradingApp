"""
Time Region Analysis — Streamlit Page
=====================================
Interactive web dashboard for analyzing price direction across time-based regions.

Features:
    - Select instrument and timeframe
    - Define custom time regions (07:00-08:00, 12:00-13:00, etc.)
    - View candlestick charts per region
    - Compare regions side-by-side
    - Daily breakdown analysis
    - Export analysis results
"""
import sys
from pathlib import Path
import duckdb
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

# Add project src to path for imports
# pages/1_Time_Region_Analysis.py → src/pages/ → src/ → TradingTools/
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_DIR / "src"))

from time_region_analysis import (
    get_data, analyze_time_region, analyze_time_regions,
    compare_regions, DEFAULT_REGIONS, get_region_metrics
)
from components.nav import render_top_nav

# ── Page Config ──────────────────────────────────────────────────────

st.set_page_config(
    page_title="TradingTools - Time Region Analysis",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Sidebar ──────────────────────────────────────────────────────────

# Data source info
st.sidebar.info(
    "Data source: `data/historicaldata.duckdb`\n\n"
    "Market data is imported via the ETL pipeline."
)

st.sidebar.markdown("---")

# Instrument and timeframe selection
st.sidebar.subheader("📂 Data Selection")

# Get available instruments from DuckDB
DB_PATH = PROJECT_DIR / "data" / "historicaldata.duckdb"

# Map timeframe to DuckDB table name
TIMEFRAME_TABLE_MAP = {
    '1sec': 'bars_1sec',
    '5sec': 'bars_5sec',
    '15sec': 'bars_15sec',
    '1min': 'bars_1min',
}

try:
    conn = duckdb.connect(str(DB_PATH))
    instruments = conn.execute(
        "SELECT DISTINCT instrument FROM bars_1min ORDER BY instrument"
    ).fetchdf()['instrument'].tolist()
    conn.close()
except Exception:
    instruments = ['CL', 'NQ', 'ES']

instrument = st.sidebar.selectbox("Instrument", instruments, index=0 if 'CL' in instruments else 0)

# Timeframe selection — query available timeframes from table names
try:
    conn = duckdb.connect(str(DB_PATH))
    tables = conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_name LIKE 'bars_%'"
    ).fetchdf()['table_name'].tolist()
    timeframes = [t.replace('bars_', '') for t in tables]
    conn.close()
except Exception:
    timeframes = ['1min', '15sec']

timeframe = st.sidebar.selectbox("Timeframe", timeframes, index=0 if '1min' in timeframes else 0)

# Time filter
st.sidebar.subheader("📅 Time Filter")
time_filter = st.sidebar.selectbox(
    "Time Range",
    options=["All", "1 day", "7 days", "14 days", "30 days"],
    index=2
)

start_date = None
end_date = None

if time_filter != "All":
    try:
        conn = duckdb.connect(str(DB_PATH))
        table_name = TIMEFRAME_TABLE_MAP.get(timeframe, f'bars_{timeframe}')
        date_range = conn.execute(
            f"SELECT MIN(bucket) as min_d, MAX(bucket) as max_d FROM {table_name} WHERE instrument=?",
            [instrument]
        ).fetchone()
        conn.close()

        if date_range and date_range[0] and date_range[1]:
            max_date = pd.to_datetime(date_range[1]).date()
            days_map = {"1 day": 1, "7 days": 7, "14 days": 14, "30 days": 30}
            from datetime import timedelta
            start_date = (max_date - timedelta(days=days_map[time_filter])).strftime('%Y-%m-%d')
            end_date = max_date.strftime('%Y-%m-%d')
    except Exception:
        st.sidebar.warning("Could not determine date range from database")

# Time regions
st.sidebar.subheader("⏰ Time Regions")
use_custom_regions = st.sidebar.checkbox("Custom regions", value=False)

if use_custom_regions:
    region_input = st.sidebar.text_area(
        "Regions (HH:MM-HH:MM Name)",
        value="07:00-08:00 Morning Open\n12:00-13:00 Lunch\n13:30-14:30 Afternoon",
        height=150
    )

    regions = []
    for line in region_input.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        parts = line.split(' ', 1)
        time_part = parts[0]
        name = parts[1] if len(parts) > 1 else None
        try:
            start, end = time_part.split('-')
            regions.append((start, end, name))
        except ValueError:
            st.sidebar.warning(f"Invalid region format: {line}")
else:
    regions = DEFAULT_REGIONS

st.sidebar.markdown("---")

# ── Main Content ─────────────────────────────────────────────────────

render_top_nav("time_region")

st.title("📊 TradingTools - Time Region Analysis")
st.markdown(f"**Instrument:** `{instrument}` | **Timeframe:** `{timeframe}`")

if start_date and end_date:
    st.markdown(f"**Date Range:** `{start_date}` to `{end_date}`")

# ── Analysis ─────────────────────────────────────────────────────────

with st.spinner("Analyzing time regions..."):
    results = analyze_time_regions(instrument, timeframe, regions, start_date, end_date)

# ── Summary Comparison ────────────────────────────────────────────────

st.header("📈 Region Comparison")

summary_df = compare_regions(results)

st.dataframe(
    summary_df,
    width='stretch',
    column_config={
        "Return %": st.column_config.NumberColumn("Return %", format="%.2f"),
        "Win Rate %": st.column_config.NumberColumn("Win Rate %", format="%.1f"),
        "Volatility %": st.column_config.NumberColumn("Volatility %", format="%.2f"),
        "Avg Price": st.column_config.NumberColumn("Avg Price", format="%.2f"),
    }
)

# ── Detailed Analysis ────────────────────────────────────────────────

st.header("Detailed Region Analysis")

for r in results:
    with st.expander(f"**{r['region_name']}** ({r['start_time']} - {r['end_time']}) - "
                     f"{r['price_direction']} | Return: {r['total_return']}%"):

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Return", f"{r['total_return']}%")
        with col2:
            st.metric("Win Rate", f"{r['win_rate']}%")
        with col3:
            st.metric("Volatility", f"{r['volatility']}%")
        with col4:
            st.metric("Total Volume", f"{r['total_volume']:,}")

        # Candlestick chart for this region
        df = get_data(instrument, timeframe, r['start_time'], r['end_time'], start_date, end_date)

        if not df.empty:
            fig = go.Figure(data=[go.Candlestick(
                x=df['bucket'],
                open=df['open'],
                high=df['high'],
                low=df['low'],
                close=df['close'],
                name='Price',
                increasing_line_color='#26a69a',
                decreasing_line_color='#ef5350',
            )])

            fig.update_layout(
                title=f"{r['region_name']} - {instrument} ({r['start_time']}-{r['end_time']})",
                xaxis_title="Time",
                yaxis_title="Price",
                xaxis_rangeslider_visible=False,
                height=400,
                template='plotly_dark',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
            )

            st.plotly_chart(fig, width='stretch')

        # Daily breakdown
        if r['daily_metrics']:
            st.subheader("Daily Breakdown")
            daily_df = pd.DataFrame(r['daily_metrics'])

            fig_daily = go.Figure(data=[
                go.Bar(
                    x=daily_df['date'],
                    y=daily_df['return_pct'],
                    marker_color=['#26a69a' if v > 0 else '#ef5350' if v < 0 else '#888888'
                                  for v in daily_df['return_pct']],
                    name='Daily Return %',
                )
            ])

            fig_daily.update_layout(
                title="Daily Returns",
                xaxis_title="Date",
                yaxis_title="Return %",
                height=300,
                template='plotly_dark',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
            )

            st.plotly_chart(fig_daily, width='stretch')

            st.dataframe(
                daily_df[['date', 'start_price', 'end_price', 'return_pct', 'direction',
                          'high', 'low', 'volume']],
                width='stretch',
                column_config={
                    "return_pct": st.column_config.NumberColumn("Return %", format="%.2f"),
                    "start_price": st.column_config.NumberColumn("Start", format="%.2f"),
                    "end_price": st.column_config.NumberColumn("End", format="%.2f"),
                    "high": st.column_config.NumberColumn("High", format="%.2f"),
                    "low": st.column_config.NumberColumn("Low", format="%.2f"),
                }
            )

# ── Export ───────────────────────────────────────────────────────────

st.header("📥 Export Analysis")

if st.button("Export Summary to CSV"):
    csv = summary_df.to_csv(index=False)
    st.download_button(
        label="Download CSV",
        data=csv,
        file_name=f"{instrument}_{timeframe}_region_analysis.csv",
        mime="text/csv",
    )

# ── Footer ───────────────────────────────────────────────────────────

st.markdown("---")
st.markdown(
    "💡 **Tip:** Use the sidebar to select instrument, timeframe, and custom time regions. "
    "Each region shows price direction, win rate, and volatility metrics."
)
