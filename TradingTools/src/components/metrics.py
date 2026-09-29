"""
Reusable metric card renderers for Streamlit pages.

Usage:
    from components.metrics import summary_cards, tier1_cards, direction_breakdown

    summary_cards(sessions)
    tier1_cards(sessions)
    direction_breakdown(sessions)
"""
import streamlit as st
import pandas as pd
import json
from datetime import datetime, timedelta
import plotly.graph_objects as go


def summary_cards(sessions):
    """Render the 4 summary metric cards (Total P&L, Win Rate, Winning Sessions, Profit Factor)."""
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_pnl = sessions['total_pnl'].sum()
        st.metric("Total P&L", f"${total_pnl:,.2f}",
                  f"{total_pnl/sessions['total_pnl'].fillna(0).abs().sum()*100:.1f}%" if sessions['total_pnl'].fillna(0).abs().sum() > 0 else "")
    with col2:
        avg_wr = sessions['win_rate'].fillna(0).mean()
        st.metric("Avg Win Rate", f"{avg_wr:.1f}%")
    with col3:
        winning = len(sessions[sessions['total_pnl'] > 0])
        st.metric("Winning Sessions", f"{winning}/{len(sessions)}")
    with col4:
        avg_pf = sessions['profit_factor'].replace(999, float('inf')).mean()
        st.metric("Avg Profit Factor", f"{avg_pf:.2f}")


def tier1_cards(sessions):
    """Render the Tier 1 risk & quality metric cards."""
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        avg_sharpe = sessions['sharpe_ratio'].fillna(0).mean()
        st.metric("Avg Sharpe Ratio", f"{avg_sharpe:.2f}")
    with col2:
        avg_expectancy = sessions['expectancy_dollar'].fillna(0).mean()
        st.metric("Avg Expectancy ($)", f"${avg_expectancy:.2f}")
    with col3:
        avg_win_streak = sessions['max_win_streak'].fillna(0).mean()
        st.metric("Avg Max Win Streak", f"{avg_win_streak:.1f}")
    with col4:
        avg_loss_streak = sessions['max_loss_streak'].fillna(0).mean()
        st.metric("Avg Max Loss Streak", f"{avg_loss_streak:.1f}")


def risk_adjusted_cards(sessions):
    """Render Calmar Ratio and Recovery Factor cards (Tier 3 — nice to have).

    Reads from database columns (calmar_ratio, recovery_factor) if available,
    otherwise falls back to on-the-fly calculation from total_pnl / max_drawdown.
    """
    col1, col2 = st.columns(2)
    with col1:
        if 'calmar_ratio' in sessions.columns:
            calmar = sessions['calmar_ratio'].mean()
            st.metric("Calmar Ratio", f"{calmar:.2f}" if pd.notna(calmar) else "N/A",
                      "total_pnl / max_drawdown")
        else:
            # Fallback: calculate on-the-fly
            safe_dd = sessions['max_drawdown'].replace(0, float('nan'))
            calmar = (sessions['total_pnl'] / safe_dd.abs()).mean()
            st.metric("Calmar Ratio", f"{calmar:.2f}" if pd.notna(calmar) else "N/A",
                      "total_pnl / max_drawdown (calculated)")
    with col2:
        if 'recovery_factor' in sessions.columns:
            recovery = sessions['recovery_factor'].mean()
            st.metric("Recovery Factor", f"{recovery:.2f}" if pd.notna(recovery) else "N/A",
                      "total return / max_drawdown")
        else:
            # Fallback: calculate on-the-fly
            safe_dd = sessions['max_drawdown'].replace(0, float('nan'))
            recovery = (sessions['total_pnl'] / safe_dd.abs()).mean()
            st.metric("Recovery Factor", f"{recovery:.2f}" if pd.notna(recovery) else "N/A",
                      "total return / max_drawdown (calculated)")


