"""
Reusable filter widgets for Streamlit pages.

Usage:
    from components.filters import time_filter_widget, instrument_filter_widget

    time_filter = time_filter_widget()
    instrument = instrument_filter_widget()
"""
import streamlit as st
from datetime import timedelta
import pandas as pd


def time_filter_widget(label="Time Range", default_index=2):
    """
    Standard time filter dropdown.
    Returns one of: "All", "1 day", "7 days", "14 days", "30 days"
    """
    return st.selectbox(
        label,
        options=["All", "1 day", "7 days", "14 days", "30 days"],
        index=default_index,
    )


def instrument_filter_widget(label="Instrument (leave blank for all)", default_value=""):
    """
    Standard instrument filter text input.
    Returns a string (empty = all instruments).
    """
    return st.text_input(label, value=default_value)


def apply_time_filter(sessions_df, time_filter, date_col='session_date'):
    """
    Apply a time filter to a sessions DataFrame.
    Returns filtered DataFrame.
    """
    if time_filter == "All":
        return sessions_df

    sessions_df = sessions_df.copy()
    sessions_df[date_col] = pd.to_datetime(sessions_df[date_col])
    max_date = sessions_df[date_col].max()
    days_map = {"1 day": 1, "7 days": 7, "14 days": 14, "30 days": 30}
    cutoff = max_date - timedelta(days=days_map[time_filter])
    return sessions_df[sessions_df[date_col] >= cutoff]


def apply_instrument_filter(sessions_df, instrument_filter, instrument_col='instrument'):
    """
    Apply an instrument filter to a sessions DataFrame.
    Returns filtered DataFrame.
    """
    if not instrument_filter:
        return sessions_df
    return sessions_df[sessions_df[instrument_col] == instrument_filter]
