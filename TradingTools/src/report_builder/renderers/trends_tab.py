"""
Trends tab renderer for HTML report.
Contains the JS function: renderTrendsTab()
"""

RENDERER_JS = """
function renderTrendsTab() {
  let html = '<h2>📈 Performance Trends</h2>';
  html += '<div class="table-wrap"><table><thead><tr>';
  html += '<th>Session</th><th>P&L</th><th>WR</th><th>PF</th><th>Avg Win</th><th>Avg Loss</th><th>Max DD</th>';
  html += '<th>Long WR</th><th>Short WR</th><th>Long MFE/MAE</th><th>Short MFE/MAE</th>';
  html += '<th>T1 WR</th><th>Stop1 WR</th><th>Close WR</th></tr></thead><tbody>';
  DATA.forEach(d => {
    const pf = d.profit_factor === 999 ? '∞' : (d.profit_factor || '—');
    html += '<tr>';
    html += `<td>${esc(d.session_name)}</td>`;
    html += `<td class="${cell_class(d.total_pnl, false, false, true)}">${fmt(d.total_pnl)}</td>`;
    html += `<td class="${cell_class(d.win_rate, false, true)}">${fmt_pct(d.win_rate)}</td>`;
    html += `<td>${pf}</td>`;
    html += `<td class="cell-good">${fmt(d.avg_win)}</td>`;
    html += `<td class="cell-bad">${fmt(d.avg_loss)}</td>`;
    html += `<td class="cell-bad">${fmt(d.max_drawdown)}</td>`;
    html += `<td class="${cell_class(d.long_wr, false, true)}">${fmt_pct(d.long_wr)}</td>`;
    html += `<td class="${cell_class(d.short_wr, false, true)}">${fmt_pct(d.short_wr)}</td>`;
    html += `<td class="${d.long_mfe_mae >= 1.2 ? 'cell-good' : d.long_mfe_mae >= 0.9 ? 'cell-warn' : 'cell-bad'}">${d.long_mfe_mae||'—'}</td>`;
    html += `<td class="${d.short_mfe_mae >= 1.2 ? 'cell-good' : d.short_mfe_mae >= 0.9 ? 'cell-warn' : 'cell-bad'}">${d.short_mfe_mae||'—'}</td>`;
    html += `<td class="${cell_class(d.target1_wr, false, true)}">${fmt_pct(d.target1_wr)}</td>`;
    html += `<td class="${cell_class(d.stop1_wr, false, true)}">${fmt_pct(d.stop1_wr)}</td>`;
    html += `<td class="${cell_class(d.close_wr, false, true)}">${fmt_pct(d.close_wr)}</td>`;
    html += '</tr>';
  });
  html += '</tbody></table></div>';
  document.getElementById('tab-trends').innerHTML = html;
}
"""
