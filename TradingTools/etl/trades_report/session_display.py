"""
Session Display — Streamlit components for rendering session and trade data.

All display logic for sessions, trades, grade distribution, rule violations,
patterns, and session comparisons.

Usage:
    from etl.trades_report.session_display import (
        render_session_table,
        render_trade_details,
        render_grade_distribution,
        render_rule_violation_summary,
        render_pattern_summary,
        render_exit_type_distribution,
        render_session_comparison,
        render_session_header
    )
"""

import streamlit as st
import pandas as pd
import json
from typing import Dict, Any, List, Optional


# ── Session Table ──────────────────────────────────────────────────────────

def render_session_table(sessions: pd.DataFrame, key: str = "session_table") -> Optional[str]:
    """
    Render the sessions dataframe as an interactive table.
    
    Returns the selected session_name if user clicks a row, else None.
    """
    if sessions.empty:
        st.info("No sessions to display.")
        return None
    
    # Select columns for display
    display_cols = [
        'session_name', 'session_date', 'instrument', 'total_trades',
        'total_pnl', 'win_rate', 'profit_factor', 'max_drawdown',
        'sharpe_ratio', 'expectancy_dollar'
    ]
    available_cols = [c for c in display_cols if c in sessions.columns]
    
    # Configure column formatting
    column_config = {
        "total_pnl": st.column_config.NumberColumn("P&L", format="$%.2f"),
        "win_rate": st.column_config.NumberColumn("WR %", format="%.1f%%"),
        "profit_factor": st.column_config.NumberColumn("PF", format="%.2f"),
        "max_drawdown": st.column_config.NumberColumn("Max DD", format="$%.2f"),
        "sharpe_ratio": st.column_config.NumberColumn("Sharpe", format="%.2f"),
        "expectancy_dollar": st.column_config.NumberColumn("Expect $", format="$%.2f"),
    }
    
    # Use st.dataframe with selection
    event = st.dataframe(
        sessions[available_cols],
        width='stretch',
        column_config=column_config,
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        key=key
    )
    
    # Return selected session name
    if event.selection.rows:
        idx = event.selection.rows[0]
        return sessions.iloc[idx]['session_name']
    
    return None


def render_session_selector(sessions: pd.DataFrame, label: str = "Select session:") -> Optional[str]:
    """Render a selectbox for session selection."""
    if sessions.empty:
        return None
    
    session_names = sessions['session_name'].tolist()
    return st.selectbox(label, session_names, key="session_selector")


# ── Trade Details ──────────────────────────────────────────────────────────

def render_trade_details(trades: pd.DataFrame, session_name: str = "") -> None:
    """
    Render trade details table for a session.
    
    Expects trades DataFrame from trades table (not trades_json).
    """
    if trades.empty:
        st.info(f"No trades found for session {session_name}.")
        return
    
    # Select and format display columns
    display_cols = [
        'trade_num', 'direction', 'entry_time', 'exit_time',
        'entry_price', 'exit_price', 'pnl_usd', 'mae_usd', 'mfe_usd',
        'duration_sec', 'exit_type', 'grade', 'notes',
        'potential_ticks_2min', 'potential_pnl_2min', 'max_adverse_2min', 'exit_timing_quality'
    ]
    available_cols = [c for c in display_cols if c in trades.columns]
    
    # Rename for display
    rename_map = {
        'trade_num': '#',
        'direction': 'Dir',
        'entry_time': 'Entry Time',
        'exit_time': 'Exit Time',
        'entry_price': 'Entry',
        'exit_price': 'Exit Price',
        'pnl_usd': 'P&L',
        'mae_usd': 'MAE',
        'mfe_usd': 'MFE',
        'duration_sec': 'Dur (s)',
        'exit_type': 'Exit Type',
        'grade': 'Grade',
        'notes': 'Notes',
        'potential_ticks_2min': 'Pot Ticks (2m)',
        'potential_pnl_2min': 'Pot P&L (2m)',
        'max_adverse_2min': 'Max Adv (2m)',
        'exit_timing_quality': 'Exit Quality',
    }
    
    display_df = trades[available_cols].rename(columns=rename_map)
    
    # Format numeric columns
    column_config = {
        "Entry": st.column_config.NumberColumn("Entry", format="%.2f"),
        "Exit Price": st.column_config.NumberColumn("Exit Price", format="%.2f"),
        "P&L": st.column_config.NumberColumn("P&L", format="$%.2f"),
        "MAE": st.column_config.NumberColumn("MAE", format="$%.2f"),
        "MFE": st.column_config.NumberColumn("MFE", format="$%.2f"),
        "Dur (s)": st.column_config.NumberColumn("Dur (s)", format="%d"),
        "Pot Ticks (2m)": st.column_config.NumberColumn("Pot Ticks (2m)", format="%.1f"),
        "Pot P&L (2m)": st.column_config.NumberColumn("Pot P&L (2m)", format="$%.2f"),
        "Max Adv (2m)": st.column_config.NumberColumn("Max Adv (2m)", format="$%.2f"),
    }
    
    st.dataframe(
        display_df,
        width='stretch',
        column_config=column_config,
        hide_index=True
    )
    
    # Show summary stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Trades", len(trades))
    with col2:
        wins = len(trades[trades['pnl_usd'] > 0])
        st.metric("Wins", f"{wins}/{len(trades)}")
    with col3:
        total_pnl = trades['pnl_usd'].sum()
        st.metric("Net P&L", f"${total_pnl:,.2f}")
    with col4:
        win_rate = (wins / len(trades) * 100) if len(trades) > 0 else 0
        st.metric("Win Rate", f"{win_rate:.1f}%")


