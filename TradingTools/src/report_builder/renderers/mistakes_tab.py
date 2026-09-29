"""
Mistakes tab renderer for HTML report.
Contains the JS function: renderMistakesTab()
"""

RENDERER_JS = """
function renderMistakesTab() {
  let html = '<h2>⚠️ Common Mistakes Across All Sessions</h2>';
  html += '<div class="table-wrap"><table><thead><tr>';
  html += '<th>Session</th><th>Market</th><th>Manual Close Rate</th><th>Manual Close Bleed</th>';
  html += '<th>Revenge Clusters</th><th>Cluster Loss</th><th>Big Losers</th>';
  html += '<th>Long Bias</th><th>Short Bias</th><th>Swing Capture</th></tr></thead><tbody>';
  DATA.forEach(d => {
    html += '<tr>';
    html += `<td>${esc(d.session_name)}</td>`;
    html += `<td>${esc(d.instrument)}</td>`;
    html += `<td class="${d.manual_close_rate > 15 ? 'cell-bad' : 'cell-good'}">${fmt_pct(d.manual_close_rate)}</td>`;
    html += `<td class="${d.manual_close_bleed < 0 ? 'cell-bad' : 'cell-good'}">${fmt(d.manual_close_bleed)}</td>`;
    html += `<td class="${d.revenge_clusters > 0 ? 'cell-bad' : 'cell-good'}">${d.revenge_clusters||0}</td>`;
    html += `<td class="cell-bad">${fmt(d.revenge_cluster_loss)}</td>`;
    html += `<td class="${d.big_losers_500 > 2 ? 'cell-bad' : d.big_losers_500 > 0 ? 'cell-warn' : 'cell-good'}">${d.big_losers_500||0}</td>`;
    const lr = d.long_mfe_mae;
    const sr = d.short_mfe_mae;
    html += `<td class="${lr >= 1.2 ? 'cell-good' : lr >= 0.9 ? 'cell-warn' : 'cell-bad'}">${lr||'—'}</td>`;
    html += `<td class="${sr >= 1.2 ? 'cell-good' : sr >= 0.9 ? 'cell-warn' : 'cell-bad'}">${sr||'—'}</td>`;
    html += `<td class="${d.swing_capture_rate >= 80 ? 'cell-good' : 'cell-warn'}">${fmt_pct(d.swing_capture_rate)}</td>`;
    html += '</tr>';
  });
  html += '</tbody></table></div>';
  document.getElementById('tab-mistakes').innerHTML = html;
}
"""
