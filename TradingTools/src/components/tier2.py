"""
Tier 2 Metrics Components for Streamlit
=======================================
Reusable Streamlit components for displaying Tier 2 metrics.
"""
import json
import plotly.graph_objects as go
import streamlit as st


def show_exit_type_distribution(metrics):
    """Display exit type distribution as a pie chart."""
    exit_dist = json.loads(metrics.get('exit_type_dist') or '[]')
    if not exit_dist:
        st.info("No exit type data available")
        return

    labels = [e['type'] for e in exit_dist]
    values = [e['count'] for e in exit_dist]
    colors = ['#26a69a', '#ef5350', '#d29922']

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker_colors=colors[:len(labels)],
        textinfo='label+percent+value',
    )])
    fig.update_layout(
        title="Exit Type Distribution",
        height=400,
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
    )
    st.plotly_chart(fig, width='stretch')


def show_pnl_histogram(metrics):
    """Display P&L distribution as a histogram."""
    hist = json.loads(metrics.get('pnl_histogram') or '[]')
    if not hist:
        st.info("No P&L histogram data available")
        return

    buckets = [h['bucket'] for h in hist]
    counts = [h['count'] for h in hist]

    fig = go.Figure(data=[go.Bar(
        x=buckets,
        y=counts,
        marker_color='#58a6ff',
        text=counts,
        textposition='auto',
    )])
    fig.update_layout(
        title="P&L Distribution Histogram",
        xaxis_title="P&L Bucket ($)",
        yaxis_title="Trade Count",
        height=400,
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
    )
    st.plotly_chart(fig, width='stretch')


def show_first_hour_pnl(metrics):
    """Display first hour P&L as metric cards."""
    first_hour_pnl = metrics.get('first_hour_pnl', 0)
    first_hour_trades = metrics.get('first_hour_trades', 0)

    col1, col2 = st.columns(2)
    with col1:
        st.metric("First Hour P&L", f"${first_hour_pnl:+.2f}")
    with col2:
        st.metric("First Hour Trades", str(first_hour_trades))


def show_revenge_trades(metrics):
    """Display revenge trade detection results."""
    revenge_count = metrics.get('revenge_trades_count', 0)
    revenge_pnl = metrics.get('revenge_trades_pnl', 0)

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Revenge Trades", str(revenge_count))
    with col2:
        st.metric("Revenge Trade P&L", f"${revenge_pnl:+.2f}")

    if revenge_count > 0:
        st.warning(f"⚠️ {revenge_count} revenge trades detected (${revenge_pnl:+.2f}). Consider reviewing your trading discipline.")


def show_tier2_metrics(metrics):
    """Display all Tier 2 metrics in a Streamlit section.

    Args:
        metrics: Either a dict of metrics for a single session,
                 or a pandas DataFrame of multiple sessions.
    """
    import pandas as pd

    if isinstance(metrics, pd.DataFrame):
        if metrics.empty:
            st.info("No data available")
            return
        metrics = metrics.iloc[0].to_dict()

    st.subheader("📊 Tier 2 Metrics")

    tab1, tab2, tab3, tab4 = st.tabs(["Exit Types", "P&L Histogram", "First Hour", "Revenge Trades"])

    with tab1:
        show_exit_type_distribution(metrics)

    with tab2:
        show_pnl_histogram(metrics)

    with tab3:
        show_first_hour_pnl(metrics)

    with tab4:
        show_revenge_trades(metrics)