def direction_breakdown(sessions):
    """Render the Long vs Short direction breakdown."""
    st.header("🔀 Direction Breakdown (Long vs Short)")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Long**")
        st.metric("Count", f"{int(sessions['long_count'].sum())}")
        st.metric("P&L", f"${sessions['long_pnl'].sum():,.2f}")
        st.metric("Win Rate", f"{sessions['long_wr'].mean():.1f}%")
        st.metric("Avg Win", f"${sessions['long_avg_win'].mean():,.2f}")
        st.metric("Avg Loss", f"${sessions['long_avg_loss'].mean():,.2f}")
        st.metric("Profit Factor", f"{sessions['long_profit_factor'].replace(999, float('inf')).mean():.2f}")
    with col2:
        st.markdown("**Short**")
        st.metric("Count", f"{int(sessions['short_count'].sum())}")
        st.metric("P&L", f"${sessions['short_pnl'].sum():,.2f}")
        st.metric("Win Rate", f"{sessions['short_wr'].mean():.1f}%")
        st.metric("Avg Win", f"${sessions['short_avg_win'].mean():,.2f}")
        st.metric("Avg Loss", f"${sessions['short_avg_loss'].mean():,.2f}")
        st.metric("Profit Factor", f"{sessions['short_profit_factor'].replace(999, float('inf')).mean():.2f}")


def trading_rules_cards(sessions):
    """Render the Trading Rules & Mistakes cards."""
    st.header("⚠️ Trading Rules & Mistakes")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_revenge = sessions['revenge_clusters'].sum()
        total_revenge_loss = sessions['revenge_cluster_loss'].sum()
        st.metric("Revenge Clusters", f"{total_revenge}", f"${total_revenge_loss:+,.2f}")
    with col2:
        total_mae_blowout = sessions['mae_blowout_count'].sum()
        total_mae_cost = sessions['mae_blowout_cost'].sum()
        st.metric("MAE Blowouts", f"{total_mae_blowout}", f"${total_mae_cost:+,.2f}")
    with col3:
        total_fast = sessions['fast_trades_30s'].sum()
        total_fast_pnl = sessions['fast_trades_pnl'].sum()
        st.metric("Fast Trades (<30s)", f"{total_fast}", f"${total_fast_pnl:+,.2f}")
    with col4:
        total_big_losers = sessions['big_losers_500'].sum()
        st.metric("Big Losers (>$500)", f"{total_big_losers}")


def hourly_pnl_heatmap(sessions):
    """Render an hourly P&L heatmap (day × hour matrix).

    Parses trades_json to extract entry_time and profit per trade,
    then groups by session date and hour of day.
    """
    all_data = []
    for _, row in sessions.iterrows():
        trades_json = row.get('trades_json')
        if not trades_json:
            continue
        try:
            trades = json.loads(trades_json)
        except (json.JSONDecodeError, TypeError):
            continue
        session_date = row.get('session_date', '')
        for t in trades:
            try:
                entry_time = datetime.strptime(t['entry_time'], '%m/%d/%Y %I:%M:%S %p')
                all_data.append({
                    'date': session_date,
                    'hour': entry_time.hour,
                    'pnl': t['profit']
                })
            except Exception:
                pass

    if not all_data:
        st.info("No trade data available for heatmap.")
        return

    df = pd.DataFrame(all_data)
    pivot = df.pivot_table(index='date', columns='hour', values='pnl', aggfunc='sum', fill_value=0)

    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=[f"{h:02d}:00" for h in pivot.columns],
        y=pivot.index,
        colorscale='RdYlGn',
        zmid=0,
        text=pivot.values,
        texttemplate="%{text:.0f}",
        textfont={"size": 10},
        hovertemplate="Date: %{y}<br>Hour: %{x}<br>P&L: %{z:.2f}<extra></extra>"
    ))
    fig.update_layout(
        title="Hourly P&L Heatmap",
        xaxis_title="Hour of Day",
        yaxis_title="Session Date",
        height=400
    )
    st.plotly_chart(fig, width='stretch')


def last_hour_pnl_cards(sessions):
    """Render Last Hour P&L metric cards.

    Parses trades_json to find trades entered in the last 60 minutes
    of each session (based on last exit_time).
    """
    total_last_hour_pnl = 0
    total_last_hour_trades = 0

    for _, row in sessions.iterrows():
        trades_json = row.get('trades_json')
        if not trades_json:
            continue
        try:
            trades = json.loads(trades_json)
        except (json.JSONDecodeError, TypeError):
            continue
        if not trades:
            continue

        try:
            exit_times = [
                datetime.strptime(t['exit_time'], '%m/%d/%Y %I:%M:%S %p')
                for t in trades if t.get('exit_time')
            ]
            if not exit_times:
                continue
            session_end = max(exit_times)
            last_hour_start = session_end - timedelta(hours=1)

            last_hour_trades = [
                t for t in trades
                if t.get('entry_time') and
                datetime.strptime(t['entry_time'], '%m/%d/%Y %I:%M:%S %p') >= last_hour_start
            ]
            total_last_hour_pnl += sum(t['profit'] for t in last_hour_trades)
            total_last_hour_trades += len(last_hour_trades)
        except Exception:
            pass

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Last Hour P&L", f"${total_last_hour_pnl:,.2f}",
                  f"{total_last_hour_trades} trades")
    with col2:
        total_pnl = sessions['total_pnl'].sum()
        pct = (total_last_hour_pnl / total_pnl * 100) if total_pnl != 0 else 0
        st.metric("Last Hour % of Total", f"{pct:.1f}%",
                  "P&L in last 60 min of session")


