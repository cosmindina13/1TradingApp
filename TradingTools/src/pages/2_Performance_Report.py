"""
Performance Report — Streamlit Page
====================================
Displays trade performance metrics from perf.db.

This page uses the session display components from etl.trades_report:
  - session_queries: load_sessions, load_session_trades, aggregations
  - session_display: render_session_table, render_trade_details, etc.

Data source: data/perf.db
"""
import sys
from pathlib import Path
import streamlit as st

# Add project paths
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_DIR))

# Import from etl.trades_report
from etl.trades_report.session_queries import load_sessions, load_session_trades, load_session_full
from etl.trades_report.session_display import (
    render_session_table,
    render_trade_details,
    render_grade_distribution,
    render_rule_violation_summary,
    render_pattern_summary,
    render_exit_type_distribution,
    render_session_comparison,
    render_session_header,
    render_session_summary,
    render_full_session_view,
)

# Import shared components (generic, reusable across pages)
from components.filters import time_filter_widget, instrument_filter_widget, apply_time_filter, apply_instrument_filter
from components.charts import equity_curve_chart, time_bucket_chart
from components.metrics import (
    summary_cards, tier1_cards, risk_adjusted_cards, direction_breakdown,
    trading_rules_cards, hourly_pnl_heatmap, last_hour_pnl_cards,
    scatter_plots, profit_per_bar_held, lunch_hour_pnl_cards,
    session_comparison_table
)
from components.tier2 import show_tier2_metrics
from components.nav import render_top_nav

PERF_DB = PROJECT_DIR / "data" / "perf.db"

st.set_page_config(
    page_title="TradingTools - Performance Report",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ── Sidebar ──────────────────────────────────────────────────────────

st.sidebar.info(
    "Data source: `data/perf.db`\n\n"
    "Import sessions with:\n"
    "`python import_session.py \"07-23 NQ\"`"
)
st.sidebar.markdown("---")

st.sidebar.subheader("📅 Time Filter")
time_filter = time_filter_widget()

st.sidebar.subheader("📂 Instrument Filter")
instrument_filter = instrument_filter_widget()


# ── Main Content ─────────────────────────────────────────────────────

render_top_nav("performance")

st.title("📈 Performance Report")

# Check if perf.db exists
if not PERF_DB.exists():
    st.warning(f"perf.db not found at {PERF_DB}")
    st.info("Run `python create_perf_db.py` and `python import_session.py` first.")
    st.stop()

# Query sessions (cached)
sessions = load_sessions(str(PERF_DB), instrument_filter)

if sessions.empty:
    st.info("No sessions found in perf.db. Import a session first.")
    st.stop()

# Apply filters (using shared component functions)
sessions = apply_time_filter(sessions, time_filter)
sessions = apply_instrument_filter(sessions, instrument_filter)

st.markdown(f"**Sessions found:** {len(sessions)}")

# ── Summary Cards ────────────────────────────────────────────────────

summary_cards(sessions)

# ── Tier 1 Metrics Cards ─────────────────────────────────────────────

st.markdown("---")
st.subheader("📊 Tier 1 Risk & Quality Metrics")

tier1_cards(sessions)

# ── Session Table ────────────────────────────────────────────────────

st.header("📋 Sessions")

selected_session = render_session_table(sessions)

# ── Trade Details per Session ────────────────────────────────────────

st.header("📋 Trade Details")

if selected_session:
    # Load trades from trades table (not trades_json)
    trades = load_session_trades(str(PERF_DB), selected_session)
    render_trade_details(trades, selected_session)
else:
    st.info("Select a session from the table above to view trade details.")

# ── Equity Curve ─────────────────────────────────────────────────────

st.header("📈 Equity Curve")

if len(sessions) > 0:
    sessions_sorted = sessions.sort_values('session_date')
    fig = equity_curve_chart(sessions_sorted)
    st.plotly_chart(fig, width='stretch')

# ── P&L by Time Bucket ───────────────────────────────────────────────

st.header("⏰ P&L by 30-Min Time Bucket")

fig_bucket, bucket_df = time_bucket_chart(sessions)
if fig_bucket:
    st.plotly_chart(fig_bucket, width='stretch')
    st.dataframe(bucket_df, width='stretch',
                 column_config={
                     "pnl": st.column_config.NumberColumn("P&L", format="%.2f"),
                     "count": st.column_config.NumberColumn("Trades", format="%d"),
                 })
else:
    st.info("No time bucket data available. Import sessions with `import_session.py` to see P&L by time of day.")

# ── Direction Breakdown ──────────────────────────────────────────────

direction_breakdown(sessions)

# ── Trading Rules ────────────────────────────────────────────────────

trading_rules_cards(sessions)

# ── Tier 2 Metrics ───────────────────────────────────────────────────

st.markdown("---")
show_tier2_metrics(sessions)

# ── Session Comparison Table ─────────────────────────────────────────

st.markdown("---")
st.subheader("📊 Session Comparison Table")

render_session_comparison(sessions)

# ── Scatter Plots (ETD vs P&L, MAE vs P&L) ───────────────────────────

st.markdown("---")
st.subheader("🔍 Scatter Plots (ETD vs P&L, MAE vs P&L)")

scatter_plots(sessions)

# ── Profit per Bar Held ──────────────────────────────────────────────

st.markdown("---")
st.subheader("📊 Profit per Bar Held")

profit_per_bar_held(sessions)

# ── Lunch Hour P&L ────────────────────────────────────────────────────

st.markdown("---")
st.subheader("🍽️ Lunch Hour P&L (12:00-13:00)")

lunch_hour_pnl_cards(sessions)

# ── Hourly P&L Heatmap ────────────────────────────────────────────────

st.markdown("---")
st.subheader("🕐 Hourly P&L Heatmap")

hourly_pnl_heatmap(sessions)

# ── Last Hour P&L ────────────────────────────────────────────────────

st.markdown("---")
st.subheader("⏳ Last Hour P&L")

last_hour_pnl_cards(sessions)

# ── Risk-Adjusted Return Metrics ─────────────────────────────────────

st.markdown("---")
st.subheader("📊 Risk-Adjusted Return Metrics")

risk_adjusted_cards(sessions)

# ── Footer ───────────────────────────────────────────────────────────

st.markdown("---")
st.markdown(
    "💡 **Note:** This page reads from `perf.db` using cached queries. "
    "Run `python create_perf_db.py` and `python import_session.py` to populate data."
)