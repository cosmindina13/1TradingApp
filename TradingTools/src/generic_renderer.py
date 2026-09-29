"""
Generic JSON Result Renderer
=============================
Reads a JSON result file (with schema+hints) and renders it with
Streamlit components — tables with smart formatting and charts.

Usage:
    from generic_renderer import render_json_result
    render_json_result("miniend/perf/session_metrics.json")
"""
import json
import os
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ── Schema Type → Streamlit Column Config Mapping ──────────────────────

def build_column_config(schema):
    """Convert schema hints to Streamlit column_config dict.

    Args:
        schema: List of {"field": str, "label": str, "type": str, "format": str (optional)}

    Returns:
        Dict mapping field names to Streamlit column_config objects.
    """
    column_config = {}
    for field in schema:
        field_name = field["field"]
        label = field.get("label", field_name)
        field_type = field.get("type", "string")
        fmt = field.get("format", None)

        if field_type == "currency":
            column_config[field_name] = st.column_config.NumberColumn(
                label, format=fmt or "%.2f"
            )
        elif field_type == "percent":
            column_config[field_name] = st.column_config.NumberColumn(
                label, format=fmt or "%.1f"
            )
        elif field_type == "integer":
            column_config[field_name] = st.column_config.NumberColumn(label)
        elif field_type == "float":
            column_config[field_name] = st.column_config.NumberColumn(
                label, format=fmt or "%.2f"
            )
        elif field_type == "string":
            column_config[field_name] = st.column_config.TextColumn(label)
        elif field_type == "datetime":
            column_config[field_name] = st.column_config.DatetimeColumn(label)
        else:
            # Default to text
            column_config[field_name] = st.column_config.TextColumn(label)

    return column_config


# ── Table Rendering ──────────────────────────────────────────────────────

def auto_detect_schema(data):
    """Auto-detect column schema from a list of dicts.

    Infers field types from the data:
      - int values -> integer
      - float values -> float
      - bool values -> string (True/False)
      - datetime-like strings -> datetime
      - other strings -> string

    Args:
        data: List of dicts.

    Returns:
        List of {"field": str, "label": str, "type": str, "format": str (optional)}
    """
    if not data or not isinstance(data, list) or not isinstance(data[0], dict):
        return []

    schema = []
    for field_name in data[0].keys():
        # Sample values to detect type
        sample_values = [row.get(field_name) for row in data if row.get(field_name) is not None]
        if not sample_values:
            schema.append({"field": field_name, "label": field_name, "type": "string"})
            continue

        # Check if all values are integers
        if all(isinstance(v, int) and not isinstance(v, bool) for v in sample_values):
            schema.append({"field": field_name, "label": field_name, "type": "integer"})
        # Check if all values are floats
        elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in sample_values):
            schema.append({"field": field_name, "label": field_name, "type": "float", "format": "%.2f"})
        # Check if values look like currency (float with 2 decimal places, common field names)
        elif field_name.lower() in ('pnl', 'profit', 'total_pnl', 'avg_pnl', 'expectancy_dollar',
                                     'max_drawdown', 'entry_price', 'exit_price', 'max_favorable',
                                     'max_adverse', 'etd', 'spike_pts', 'open', 'close', 'high', 'low'):
            schema.append({"field": field_name, "label": field_name, "type": "currency", "format": "%.2f"})
        # Check if values look like datetime
        elif all(isinstance(v, str) and _is_datetime(v) for v in sample_values):
            schema.append({"field": field_name, "label": field_name, "type": "datetime"})
        # Check if values look like percentages
        elif field_name.lower() in ('win_rate', 'winrate') and all(isinstance(v, (int, float)) for v in sample_values):
            schema.append({"field": field_name, "label": field_name, "type": "percent", "format": "%.1f"})
        else:
            schema.append({"field": field_name, "label": field_name, "type": "string"})

    return schema


def _is_datetime(s):
    """Check if a string looks like a datetime."""
    from datetime import datetime
    formats = [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%d %H:%M:%S.%f',
        '%Y-%m-%dT%H:%M:%S.%f',
        '%Y-%m-%d',
    ]
    for fmt in formats:
        try:
            datetime.strptime(s, fmt)
            return True
        except (ValueError, TypeError):
            continue
    return False


def render_table(data, schema=None, container=None):
    """Render data as a Streamlit table with schema-based formatting.

    Handles two data shapes:
      - List of dicts: rendered as a single table (standard format)
      - Dict of lists: each key rendered as a separate sub-table

    If no schema is provided, auto-detects column types from the data.

    Args:
        data: List of dicts or dict of lists (the "data" field from the JSON result).
        schema: List of field definitions with type hints. If None, auto-detected.
        container: Optional Streamlit container to render into.
    """
    if not data:
        st.info("No data to display.")
        return

    # Handle nested dict (e.g., instruments query returns {"market_data": [...], "perf": [...]})
    if isinstance(data, dict):
        for key, sub_data in data.items():
            st.markdown(f"**{key}:**")
            if isinstance(sub_data, list) and len(sub_data) > 0:
                if isinstance(sub_data[0], dict):
                    # List of dicts - render as DataFrame with schema if available
                    df = pd.DataFrame(sub_data)
                    if df.empty:
                        st.info(f"Empty result set for {key}.")
                    else:
                        # Auto-detect schema if not provided
                        sub_schema = schema if schema else auto_detect_schema(sub_data)
                        column_config = build_column_config(sub_schema) if sub_schema else None
                        if column_config:
                            column_config = {
                                k: v for k, v in column_config.items() if k in df.columns
                            }
                        st.dataframe(df, width='stretch', column_config=column_config or None)
                else:
                    # Simple list of values - render as single-column DataFrame
                    df = pd.DataFrame(sub_data, columns=[key])
                    st.dataframe(df, width='stretch')
            else:
                st.write(sub_data)
        return

    # Standard path: list of dicts
    df = pd.DataFrame(data)

    if df.empty:
        st.info("Empty result set.")
        return

    # Auto-detect schema if not provided
    if not schema:
        schema = auto_detect_schema(data)

    # Build column config from schema
    column_config = build_column_config(schema) if schema else None

    # Filter column_config to only include columns that exist in the DataFrame
    if column_config:
        column_config = {
            k: v for k, v in column_config.items() if k in df.columns
        }

    st.dataframe(df, width='stretch', column_config=column_config or None)


