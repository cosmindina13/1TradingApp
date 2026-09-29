"""
Tier 2 Metrics Renderer
=======================
Renders Tier 2 metrics (Exit Type Distribution, P&L Histogram, First Hour P&L, Revenge Trade Detection)
as HTML/JS for the report.
"""

def render_tier2_tab(metrics):
    """Generate HTML for the Tier 2 tab."""
    import json

    exit_dist = json.loads(metrics.get('exit_type_dist') or '[]')
    pnl_hist = json.loads(metrics.get('pnl_histogram') or '[]')
    first_hour_pnl = metrics.get('first_hour_pnl', 0)
    first_hour_trades = metrics.get('first_hour_trades', 0)
    revenge_count = metrics.get('revenge_trades_count', 0)
    revenge_pnl = metrics.get('revenge_trades_pnl', 0)

    # Exit type distribution
    exit_rows = ""
    for e in exit_dist:
        exit_rows += f"""
            <tr>
                <td>{e['type']}</td>
                <td>{e['count']}</td>
                <td>${e['pnl']:+.2f}</td>
                <td>{e['pct']}%</td>
            </tr>"""

    # P&L histogram
    hist_bars = ""
    max_count = max((h['count'] for h in pnl_hist), default=1)
    for h in pnl_hist:
        height = int((h['count'] / max_count) * 100) if max_count else 0
        hist_bars += f"""
            <div class="hist-bar" style="height:{height}%" title="{h['bucket']}: {h['count']} trades">
                <div class="hist-label">{h['bucket']}</div>
            </div>"""

    return f"""
    <div id="tier2-tab" class="tab-content">
        <div class="section">
            <h2>📊 Tier 2 Metrics</h2>

            <!-- Exit Type Distribution -->
            <div class="card">
                <h3>Exit Type Distribution</h3>
                <table class="data-table">
                    <thead>
                        <tr><th>Exit Type</th><th>Count</th><th>P&L</th><th>%</th></tr>
                    </thead>
                    <tbody>{exit_rows}
                    </tbody>
                </table>
            </div>

            <!-- P&L Distribution Histogram -->
            <div class="card">
                <h3>P&L Distribution Histogram</h3>
                <div class="histogram">{hist_bars}
                </div>
            </div>

            <!-- First Hour P&L -->
            <div class="card">
                <h3>⏰ First Hour P&L</h3>
                <div class="metric-grid">
                    <div class="metric-item">
                        <span class="metric-label">P&L</span>
                        <span class="metric-value">${first_hour_pnl:+.2f}</span>
                    </div>
                    <div class="metric-item">
                        <span class="metric-label">Trades</span>
                        <span class="metric-value">{first_hour_trades}</span>
                    </div>
                </div>
            </div>

            <!-- Revenge Trade Detection -->
            <div class="card">
                <h3>⚡ Revenge Trade Detection</h3>
                <div class="metric-grid">
                    <div class="metric-item">
                        <span class="metric-label">Revenge Trades</span>
                        <span class="metric-value">{revenge_count}</span>
                    </div>
                    <div class="metric-item">
                        <span class="metric-label">Revenge P&L</span>
                        <span class="metric-value">${revenge_pnl:+.2f}</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
    """
