"""
Base HTML template for report generation.
Extracted from generate_report.py — the CSS/JS shell lives here.
Tab content is injected via render functions.
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Trading Performance Dashboard</title>
<style>
  :root {
    --bg: #0d1117;
    --card: #161b22;
    --border: #30363d;
    --text: #c9d1d9;
    --text-dim: #8b949e;
    --green: #3fb950;
    --red: #f85149;
    --yellow: #d29922;
    --blue: #58a6ff;
    --accent: #1f6feb;
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    padding: 20px;
    line-height: 1.5;
  }
  h1 { font-size: 1.8em; margin-bottom: 4px; }
  h2 { font-size: 1.2em; margin: 24px 0 12px; color: var(--blue); }
  .subtitle { color: var(--text-dim); font-size: 0.9em; margin-bottom: 20px; }
  .summary-bar {
    display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 24px;
  }
  .stat-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 14px 20px;
    min-width: 140px;
    text-align: center;
    flex: 1;
  }
  .stat-card .value { font-size: 1.4em; font-weight: 700; }
  .stat-card .label { font-size: 0.75em; color: var(--text-dim); margin-top: 2px; }
  .stat-card.green { border-left: 3px solid var(--green); }
  .stat-card.red { border-left: 3px solid var(--red); }
  .stat-card.neutral { border-left: 3px solid var(--text-dim); }
  .stat-card.yellow { border-left: 3px solid var(--yellow); }
  table {
    width: 100%;
    border-collapse: collapse;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
    margin-bottom: 16px;
    font-size: 0.85em;
  }
  th {
    background: #1c2333;
    padding: 10px 8px;
    text-align: left;
    font-weight: 600;
    color: var(--text);
    cursor: pointer;
    white-space: nowrap;
    user-select: none;
  }
  th:hover { background: #252d40; }
  th .sort-arrow { margin-left: 4px; opacity: 0.4; }
  th.sorted .sort-arrow { opacity: 1; }
  td {
    padding: 8px;
    border-top: 1px solid var(--border);
    vertical-align: top;
  }
  tr:hover td { background: rgba(88,166,255,0.04); }
  .cell-good { color: var(--green); }
  .cell-bad { color: var(--red); }
  .cell-warn { color: var(--yellow); }
  .cell-neutral { color: var(--text); }
  .section-toggle {
    cursor: pointer;
    color: var(--blue);
    font-size: 0.85em;
    margin: 4px 0 8px;
    display: inline-block;
  }
  .section-toggle:hover { text-decoration: underline; }
  .detail-section { display: none; }
  .detail-section.visible { display: block; }
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 0.75em;
    font-weight: 600;
  }
  .badge-green { background: rgba(63,185,80,0.15); color: var(--green); }
  .badge-red { background: rgba(248,81,73,0.15); color: var(--red); }
  .badge-yellow { background: rgba(210,153,34,0.15); color: var(--yellow); }
  .badge-neutral { background: rgba(139,148,158,0.15); color: var(--text-dim); }
  .mistake-list { list-style: none; }
  .mistake-list li { padding: 2px 0; }
  .trade-table { font-size: 0.8em; }
  .trade-table .win { color: var(--green); }
  .trade-table .loss { color: var(--red); }
  .nav-tabs {
    display: flex; gap: 4px; margin-bottom: 16px; flex-wrap: wrap;
  }
  .nav-tab {
    padding: 8px 16px;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    cursor: pointer;
    color: var(--text-dim);
    font-size: 0.85em;
  }
  .nav-tab:hover { border-color: var(--blue); color: var(--text); }
  .nav-tab.active { border-color: var(--blue); color: var(--blue); background: #1c2333; }
  .filter-bar {
    display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap;
  }
  .filter-bar input, .filter-bar select {
    background: var(--card); border: 1px solid var(--border);
    color: var(--text); padding: 6px 10px; border-radius: 6px;
    font-size: 0.85em;
  }
  .filter-bar input { min-width: 180px; }
  .section-title { margin: 20px 0 8px; font-size: 1.1em; }
  .row-detail { display: none; }
  .row-detail.open { display: table-row; }
  .row-detail td { padding: 12px; }
  @media (max-width: 768px) {
    body { padding: 10px; }
    .stat-card { min-width: 100px; }
    table { font-size: 0.75em; }
    th, td { padding: 6px 4px; }
  }
  .table-wrap { overflow-x: auto; }
</style>
</head>
<body>

<h1>🦝 Trading Performance Dashboard</h1>
<div class="subtitle" id="subtitle">Loading...</div>

<div class="summary-bar" id="summaryBar"></div>

<div class="nav-tabs">
  <div class="nav-tab active" onclick="showTab('sessions')">📋 Sessions</div>
  <div class="nav-tab" onclick="showTab('session-metrics')">📊 Session Metrics</div>
  <div class="nav-tab" onclick="showTab('mistakes')">⚠️ Mistakes</div>
  <div class="nav-tab" onclick="showTab('trends')">📈 Trends</div>
</div>

<div id="tab-sessions" class="tab-content"></div>
<div id="tab-session-metrics" class="tab-content" style="display:none"></div>
<div id="tab-mistakes" class="tab-content" style="display:none"></div>
<div id="tab-trends" class="tab-content" style="display:none"></div>

<script>
const DATA = __DATA__;
</script>
__RENDERERS__
</body>
</html>"""