def _parse_trades_json(sessions):
    """Helper: parse trades_json from a sessions DataFrame into a flat list of trade dicts.

    Each trade dict includes session_date for cross-session analysis.
    Returns a list of dicts with keys: session_date, trade_number, profit, etd, mae, bars, entry_time, exit_time, market_position, exit_name.
    """
    all_trades = []
    for _, row in sessions.iterrows():
        trades_json = row.get('trades_json')
        if not trades_json:
            continue
        try:
            trades = json.loads(trades_json)
        except (json.JSONDecodeError, TypeError):
            continue
        session_date = row.get('session_date', '')
        for t in trades:
            all_trades.append({
                'session_date': session_date,
                'trade_number': t.get('trade_number'),
                'profit': t.get('profit', 0),
                'etd': t.get('etd', 0),
                'mae': t.get('mae', 0),
                'bars': t.get('bars', 0),
                'entry_time': t.get('entry_time', ''),
                'exit_time': t.get('exit_time', ''),
                'market_position': t.get('market_position', ''),
                'exit_name': t.get('exit_name', ''),
            })
    return all_trades


def scatter_plots(sessions):
    """Render scatter plots: ETD vs P&L and MAE vs P&L.

    Parses trades_json to extract etd, mae, and profit per trade,
    then creates two Plotly scatter plots side by side.
    """
    trades = _parse_trades_json(sessions)

    # Filter to trades with valid etd and profit
    etd_data = [t for t in trades if t['etd'] is not None and t['profit'] is not None]
    mae_data = [t for t in trades if t['mae'] is not None and t['profit'] is not None]

    if not etd_data and not mae_data:
        st.info("No trade data available for scatter plots.")
        return

    col1, col2 = st.columns(2)

    with col1:
        if etd_data:
            etds = [t['etd'] for t in etd_data]
            pnls = [t['profit'] for t in etd_data]
            colors = ['#26a69a' if p > 0 else '#ef5350' for p in pnls]

            fig = go.Figure(data=[go.Scatter(
                x=etds,
                y=pnls,
                mode='markers',
                marker=dict(size=8, color=colors, opacity=0.7),
                text=[f"ETD: {e}s<br>P&L: ${p:.2f}" for e, p in zip(etds, pnls)],
                hovertemplate="ETD: %{x}s<br>P&L: %{y:.2f}<extra></extra>",
            )])
            fig.update_layout(
                title="ETD vs P&L",
                xaxis_title="ETD (seconds)",
                yaxis_title="P&L ($)",
                height=400,
                template='plotly_dark',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
            )
            fig.add_hline(y=0, line_dash="dash", line_color="gray")
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("No ETD data available.")

    with col2:
        if mae_data:
            maes = [abs(t['mae']) for t in mae_data]
            pnls = [t['profit'] for t in mae_data]
            colors = ['#26a69a' if p > 0 else '#ef5350' for p in pnls]

            fig = go.Figure(data=[go.Scatter(
                x=maes,
                y=pnls,
                mode='markers',
                marker=dict(size=8, color=colors, opacity=0.7),
                text=[f"MAE: {m:.2f}<br>P&L: ${p:.2f}" for m, p in zip(maes, pnls)],
                hovertemplate="MAE: %{x:.2f}<br>P&L: %{y:.2f}<extra></extra>",
            )])
            fig.update_layout(
                title="MAE vs P&L",
                xaxis_title="MAE (|points|)",
                yaxis_title="P&L ($)",
                height=400,
                template='plotly_dark',
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
            )
            fig.add_hline(y=0, line_dash="dash", line_color="gray")
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("No MAE data available.")


