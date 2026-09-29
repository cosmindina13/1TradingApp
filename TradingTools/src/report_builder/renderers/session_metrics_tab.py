"""
Session Metrics tab renderer for HTML report.
Contains the JS function: renderSessionMetricsTab()

Displays session-level metrics from the new pipeline:
- Grade distribution
- Violation summary (by rule, with cost)
- Pattern performance
- Phase breakdown (exit type distribution)
- Exit timing quality
"""

RENDERER_JS = """
function renderSessionMetricsTab() {
  let html = '<h2>📊 Session Metrics</h2>';
  html += '<div class="table-wrap"><table><thead><tr>';
  html += '<th>Session</th><th>Trades</th><th>WR</th><th>P&L</th><th>PF</th>';
  html += '<th>Violations</th><th>Violation Cost</th><th>Exit Timing</th>';
  html += '<th>Grades</th><th>Top Patterns</th><th>Phases</th></tr></thead><tbody>';
  DATA.forEach(d => {
    const pf = d.profit_factor === Infinity || d.profit_factor === 999 ? '∞' : (d.profit_factor || '—');
    html += '<tr>';
    html += `<td>${esc(d.session_name)}</td>`;
    html += `<td>${d.total_trades || 0}</td>`;
    html += `<td class="${cell_class(d.win_rate, false, true)}">${fmt_pct(d.win_rate)}</td>`;
    html += `<td class="${cell_class(d.total_pnl, false, false, true)}">${fmt(d.total_pnl)}</td>`;
    html += `<td>${pf}</td>`;
    html += `<td class="${d.total_violations > 10 ? 'cell-bad' : d.total_violations > 0 ? 'cell-warn' : 'cell-good'}">${d.total_violations || 0}</td>`;
    html += `<td class="${cell_class(d.total_violation_cost, true, false, false)}">${fmt(d.total_violation_cost)}</td>`;
    html += `<td>${d.avg_exit_timing_quality || '—'}</td>`;

    // Grade distribution
    const grades = d.grade_distribution || {};
    const gradeStr = Object.entries(grades).map(([g, c]) => `${g}:${c}`).join(', ') || '—';
    html += `<td>${esc(gradeStr)}</td>`;

    // Top patterns
    const patterns = d.pattern_summary || {};
    const topPatterns = Object.entries(patterns)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 3)
      .map(([p, c]) => `${p}(${c})`)
      .join(', ') || '—';
    html += `<td>${esc(topPatterns)}</td>`;

    // Phase breakdown
    const phases = d.phase_breakdown || {};
    const phaseStr = Object.entries(phases).map(([p, c]) => `${p}:${c}`).join(', ') || '—';
    html += `<td>${esc(phaseStr)}</td>`;

    html += '</tr>';
  });
  html += '</tbody></table></div>';

  // Violation detail table
  html += '<h3 style="margin-top:24px;">⚠️ Violation Summary by Session</h3>';
  html += '<div class="table-wrap"><table><thead><tr>';
  html += '<th>Session</th><th>Total Violations</th><th>Total Cost</th><th>Top Rules</th></tr></thead><tbody>';
  DATA.forEach(d => {
    const violations = d.violation_summary || {};
    const topRules = Object.entries(violations)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 3)
      .map(([r, c]) => `${r}(${c})`)
      .join(', ') || '—';
    html += '<tr>';
    html += `<td>${esc(d.session_name)}</td>`;
    html += `<td>${d.total_violations || 0}</td>`;
    html += `<td class="${cell_class(d.total_violation_cost, true, false, false)}">${fmt(d.total_violation_cost)}</td>`;
    html += `<td>${esc(topRules)}</td>`;
    html += '</tr>';
  });
  html += '</tbody></table></div>';

  // Pattern performance table
  html += '<h3 style="margin-top:24px;">🎯 Pattern Performance</h3>';
  html += '<div class="table-wrap"><table><thead><tr>';
  html += '<th>Pattern</th><th>Trades</th><th>Sessions</th></tr></thead><tbody>';

  // Aggregate patterns across all sessions
  const allPatterns = {};
  DATA.forEach(d => {
    const patterns = d.pattern_summary || {};
    Object.entries(patterns).forEach(([p, c]) => {
      if (!allPatterns[p]) allPatterns[p] = { count: 0, sessions: new Set() };
      allPatterns[p].count += c;
      allPatterns[p].sessions.add(d.session_name);
    });
  });
  Object.entries(allPatterns)
    .sort((a, b) => b[1].count - a[1].count)
    .forEach(([p, info]) => {
      html += `<tr><td>${esc(p)}</td><td>${info.count}</td><td>${info.sessions.size}</td></tr>`;
    });
  html += '</tbody></table></div>';

  document.getElementById('tab-session-metrics').innerHTML = html;
}
"""
