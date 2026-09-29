"""
Query Lab - Streamlit Page
==========================
Run documented queries OR paste custom Python code to query the DB directly.
Results display as tables with auto-detected column types.

Usage:
    Mode 1 - Documented Queries:
        1. Select a query type from the dropdown
        2. Adjust parameters in the sidebar
        3. Click "Run Query" to execute

    Mode 2 - Custom Python:
        1. Select "Custom Python" from the dropdown
        2. Paste Python code that returns a list of dicts
        3. Click "Run Query" to execute
        4. Results display as a table with auto-detected formatting

Available variables in Custom Python mode:
    sqlite3, json, pandas, datetime, timedelta, os, sys
    PERF_DB, MARKET_DB, PROJECT_DIR, MINIEND_DIR
"""
import sys
import os
import json
import subprocess
import tempfile
from pathlib import Path

import streamlit as st

# Add project src to path
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_DIR / "src"))
sys.path.insert(0, str(PROJECT_DIR))

from components.nav import render_top_nav
from generic_renderer import render_table, auto_detect_schema

MINIEND_DIR = PROJECT_DIR / "miniend"

# - Page Config -

st.set_page_config(
    page_title="TradingTools - Query Lab",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

render_top_nav("query_lab")

st.title("🔬 Query Lab")
st.markdown(
    "Run documented queries with custom parameters, or paste custom Python code "
    "to query the database directly. Results display as tables with auto-detected formatting."
)

# - Mode Selection -

MODES = [
    ("documented", "📋 Documented Queries", "Run pre-built queries with parameter forms"),
    ("saved", "📜 Saved Queries", "Run query scripts from miniend/queries/"),
    ("custom", "🐍 Custom Python", "Paste Python code that returns a list of dicts"),
]

mode = st.sidebar.selectbox(
    "Mode",
    options=[m[0] for m in MODES],
    format_func=lambda x: f"{dict((m[0], m[1]) for m in MODES)[x]} — {dict((m[0], m[2]) for m in MODES)[x]}"
)

# - Documented Queries Mode -

if mode == "documented":
    QUERY_TYPES = [
        ("session_metrics", "📊 Session Metrics", "P&L, win rate, Sharpe for sessions"),
        ("instruments", "📋 Instruments", "List instruments from both databases"),
        ("trade_time_distribution", "⏰ Trade Time Distribution", "P&L by entry hour-of-day"),
        ("time_region", "🕐 Time Region", "Price action by time-of-day windows"),
        ("perf_time_region", "📈 Perf Time Region", "Trade P&L grouped by entry time window"),
        ("spike", "⚡ Spike Analysis", "15-sec bar volatility spikes"),
    ]

    st.sidebar.subheader("🔧 Query Builder")

    query_type = st.sidebar.selectbox(
        "Query Type",
        options=[q[0] for q in QUERY_TYPES],
        format_func=lambda x: f"{dict((q[0], q[1]) for q in QUERY_TYPES)[x]} — {dict((q[0], q[2]) for q in QUERY_TYPES)[x]}"
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("⚙️ Parameters")

    params = {}

    if query_type == "session_metrics":
        params["session"] = st.sidebar.text_input("Session Name (optional)", placeholder="e.g. 07-23 2 NQ")

    elif query_type == "instruments":
        st.sidebar.info("No parameters needed for this query.")

    elif query_type == "trade_time_distribution":
        st.sidebar.info("No parameters needed for this query.")

    elif query_type == "time_region":
        instruments = ["CL", "NQ", "ES"]
        params["instrument"] = st.sidebar.selectbox("Instrument", instruments)
        params["timeframe"] = st.sidebar.selectbox("Timeframe", ["1min", "15sec"], index=0)
        params["regions"] = st.sidebar.text_area(
            "Regions (optional)",
            placeholder="HH:MM-HH:MM:Name,HH:MM-HH:MM:Name\n(e.g. 07:00-08:00:Morning,12:00-13:00:Lunch)",
            value=""
        )
        params["start_date"] = st.sidebar.text_input("Start Date (optional)", placeholder="YYYY-MM-DD")
        params["end_date"] = st.sidebar.text_input("End Date (optional)", placeholder="YYYY-MM-DD")

    elif query_type == "perf_time_region":
        params["regions"] = st.sidebar.text_area(
            "Regions (optional)",
            placeholder="HH:MM-HH:MM:Name,HH:MM-HH:MM:Name",
            value=""
        )

    elif query_type == "spike":
        params["db"] = st.sidebar.text_input(
            "DB Path",
            value=str(PROJECT_DIR / "data" / "historicaldata.duckdb"),
            help="Path to DuckDB database (historicaldata.duckdb or replaydata.duckdb)"
        )
        params["start"] = st.sidebar.text_input("Start Time (optional)", placeholder="HH:MM")
        params["end"] = st.sidebar.text_input("End Time (optional)", placeholder="HH:MM")
        params["vol_multiplier"] = st.sidebar.slider("Vol Multiplier", 0.5, 3.0, 1.04, 0.05)

    if st.sidebar.button("🚀 Run Query", type="primary"):
        with st.spinner(f"Running {query_type}..."):
            cmd = [sys.executable, str(MINIEND_DIR / "_run_query.py"), query_type]

            for key, value in params.items():
                if value is None or value == "":
                    continue
                if key in ("start", "end"):
                    cmd.extend([f"--{key}", str(value)])
                elif key == "vol_multiplier":
                    cmd.extend([f"--{key}", str(value)])
                elif key == "start_date":
                    cmd.extend(["--start-date", str(value)])
                elif key == "end_date":
                    cmd.extend(["--end-date", str(value)])
                elif key == "db":
                    cmd.extend(["--db", str(value)])
                elif key == "regions":
                    cmd.extend(["--regions", str(value)])
                elif key == "instrument":
                    cmd.extend(["--instrument", str(value)])
                elif key == "timeframe":
                    cmd.extend(["--timeframe", str(value)])
                elif key == "session":
                    cmd.extend(["--session", str(value)])

            result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(PROJECT_DIR))

            if result.returncode != 0:
                st.error(f"Query failed:\n```\n{result.stderr}\n```")
            else:
                stdout = result.stdout.strip()
                json_start = stdout.find('{')
                json_end = stdout.rfind('}') + 1
                if json_start >= 0 and json_end > json_start:
                    json_str = stdout[json_start:json_end]
                    try:
                        query_result = json.loads(json_str)
                    except json.JSONDecodeError:
                        st.error(f"Could not parse JSON output:\n```\n{stdout}\n```")
                        st.stop()
                else:
                    st.error(f"No JSON output found:\n```\n{stdout}\n```")
                    st.stop()

                st.success("Query executed successfully!")

                with st.expander("📄 Raw JSON Output", expanded=False):
                    st.json(query_result)

                with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
                    json.dump(query_result, f, indent=2, default=str)
                    temp_path = f.name

                st.subheader("📊 Results")
                from generic_renderer import render_json_result
                render_json_result(temp_path)
                os.unlink(temp_path)

# - Saved Queries Mode -

elif mode == "saved":
    st.sidebar.subheader("📜 Saved Queries")

    queries_dir = MINIEND_DIR / "queries"
    if queries_dir.exists():
        query_files = sorted(queries_dir.glob("*.py"))
    else:
        query_files = []

    if not query_files:
        st.sidebar.info("No saved queries found in miniend/queries/")
        st.info("Create .py files in `miniend/queries/` to use this mode.")
    else:
        query_file = st.sidebar.selectbox(
            "Query Script",
            options=[str(f) for f in query_files],
            format_func=lambda x: Path(x).stem.replace("_", " ").title()
        )

        if st.sidebar.button("🚀 Run Query", type="primary"):
            with st.spinner(f"Running {Path(query_file).stem}..."):
                import sqlite3
                import json as json_module
                import pandas as pd
                from datetime import datetime, timedelta

                # Add queries dir to path so 'from lib import ...' works
                queries_dir = str(MINIEND_DIR / "queries")
                if queries_dir not in sys.path:
                    sys.path.insert(0, queries_dir)

                namespace = {
                    'sqlite3': sqlite3,
                    'duckdb': __import__('duckdb'),
                    'json': json_module,
                    'pandas': pd,
                    'pd': pd,
                    'datetime': datetime,
                    'timedelta': timedelta,
                    'os': os,
                    'sys': sys,
                    'PERF_DB': str(PROJECT_DIR / "data" / "perf.db"),
                    'MARKET_DB': str(PROJECT_DIR / "data" / "historicaldata.duckdb"),
                    'PROJECT_DIR': str(PROJECT_DIR),
                    'MINIEND_DIR': str(MINIEND_DIR),
                }

                try:
                    with open(query_file, 'r') as f:
                        code = f.read()

                    # Wrap in function so 'return' works
                    wrapped_code = "def __user_query__():\n" + \
                        "\n".join(f"    {line}" if line.strip() else "" for line in code.split("\n"))

                    exec(wrapped_code, namespace)

                    # Inject PERF_DB into lib module if it was imported
                    if 'lib' in sys.modules:
                        sys.modules['lib'].PERF_DB = namespace['PERF_DB']

                    data = namespace["__user_query__"]()

                    if not isinstance(data, list):
                        st.error(f"Expected a list of dicts, got {type(data).__name__}")
                        st.stop()

                    if len(data) == 0:
                        st.info("Query returned no results.")
                        st.stop()

                    st.success(f"Query executed successfully! {len(data)} rows returned.")

                    # Show the code that was run
                    with st.expander("📄 Query Code", expanded=False):
                        st.code(code, language="python")

                    # Auto-detect schema and render
                    st.subheader("📊 Results")
                    schema = auto_detect_schema(data)
                    render_table(data, schema)

                except Exception as e:
                    st.error(f"Error executing query:\n```\n{e}\n```")
                    import traceback
                    with st.expander("Traceback"):
                        st.code(traceback.format_exc())

# - Custom Python Mode -

elif mode == "custom":
    st.sidebar.subheader("🐍 Custom Python")

    st.sidebar.markdown("""
    **Available variables:**
    - `sqlite3`, `json`, `pandas`, `datetime`, `timedelta`
    - `PERF_DB`, `MARKET_DB`, `PROJECT_DIR`, `MINIEND_DIR`
    """)

    default_code = """import sqlite3, json
from datetime import datetime, timedelta

conn = sqlite3.connect(PERF_DB)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("SELECT id FROM sessions WHERE session_name = 'NQ 07-24'")
session = cur.fetchone()
if not session:
    return []

cur.execute("SELECT trades_json FROM metrics WHERE session_id = ?", (session['id'],))
row = cur.fetchone()
conn.close()

trades = json.loads(row['trades_json'])

# Filter to last 2h
entry_times = [datetime.strptime(t['entry_time'], '%Y-%m-%d %H:%M:%S') for t in trades if t.get('entry_time')]
if entry_times:
    cutoff = max(entry_times) - timedelta(hours=2)
    recent = [t for t in trades if datetime.strptime(t['entry_time'], '%Y-%m-%d %H:%M:%S') >= cutoff]
else:
    recent = trades

# Return as list of dicts
return [{'entry_time': t['entry_time'], 'direction': t.get('direction', ''), 'profit': t.get('profit', 0), 'bars_held': t.get('bars_held', 0), 'entry_price': t.get('entry_price', 0), 'exit_price': t.get('exit_price', 0)} for t in recent]"""

    code = st.text_area(
        "Python Code (must return a list of dicts)",
        value=default_code,
        height=300,
        help="Write Python code that queries the database and returns a list of dicts. The results will be displayed as a table."
    )

    if st.sidebar.button("🚀 Run Code", type="primary"):
        with st.spinner("Executing Python code..."):
            # Set up the execution namespace
            import sqlite3
            import json as json_module
            import pandas as pd
            from datetime import datetime, timedelta

            namespace = {
                'sqlite3': sqlite3,
                'duckdb': __import__('duckdb'),
                'json': json_module,
                'pandas': pd,
                'pd': pd,
                'datetime': datetime,
                'timedelta': timedelta,
                'os': os,
                'sys': sys,
                'PERF_DB': str(PROJECT_DIR / "data" / "perf.db"),
                'MARKET_DB': str(PROJECT_DIR / "data" / "historicaldata.duckdb"),
                'PROJECT_DIR': str(PROJECT_DIR),
                'MINIEND_DIR': str(MINIEND_DIR),
            }

            try:
                # Wrap user code in a function so 'return' works
                wrapped_code = f"def __user_query__():\n" + \
                    "\n".join(f"    {line}" if line.strip() else "" for line in code.split("\n"))

                exec(wrapped_code, namespace)
                data = namespace["__user_query__"]()

                if not isinstance(data, list):
                    st.error(f"Expected a list of dicts, got {type(data).__name__}")
                    st.stop()

                if len(data) == 0:
                    st.info("Query returned no results.")
                    st.stop()

                st.success(f"Code executed successfully! {len(data)} rows returned.")

                # Auto-detect schema and render
                st.subheader("📊 Results")
                schema = auto_detect_schema(data)
                render_table(data, schema)

                # Show raw data in expander
                with st.expander("📄 Raw Data", expanded=False):
                    st.json(data)

            except Exception as e:
                st.error(f"Error executing code:\n```\n{e}\n```")
                import traceback
                with st.expander("Traceback"):
                    st.code(traceback.format_exc())

# - Footer -

st.markdown("---")
st.markdown(
    "💡 **Tip:** Use Custom Python mode for ad-hoc queries. "
    "The code runs locally and has access to the database files."
)
