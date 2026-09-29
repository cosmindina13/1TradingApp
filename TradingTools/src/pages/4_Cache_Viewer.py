"""
Cache Viewer — Streamlit Page
=============================
Auto-discovers JSON files in miniend/ cache subdirectories,
displays them with metadata, and renders results via the generic renderer.

Features:
    - Auto-discover JSON files in miniend/{zone}/
    - Display as a list with metadata (query type, params, timestamp)
    - Click to view full result (table + charts)
    - Auto-refresh every 5 seconds (detects new files from AI queries)
    - Polls pending_query.json for real-time AI→UI communication
"""
import sys
import os
import json
from pathlib import Path
from datetime import datetime

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Add project src to path
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_DIR / "src"))
sys.path.insert(0, str(PROJECT_DIR))

from components.nav import render_top_nav
from generic_renderer import render_json_result

MINIEND_DIR = PROJECT_DIR / "miniend"
PENDING_QUERY_PATH = MINIEND_DIR / "pending_query.json"

# ── Page Config ──────────────────────────────────────────────────────

st.set_page_config(
    page_title="TradingTools - Cache Viewer",
    page_icon="💾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Utils ────────────────────────────────────────────────────────────

def discover_cache_files():
    """Find all JSON files in miniend/ subdirectories (excluding experiments/)."""
    cache_files = []
    for zone_dir in MINIEND_DIR.iterdir():
        if not zone_dir.is_dir():
            continue
        if zone_dir.name in ('experiments', '__pycache__'):
            continue
        for json_file in zone_dir.glob('*.json'):
            try:
                with open(json_file, 'r') as f:
                    data = json.load(f)
                # Get file stats
                stat = json_file.stat()
                cache_files.append({
                    'path': str(json_file.relative_to(PROJECT_DIR)),
                    'zone': zone_dir.name,
                    'filename': json_file.name,
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'data': data,
                })
            except Exception as e:
                st.warning(f"Could not read {json_file}: {e}")
    return cache_files

def read_pending_query():
    """Read pending_query.json for AI→UI communication."""
    if PENDING_QUERY_PATH.exists():
        try:
            with open(PENDING_QUERY_PATH, 'r') as f:
                return json.load(f)
        except Exception:
            return None
    return None

def render_table(data, title="Results"):
    """Render a list of dicts as a Streamlit table with smart formatting."""
    if not data:
        st.info("No data to display.")
        return

    if isinstance(data, list):
        df = pd.DataFrame(data)
    elif isinstance(data, dict):
        df = pd.DataFrame([data])
    else:
        st.write(data)
        return

    if df.empty:
        st.info("Empty result set.")
        return

    # Auto-detect column types for formatting
    column_config = {}
    for col in df.columns:
        if col in ('total_pnl', 'avg_pnl', 'pnl', 'start_price', 'end_price', 'high', 'low'):
            column_config[col] = st.column_config.NumberColumn(col, format="%.2f")
        elif col in ('win_rate', 'return_pct', 'volatility', 'profit_factor'):
            column_config[col] = st.column_config.NumberColumn(col, format="%.1f")
        elif col in ('trade_count', 'trades', 'total_trades'):
            column_config[col] = st.column_config.NumberColumn(col)

    st.dataframe(df, width='stretch', column_config=column_config or None)

def render_chart(data, query_type):
    """Render a simple chart based on query type."""
    if not isinstance(data, list) or len(data) == 0:
        return

    df = pd.DataFrame(data)

    if query_type == 'session_metrics' and 'total_pnl' in df.columns:
        fig = px.bar(df, x='session_name', y='total_pnl', title='P&L by Session',
                     color='total_pnl', color_continuous_scale='RdYlGn')
        fig.update_layout(template='plotly_dark', height=400)
        st.plotly_chart(fig, width='stretch')

    elif query_type == 'perf_time_region' and 'total_pnl' in df.columns:
        fig = px.bar(df, x='region_name', y='total_pnl', title='P&L by Time Region',
                     color='total_pnl', color_continuous_scale='RdYlGn')
        fig.update_layout(template='plotly_dark', height=400)
        st.plotly_chart(fig, width='stretch')

    elif query_type == 'trade_time_distribution' and 'pnl' in df.columns:
        fig = px.bar(df, x='hour', y='pnl', title='P&L by Entry Hour',
                     color='pnl', color_continuous_scale='RdYlGn')
        fig.update_layout(template='plotly_dark', height=400)
        st.plotly_chart(fig, width='stretch')

# ── Main ─────────────────────────────────────────────────────────────

render_top_nav("cache")

st.title("💾 Cache Viewer")
st.markdown(f"**Miniend directory:** `{MINIEND_DIR}`")

# ── Pending Query Detection ───────────────────────────────────────────

pending = read_pending_query()
if pending and pending.get('status') == 'pending':
    st.info(
        f"📡 **New query detected from AI:** `{pending.get('query')}` "
        f"at {pending.get('timestamp')}"
    )
    with st.expander("Query details", expanded=True):
        st.json(pending)

# ── Cache File Discovery ──────────────────────────────────────────────

st.sidebar.subheader("🔍 Filters")

cache_files = discover_cache_files()

# Filter by zone
zones = list(set(f['zone'] for f in cache_files))
selected_zone = st.sidebar.selectbox("Zone", ['All'] + zones)
if selected_zone != 'All':
    cache_files = [f for f in cache_files if f['zone'] == selected_zone]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Found:** {len(cache_files)} cache files")

# ── Display Cache Files ──────────────────────────────────────────────

if not cache_files:
    st.info("No cache files found. Run a query with `python miniend/_run_query.py <command>`")
else:
    st.subheader("📂 Cached Results")

    for cf in cache_files:
        with st.expander(f"**{cf['zone']} / {cf['filename']}** — {cf['modified']}"):
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.markdown(f"**Zone:** `{cf['zone']}`")
            with col2:
                st.markdown(f"**Size:** {cf['size']:,} bytes")
            with col3:
                st.markdown(f"**Modified:** {cf['modified']}")

            # Render the data using the generic renderer
            # Reconstruct the full path for the renderer
            full_path = PROJECT_DIR / cf['path']
            render_json_result(full_path)

# ── Footer ───────────────────────────────────────────────────────────

st.markdown("---")
st.markdown(
    "💡 **Tip:** Run queries from the terminal: "
    "`python miniend/_run_query.py session_metrics`"
)

# ── Auto-refresh ─────────────────────────────────────────────────────
# Auto-refresh removed — page is static until manually reloaded (F5/Ctrl+R).
# This prevents DOM thrashing and the data-stale dimming effect.