# ── Grade Distribution ─────────────────────────────────────────────────────

GRADE_ORDER = ['A+', 'A', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D', 'F']
GRADE_COLORS = {
    'A+': '#1b5e20', 'A': '#2e7d32', 'B+': '#388e3c', 'B': '#43a047',
    'B-': '#66bb6a', 'C+': '#fbc02d', 'C': '#f9a825', 'C-': '#f57f17',
    'D': '#e65100', 'F': '#b71c1c'
}


def render_grade_distribution(grade_dist: Dict[str, int], title: str = "Grade Distribution") -> None:
    """
    Render grade distribution as colored metric cards.
    
    grade_dist: dict like {'A+': 2, 'A': 3, 'B+': 1, ...}
    """
    if not grade_dist:
        st.info("No grade data available.")
        return
    
    st.subheader(title)
    
    total = sum(grade_dist.values())
    
    # Create columns for each grade present
    grades_present = [g for g in GRADE_ORDER if g in grade_dist]
    if not grades_present:
        return
    
    # Use up to 5 columns per row
    for i in range(0, len(grades_present), 5):
        row_grades = grades_present[i:i+5]
        cols = st.columns(len(row_grades))
        
        for j, grade in enumerate(row_grades):
            count = grade_dist[grade]
            pct = (count / total * 100) if total > 0 else 0
            color = GRADE_COLORS.get(grade, '#666')
            
            with cols[j]:
                st.markdown(
                    f"""
                    <div style="
                        background: linear-gradient(135deg, {color}22, {color}44);
                        border: 2px solid {color};
                        border-radius: 8px;
                        padding: 12px;
                        text-align: center;
                    ">
                        <div style="font-size: 1.5rem; font-weight: bold; color: {color};">{grade}</div>
                        <div style="font-size: 1.2rem; font-weight: bold;">{count}</div>
                        <div style="font-size: 0.8rem; color: #888;">{pct:.1f}%</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )


def render_grade_distribution_table(grade_dist: Dict[str, int]) -> None:
    """Render grade distribution as a simple table."""
    if not grade_dist:
        st.info("No grade data available.")
        return
    
    total = sum(grade_dist.values())
    
    df = pd.DataFrame([
        {'Grade': g, 'Count': grade_dist[g], 'Pct': f"{grade_dist[g]/total*100:.1f}%"}
        for g in GRADE_ORDER if g in grade_dist
    ])
    
    st.dataframe(df, width='stretch', hide_index=True)


# ── Rule Violation Summary ────────────────────────────────────────────────

def render_rule_violation_summary(violations: List[Dict[str, Any]], title: str = "Rule Violation Summary") -> None:
    """
    Render rule violation summary as a table.
    
    violations: list of dicts with rule_id, violations, total_cost_usd
    """
    if not violations:
        st.info("No rule violations recorded.")
        return
    
    st.subheader(title)
    
    df = pd.DataFrame(violations)
    df = df.rename(columns={
        'rule_id': 'Rule',
        'violations': 'Count',
        'total_cost_usd': 'Cost ($)'
    })
    
    st.dataframe(
        df,
        width='stretch',
        hide_index=True,
        column_config={
            "Cost ($)": st.column_config.NumberColumn("Cost ($)", format="$%.2f"),
        }
    )
    
    # Total row
    total_violations = sum(v['violations'] for v in violations)
    total_cost = sum(v['total_cost_usd'] for v in violations)
    st.caption(f"Total: {total_violations} violations, ${total_cost:,.2f} cost")


# ── Pattern Summary ────────────────────────────────────────────────────────

def render_pattern_summary(patterns: List[Dict[str, Any]], title: str = "Pattern Tags") -> None:
    """
    Render pattern tag summary as a table.
    
    patterns: list of dicts with pattern_name, count
    """
    if not patterns:
        st.info("No pattern tags recorded.")
        return
    
    st.subheader(title)
    
    df = pd.DataFrame(patterns)
    df = df.rename(columns={
        'pattern_name': 'Pattern',
        'count': 'Count'
    })
    
    st.dataframe(df, width='stretch', hide_index=True)


# ── Exit Type Distribution ────────────────────────────────────────────────

def render_exit_type_distribution(exit_types: List[Dict[str, Any]], title: str = "Exit Type Distribution") -> None:
    """
    Render exit type distribution as a table.
    
    exit_types: list of dicts with exit_type, count, total_pnl, win_rate
    """
    if not exit_types:
        st.info("No exit type data available.")
        return
    
    st.subheader(title)
    
    df = pd.DataFrame(exit_types)
    df = df.rename(columns={
        'exit_type': 'Exit Type',
        'count': 'Count',
        'total_pnl': 'P&L ($)',
        'win_rate': 'WR %'
    })
    
    st.dataframe(
        df,
        width='stretch',
        hide_index=True,
        column_config={
            "P&L ($)": st.column_config.NumberColumn("P&L ($)", format="$%.2f"),
            "WR %": st.column_config.NumberColumn("WR %", format="%.1f%%"),
        }
    )


# ── Session Summary Stats ────────────────────────────────────────────────

def render_session_summary(summary: Dict[str, Any]) -> None:
    """
    Render comprehensive session summary as metric cards.
    
    summary: dict from get_session_summary_stats()
    """
    if not summary:
        st.info("No summary data available.")
        return
    
    st.subheader("Session Summary")
    
    # Row 1: Core metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Trades", summary.get('total_trades', 0))
    with col2:
        st.metric("Win Rate", f"{summary.get('win_rate', 0):.1f}%")
    with col3:
        st.metric("Net P&L", f"${summary.get('net_pnl', 0):,.2f}")
    with col4:
        st.metric("Profit Factor", f"{summary.get('profit_factor', 0):.2f}")
    
    # Row 2: P&L breakdown
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Gross Wins", f"${summary.get('gross_wins', 0):,.2f}")
    with col2:
        st.metric("Gross Losses", f"${summary.get('gross_losses', 0):,.2f}")
    with col3:
        st.metric("Avg Win", f"${summary.get('avg_win', 0):,.2f}")
    with col4:
        st.metric("Avg Loss", f"${summary.get('avg_loss', 0):,.2f}")
    
    # Row 3: Extremes
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Largest Winner", f"${summary.get('largest_winner', 0):,.2f}")
    with col2:
        st.metric("Largest Loser", f"${summary.get('largest_loser', 0):,.2f}")
    with col3:
        st.metric("Avg MAE", f"${summary.get('avg_mae', 0):,.2f}")
    with col4:
        st.metric("Avg MFE", f"${summary.get('avg_mfe', 0):,.2f}")
    
    # Row 4: Direction breakdown
    direction = summary.get('direction', {})
    if direction:
        st.markdown("**Direction Breakdown**")
        dir_cols = st.columns(len(direction))
        for i, (dir_name, stats) in enumerate(direction.items()):
            with dir_cols[i]:
                st.markdown(f"**{dir_name}**")
                st.metric("Count", stats.get('count', 0))
                st.metric("P&L", f"${stats.get('pnl', 0):,.2f}")
                st.metric("Win Rate", f"{stats.get('wr', 0):.1f}%")
                st.metric("Avg Win", f"${stats.get('avg_win', 0):,.2f}")
                st.metric("Avg Loss", f"${stats.get('avg_loss', 0):,.2f}")
    
    # Session timing
    if summary.get('session_start') and summary.get('session_end'):
        st.caption(f"Session: {summary['session_start']} → {summary['session_end']}")


# ── Session Comparison ────────────────────────────────────────────────────

def render_session_comparison(sessions: pd.DataFrame) -> None:
    """
    Render session comparison table sorted by P&L.
    """
    if sessions.empty:
        st.info("No sessions to compare.")
        return
    
    st.subheader("Session Comparison")
    
    display_cols = [
        'session_name', 'session_date', 'instrument', 'total_trades',
        'total_pnl', 'win_rate', 'profit_factor', 'max_drawdown',
        'sharpe_ratio', 'calmar_ratio', 'recovery_factor',
    ]
    available_cols = [c for c in display_cols if c in sessions.columns]
    
    display_df = sessions[available_cols].copy()
    
    if 'total_pnl' in display_df.columns:
        display_df = display_df.sort_values('total_pnl', ascending=False)
    
    column_config = {
        "total_pnl": st.column_config.NumberColumn("P&L", format="$%.2f"),
        "win_rate": st.column_config.NumberColumn("WR %", format="%.1f%%"),
        "profit_factor": st.column_config.NumberColumn("PF", format="%.2f"),
        "max_drawdown": st.column_config.NumberColumn("Max DD", format="$%.2f"),
        "sharpe_ratio": st.column_config.NumberColumn("Sharpe", format="%.2f"),
        "calmar_ratio": st.column_config.NumberColumn("Calmar", format="%.2f"),
        "recovery_factor": st.column_config.NumberColumn("Recovery", format="%.2f"),
    }
    
    st.dataframe(
        display_df,
        width='stretch',
        column_config=column_config,
        hide_index=True
    )


# ── Session Header ────────────────────────────────────────────────────────

def render_session_header(session: Dict[str, Any]) -> None:
    """
    Render a session header with key info.
    
    session: dict from sessions table row
    """
    name = session.get('session_name', 'Unknown')
    date = session.get('session_date', '')
    instrument = session.get('instrument', 'NQ')
    total_trades = session.get('total_trades', 0)
    net_pnl = session.get('net_pnl', 0)
    win_rate = session.get('win_rate', 0)
    duration = session.get('session_duration', '')
    
    st.markdown(f"### {name}")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Date", date)
    with col2:
        st.metric("Instrument", instrument)
    with col3:
        st.metric("Trades", total_trades)
    with col4:
        st.metric("Net P&L", f"${net_pnl:,.2f}")
    with col5:
        st.metric("Win Rate", f"{win_rate:.1f}%")
    
    if duration:
        st.caption(f"Duration: {duration}")


# ── Full Session View ────────────────────────────────────────────────────

def render_full_session_view(session_data: Dict[str, Any]) -> None:
    """
    Render complete session view with all sections.
    
    session_data: dict from load_session_full() with keys:
    session, trades, grade_distribution, rule_violations, patterns, exit_types, summary
    """
    session = session_data.get('session', {})
    trades = session_data.get('trades')
    grade_dist = session_data.get('grade_distribution', {})
    violations = session_data.get('rule_violations', [])
    patterns = session_data.get('patterns', [])
    exit_types = session_data.get('exit_types', [])
    summary = session_data.get('summary', {})
    
    # Header
    render_session_header(session)
    
    st.markdown("---")
    
    # Summary stats
    render_session_summary(summary)
    
    st.markdown("---")
    
    # Grade distribution
    render_grade_distribution(grade_dist)
    
    st.markdown("---")
    
    # Rule violations
    render_rule_violation_summary(violations)
    
    st.markdown("---")
    
    # Patterns
    render_pattern_summary(patterns)
    
    st.markdown("---")
    
    # Exit types
    render_exit_type_distribution(exit_types)
    
    st.markdown("---")
    
    # Trade details
    st.subheader("Trade Details")
    if trades is not None and not trades.empty:
        render_trade_details(trades, session.get('session_name', ''))
    else:
        st.info("No trade details available.")


# ── Utility ────────────────────────────────────────────────────────────────

def format_pnl(value: float) -> str:
    """Format P&L with color."""
    if value > 0:
        return f"<span style='color: #26a69a;'>+${value:,.2f}</span>"
    elif value < 0:
        return f"<span style='color: #ef5350;'>-${abs(value):,.2f}</span>"
    return f"${value:,.2f}"


def format_pct(value: float) -> str:
    """Format percentage with color."""
    if value > 50:
        return f"<span style='color: #26a69a;'>{value:.1f}%</span>"
    elif value < 50:
        return f"<span style='color: #ef5350;'>{value:.1f}%</span>"
    return f"{value:.1f}%"