# ── Chart Rendering ──────────────────────────────────────────────────────

def render_charts(data, charts, container=None):
    """Render one or more charts based on chart hints.

    Args:
        data: List of dicts (the "data" field from the JSON result).
        charts: List of chart definitions: {"type": str, "x": str, "y": str, "title": str}
        container: Optional Streamlit container to render into.
    """
    if not charts or not data:
        return

    df = pd.DataFrame(data)

    for chart in charts:
        chart_type = chart.get("type", "bar")
        x = chart.get("x")
        y = chart.get("y")
        title = chart.get("title", f"{y} by {x}")

        if x not in df.columns or y not in df.columns:
            st.warning(f"Chart field not found: x={x}, y={y}")
            continue

        if chart_type == "bar":
            fig = px.bar(df, x=x, y=y, title=title,
                        color=y, color_continuous_scale='RdYlGn')
            fig.update_layout(template='plotly_dark', height=400,
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, width='stretch')

        elif chart_type == "line":
            fig = px.line(df, x=x, y=y, title=title)
            fig.update_layout(template='plotly_dark', height=400,
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, width='stretch')

        elif chart_type == "area":
            fig = px.area(df, x=x, y=y, title=title)
            fig.update_layout(template='plotly_dark', height=400,
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, width='stretch')

        elif chart_type == "candlestick":
            # For candlestick, x is datetime, and we need open/high/low/close
            # This is a simplified version — full candlestick needs OHLC columns
            if all(col in df.columns for col in ['open', 'high', 'low', 'close']):
                fig = go.Figure(data=[go.Candlestick(
                    x=df[x], open=df['open'], high=df['high'],
                    low=df['low'], close=df['close'],
                    name='Price'
                )])
                fig.update_layout(template='plotly_dark', height=400,
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig, width='stretch')
            else:
                st.warning("Candlestick chart requires open/high/low/close columns")

        else:
            st.warning(f"Unknown chart type: {chart_type}")


# ── Main Entry Point ─────────────────────────────────────────────────────

def render_json_result(json_path, container=None):
    """Read a JSON result file and render it with Streamlit components.

    Expects the standard JSON format:
    {
        "query": "query_name",
        "params": {...},
        "executed_at": "ISO timestamp",
        "schema": [...],
        "charts": [...],
        "data": [...]
    }

    If the file doesn't have schema/charts (backward compatible),
    renders raw data as a table.

    Args:
        json_path: Path to the JSON result file.
        container: Optional Streamlit container to render into.
    """
    json_path = Path(json_path)
    if not json_path.exists():
        st.error(f"JSON file not found: {json_path}")
        return

    with open(json_path, 'r') as f:
        result = json.load(f)

    # Check if it's the standard format with schema+hints
    if isinstance(result, dict) and "data" in result:
        query = result.get("query", "unknown")
        params = result.get("params", {})
        executed_at = result.get("executed_at", "")
        schema = result.get("schema", [])
        charts = result.get("charts", [])
        data = result.get("data", [])

        # Display metadata
        st.markdown(f"**Query:** `{query}`")
        if executed_at:
            st.markdown(f"**Executed:** {executed_at}")
        if params:
            with st.expander("Parameters"):
                st.json(params)

        # Render table
        st.subheader("📊 Results")
        render_table(data, schema)

        # Render charts
        if charts:
            st.subheader("📈 Charts")
            render_charts(data, charts)

    elif isinstance(result, list):
        # Backward compatible: raw data array
        st.subheader("📊 Results")
        render_table(result, [])

    elif isinstance(result, dict):
        # Single dict result
        st.subheader("📊 Results")
        render_table([result], [])

    else:
        st.write(result)


def render_json_result_inline(json_path):
    """Convenience wrapper that renders JSON result without metadata header."""
    json_path = Path(json_path)
    if not json_path.exists():
        st.error(f"JSON file not found: {json_path}")
        return

    with open(json_path, 'r') as f:
        result = json.load(f)

    if isinstance(result, dict) and "data" in result:
        data = result.get("data", [])
        schema = result.get("schema", [])
        charts = result.get("charts", [])

        render_table(data, schema)
        if charts:
            render_charts(data, charts)

    elif isinstance(result, list):
        render_table(result, [])

    elif isinstance(result, dict):
        render_table([result], [])

    else:
        st.write(result)