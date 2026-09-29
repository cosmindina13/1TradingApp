"""
Reusable Plotly chart builders for Streamlit pages.

Usage:
    from components.charts import equity_curve_chart, time_bucket_chart

    fig = equity_curve_chart(sessions_sorted)
    st.plotly_chart(fig, width='stretch')
"""
import plotly.graph_objects as go
import pandas as pd
import json


def _dark_layout(title, xaxis_title, yaxis_title, height=400):
    """Base dark theme layout for all charts."""
    return dict(
        title=title,
        xaxis_title=xaxis_title,
        yaxis_title=yaxis_title,
        height=height,
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
    )


def equity_curve_chart(sessions_sorted, value_col='total_pnl', date_col='session_date'):
    """
    Build a cumulative P&L equity curve chart.
    Pass a DataFrame sorted by date.
    """
    cum_pnl = sessions_sorted[value_col].cumsum()

    fig = go.Figure(data=[
        go.Scatter(
            x=sessions_sorted[date_col],
            y=cum_pnl,
            mode='lines+markers',
            line=dict(color='#26a69a', width=2),
            marker=dict(size=8),
            name='Cumulative P&L',
        )
    ])

    fig.update_layout(**_dark_layout(
        "Cumulative P&L Over Time",
        "Session Date",
        "Cumulative P&L ($)",
    ))
    return fig


def time_bucket_chart(sessions_df, bucket_col='pnl_by_time_bucket'):
    """
    Aggregate P&L by 30-min time bucket across sessions and build a bar chart.
    Returns (fig, bucket_df) or (None, None) if no data.
    """
    all_buckets = {}
    for _, row in sessions_df.iterrows():
        if pd.isna(row.get(bucket_col)):
            continue
        try:
            bucket_data = json.loads(row[bucket_col])
            for b in bucket_data:
                key = b['bucket']
                if key not in all_buckets:
                    all_buckets[key] = {'pnl': 0, 'count': 0}
                all_buckets[key]['pnl'] += b['pnl']
                all_buckets[key]['count'] += b['count']
        except (json.JSONDecodeError, TypeError):
            pass

    if not all_buckets:
        return None, None

    bucket_df = pd.DataFrame([
        {'bucket': k, 'pnl': v['pnl'], 'count': v['count']}
        for k, v in sorted(all_buckets.items())
    ])

    fig = go.Figure(data=[
        go.Bar(
            x=bucket_df['bucket'],
            y=bucket_df['pnl'],
            marker_color=['#26a69a' if v > 0 else '#ef5350' for v in bucket_df['pnl']],
            text=[f"{v:.0f}" for v in bucket_df['pnl']],
            textposition='auto',
        )
    ])

    fig.update_layout(**_dark_layout(
        "P&L by Time of Day (30-min buckets)",
        "Time Bucket",
        "P&L ($)",
    ))
    return fig, bucket_df
