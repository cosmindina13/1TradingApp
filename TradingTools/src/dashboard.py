"""
TradingTools — Multi-Page Streamlit Dashboard
==============================================
Main entry point for the unified trading analysis dashboard.

Pages:
  1. 📊 Time Region Analysis — Analyze price direction by time-of-day regions
  2. 📈 Performance Report — Trade performance metrics from perf.db
  3. ⚡ Spike Analysis — Analyze price spikes in 15-sec bars

Usage:
  streamlit run src/dashboard.py

The pages are auto-discovered from src/pages/.
"""
import sys
from pathlib import Path
import streamlit as st

# Add project src to path
PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR / "src"))

from components.nav import render_top_nav
from components.session_timeline import render_session_timeline

st.set_page_config(
    page_title="TradingTools",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Main Content ─────────────────────────────────────────────────────

render_top_nav("home")

# ── Market Session Timeline ────────────────────────────────────────────

render_session_timeline()