def profit_per_bar_held(sessions):
    """Render profit per bar held analysis.

    Parses trades_json to extract profit and bars per trade,
    calculates profit/bars, and displays as a scatter plot with
    a summary metric card.
    """
    trades = _parse_trades_json(sessions)

    # Filter to trades with valid bars and profit
    valid = [t for t in trades if t['bars'] and t['bars'] > 0 and t['profit'] is not None]

    if not valid:
        st.info("No trade data available for profit-per-bar analysis.")
        return

    # Calculate profit per bar for each trade
    ppb_values = [t['profit'] / t['bars'] for t in valid]
    avg_ppb = sum(ppb_values) / len(ppb_values)

    col1, col2 = st.columns([1, 3])
    with col1:
        st.metric("Avg Profit/Bar", f"${avg_ppb:.2f}",
                  f"{len(valid)} trades")

    with col2:
        bars_list = [t['bars'] for t in valid]
        pnls = [t['profit'] for t in valid]
        colors = ['#26a69a' if p > 0 else '#ef5350' for p in pnls]

        fig = go.Figure(data=[go.Scatter(
            x=bars_list,
            y=pnls,
            mode='markers',
            marker=dict(size=8, color=colors, opacity=0.7),
            text=[f"Bars: {b}<br>P&L: ${p:.2f}<br>P/B: ${p/b:.2f}" for b, p in zip(bars_list, pnls)],
            hovertemplate="Bars: %{x}<br>P&L: %{y:.2f}<extra></extra>",
        )])
        fig.update_layout(
            title="P&L vs Bars Held",
            xaxis_title="Bars Held",
            yaxis_title="P&L ($)",
            height=400,
            template='plotly_dark',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
        )
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig, width='stretch')


def lunch_hour_pnl_cards(sessions):
    """Render Lunch Hour P&L metric cards.

    Parses trades_json to find trades entered during lunch hour
    (12:00-13:00) and shows P&L + trade count + % of total.
    """
    total_lunch_pnl = 0
    total_lunch_trades = 0

    for _, row in sessions.iterrows():
        trades_json = row.get('trades_json')
        if not trades_json:
            continue
        try:
            trades = json.loads(trades_json)
        except (json.JSONDecodeError, TypeError):
            continue
        if not trades:
            continue

        try:
            lunch_trades = []
            for t in trades:
                entry_time = t.get('entry_time')
                if not entry_time:
                    continue
                entry = datetime.strptime(entry_time, '%m/%d/%Y %I:%M:%S %p')
                # Lunch hour: 12:00-13:00
                if entry.hour == 12:
                    lunch_trades.append(t)

            total_lunch_pnl += sum(t['profit'] for t in lunch_trades)
            total_lunch_trades += len(lunch_trades)
        except Exception:
            pass

    total_pnl = sessions['total_pnl'].sum() if 'total_pnl' in sessions.columns else 0
    pct = (total_lunch_pnl / total_pnl * 100) if total_pnl != 0 else 0

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Lunch Hour P&L", f"${total_lunch_pnl:,.2f}",
                  f"{total_lunch_trades} trades")
    with col2:
        st.metric("Lunch Hour % of Total", f"{pct:.1f}%",
                  "12:00-13:00 entry")
    with col3:
        avg_lunch = total_lunch_pnl / total_lunch_trades if total_lunch_trades else 0
        st.metric("Avg Lunch Trade", f"${avg_lunch:.2f}",
                  "P&L per trade")


def session_comparison_table(sessions):
    """Render a session comparison table.

    Shows key metrics side by side for all sessions,
    sorted by total P&L descending.
    """
    if sessions.empty:
        st.info("No sessions to compare.")
        return

    # Select and format columns for comparison
    display_cols = [
        'session_name', 'session_date', 'instrument', 'total_trades',
        'total_pnl', 'win_rate', 'profit_factor', 'max_drawdown',
        'sharpe_ratio', 'calmar_ratio', 'recovery_factor',
    ]
    available_cols = [c for c in display_cols if c in sessions.columns]

    display_df = sessions[available_cols].copy()

    # Sort by total_pnl descending
    if 'total_pnl' in display_df.columns:
        display_df = display_df.sort_values('total_pnl', ascending=False)

    st.dataframe(
        display_df,
        width='stretch',
        column_config={
            "total_pnl": st.column_config.NumberColumn("P&L", format="%.2f"),
            "win_rate": st.column_config.NumberColumn("WR %", format="%.1f"),
            "profit_factor": st.column_config.NumberColumn("PF", format="%.2f"),
            "max_drawdown": st.column_config.NumberColumn("Max DD", format="%.2f"),
            "sharpe_ratio": st.column_config.NumberColumn("Sharpe", format="%.2f"),
            "calmar_ratio": st.column_config.NumberColumn("Calmar", format="%.2f"),
            "recovery_factor": st.column_config.NumberColumn("Recovery", format="%.2f"),
        }
    )
