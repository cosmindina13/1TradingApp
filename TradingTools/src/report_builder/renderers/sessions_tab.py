"""
Sessions tab renderer for HTML report.
Contains the JS functions: render(), renderSessionsTab(), buildDetailHtml()
"""

RENDERER_JS = """
// ── Render ──────────────────────────────────────────────────────

function render() {
  document.getElementById('subtitle').textContent =
    `${DATA.length} sessions tracked | Last: ${DATA.length ? DATA[0].session_name : '—'}`;

  const totalPnl = DATA.reduce((s, d) => s + (d.total_pnl || 0), 0);
  const totalTrades = DATA.reduce((s, d) => s + (d.total_trades || 0), 0);
  const avgWinRate = DATA.length > 0
    ? (DATA.reduce((s, d) => s + (d.win_rate || 0), 0) / DATA.length).toFixed(1)
    : 0;
  const totalWins = DATA.reduce((s, d) => s + Math.round((d.win_rate||0)/100 * (d.total_trades||0)), 0);
  const totalLosses = totalTrades - totalWins;
  const winningSessions = DATA.filter(d => (d.total_pnl||0) > 0).length;
  const bestSession = DATA.reduce((best, d) => (d.total_pnl||0) > (best.total_pnl||0) ? d : best, DATA[0] || {});
  const worstSession = DATA.reduce((worst, d) => (d.total_pnl||0) < (worst.total_pnl||0) ? d : worst, DATA[0] || {});

  document.getElementById('summaryBar').innerHTML = `
    <div class="stat-card ${totalPnl >= 0 ? 'green' : 'red'}">
      <div class="value">${fmt(totalPnl)}</div>
      <div class="label">Total P&L</div>
    </div>
    <div class="stat-card neutral">
      <div class="value">${totalTrades}</div>
      <div class="label">Total Trades</div>
    </div>
    <div class="stat-card green">
      <div class="value">${avgWinRate}%</div>
      <div class="label">Avg Win Rate</div>
    </div>
    <div class="stat-card neutral">
      <div class="value">${winningSessions}/${DATA.length}</div>
      <div class="label">Winning Sessions</div>
    </div>
    <div class="stat-card ${bestSession.total_pnl >= 0 ? 'green' : 'red'}">
      <div class="value">${fmt(bestSession.total_pnl)}</div>
      <div class="label">Best Session</div>
    </div>
    <div class="stat-card ${worstSession.total_pnl >= 0 ? 'green' : 'red'}">
      <div class="value">${fmt(worstSession.total_pnl)}</div>
      <div class="label">Worst Session</div>
    </div>
  `;

  renderSessionsTab();
  renderMistakesTab();
  renderTrendsTab();
}

function renderSessionsTab() {
  let html = '<h2>📋 All Sessions</h2>';
  html += '<div class="filter-bar">';
  html += '<input type="text" id="sessionFilter" placeholder="Filter sessions..." oninput="filterSessions()">';
  html += '<select id="instrumentFilter" onchange="filterSessions()"><option value="">All Markets</option>';
  const markets = [...new Set(DATA.map(d => d.instrument))].sort();
  markets.forEach(m => { html += `<option value="${m}">${m}</option>`; });
  html += '</select>';
  html += '</div>';
  html += '<div class="table-wrap">';
  html += '<table id="sessionsTable"><thead><tr>';
  html += '<th onclick="sortTable(0,\\'sessionsTable\\')">Session <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(1,\\'sessionsTable\\')">Date <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(2,\\'sessionsTable\\')">Market <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(3,\\'sessionsTable\\')">Dur <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(4,\\'sessionsTable\\')">Trades <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(5,\\'sessionsTable\\')">P&L <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(6,\\'sessionsTable\\')">WR <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(7,\\'sessionsTable\\')">PF <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(8,\\'sessionsTable\\')">Avg Win <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(9,\\'sessionsTable\\')">Avg Loss <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(10,\\'sessionsTable\\')">Max DD <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(11,\\'sessionsTable\\')">Biggest W <span class="sort-arrow">↕</span></th>';
  html += '<th onclick="sortTable(12,\\'sessionsTable\\')">Biggest L <span class="sort-arrow">↕</span></th>';
  html += '<th></th>';
  html += '</tr></thead><tbody id="sessionsBody">';
  DATA.forEach((d, idx) => {
    const pf = d.profit_factor === 999 ? '∞' : (d.profit_factor || '—');
    html += `<tr class="session-row" data-idx="${idx}">`;
    html += `<td>${esc(d.session_name)}</td>`;
    html += `<td>${d.session_date}</td>`;
    html += `<td><span class="badge badge-neutral">${esc(d.instrument)}</span></td>`;
    html += `<td>${d.session_duration || '—'}</td>`;
    html += `<td>${d.total_trades}</td>`;
    html += `<td class="${cell_class(d.total_pnl, false, false, true)}">${fmt(d.total_pnl)}</td>`;
    html += `<td class="${cell_class(d.win_rate, false, true)}">${fmt_pct(d.win_rate)}</td>`;
    html += `<td>${pf}</td>`;
    html += `<td class="cell-good">${fmt(d.avg_win)}</td>`;
    html += `<td class="cell-bad">${fmt(d.avg_loss)}</td>`;
    html += `<td class="cell-bad">${fmt(d.max_drawdown)}</td>`;
    html += `<td class="cell-good">${fmt(d.largest_winner)}</td>`;
    html += `<td class="cell-bad">${fmt(d.largest_loser)}</td>`;
    html += `<td><span class="section-toggle" onclick="toggleDetail(${idx})">▸ Details</span></td>`;
    html += '</tr>';
    // Detail row
    html += `<tr class="row-detail" id="detail-${idx}"><td colspan="14">`;
    html += buildDetailHtml(d);
    html += '</td></tr>';
  });
  html += '</tbody></table></div>';
  document.getElementById('tab-sessions').innerHTML = html;
}

function buildDetailHtml(d) {
  let h = '<div style="display:flex;flex-wrap:wrap;gap:12px;">';

  // Direction breakdown
  h += '<div style="flex:1;min-width:200px;"><h3 style="font-size:0.9em;margin:0 0 6px;">↕ Direction</h3><table class="trade-table">';
  h += '<tr><th></th><th>Long</th><th>Short</th></tr>';
  h += `<tr><td>Count</td><td>${d.long_count||0}</td><td>${d.short_count||0}</td></tr>`;
  h += `<tr><td>WR</td><td class="${cell_class(d.long_wr, false, true)}">${fmt_pct(d.long_wr)}</td><td class="${cell_class(d.short_wr, false, true)}">${fmt_pct(d.short_wr)}</td></tr>`;
  h += `<tr><td>P&L</td><td class="${cell_class(d.long_pnl, false, false, true)}">${fmt(d.long_pnl)}</td><td class="${cell_class(d.short_pnl, false, false, true)}">${fmt(d.short_pnl)}</td></tr>`;
  const lr = d.long_mfe_mae;
  const sr = d.short_mfe_mae;
  h += `<tr><td>MFE/MAE</td><td class="${lr >= 1.2 ? 'cell-good' : lr >= 0.9 ? 'cell-warn' : 'cell-bad'}">${lr||'—'}</td><td class="${sr >= 1.2 ? 'cell-good' : sr >= 0.9 ? 'cell-warn' : 'cell-bad'}">${sr||'—'}</td></tr>`;
  h += '</table></div>';

  // Exit breakdown
  h += '<div style="flex:1;min-width:200px;"><h3 style="font-size:0.9em;margin:0 0 6px;">🏁 Exits</h3><table class="trade-table">';
  h += '<tr><th></th><th>Target1</th><th>Stop1</th><th>Close</th></tr>';
  ['target1','stop1','close'].forEach(k => {
    const cnt = d[k+'_count']||0;
    const pnl = d[k+'_pnl'];
    const wr = d[k+'_wr'];
    h += `<tr><td>${k==='target1'?'T1':k==='stop1'?'S1':'Man'}</td>`;
    h += `<td>${cnt}</td>`;
    h += `<td class="${cell_class(pnl, false, false, true)}">${fmt(pnl)}</td>`;
    h += `<td class="${cell_class(wr, false, true)}">${fmt_pct(wr)}</td></tr>`;
  });
  h += '</table></div>';

  // Common mistakes
  h += '<div style="flex:1;min-width:200px;"><h3 style="font-size:0.9em;margin:0 0 6px;">⚠️ Mistakes</h3><table class="trade-table">';
  h += `<tr><td>Manual Close Rate</td><td class="${d.manual_close_rate > 15 ? 'cell-bad' : 'cell-good'}">${fmt_pct(d.manual_close_rate)}</td></tr>`;
  h += `<tr><td>Manual Close Bleed</td><td class="${d.manual_close_bleed < 0 ? 'cell-bad' : 'cell-good'}">${fmt(d.manual_close_bleed)}</td></tr>`;
  h += `<tr><td>Revenge Clusters</td><td class="${d.revenge_clusters > 0 ? 'cell-bad' : 'cell-good'}">${d.revenge_clusters||0}</td></tr>`;
  h += `<tr><td>Revenge Cluster Loss</td><td class="cell-bad">${fmt(d.revenge_cluster_loss)}</td></tr>`;
  h += `<tr><td>Big Losers (>$500)</td><td class="${d.big_losers_500 > 2 ? 'cell-bad' : d.big_losers_500 > 0 ? 'cell-warn' : 'cell-good'}">${d.big_losers_500||0}</td></tr>`;
  h += `<tr><td>Swing Capture</td><td class="${d.swing_capture_rate >= 80 ? 'cell-good' : 'cell-warn'}">${fmt_pct(d.swing_capture_rate)}</td></tr>`;
  h += `<tr><td>Fast Trades (<30s)</td><td>${d.fast_trades_30s||0} (${fmt(d.fast_trades_pnl)})</td></tr>`;
  h += `<tr><td>Median Duration</td><td>${d.median_etd||'—'}s</td></tr>`;
  h += '</table></div>';

  // ── NEW: Grade Distribution ──────────────────────────────────────
  const grades = d.grade_distribution || {};
  const gradeEntries = Object.entries(grades).sort();
  if (gradeEntries.length > 0) {
    h += '<div style="flex:1;min-width:200px;"><h3 style="font-size:0.9em;margin:0 0 6px;">📝 Grade Distribution</h3><table class="trade-table">';
    h += '<tr><th>Grade</th><th>Count</th></tr>';
    gradeEntries.forEach(([g, c]) => {
      const cls = g.startsWith('A') ? 'cell-good' : g.startsWith('B') ? 'cell-neutral' : g.startsWith('C') ? 'cell-warn' : 'cell-bad';
      h += `<tr><td class="${cls}">${g}</td><td>${c}</td></tr>`;
    });
    h += '</table></div>';
  }

  // ── NEW: Violation Summary ───────────────────────────────────────
  const violations = d.violation_summary || {};
  const violationEntries = Object.entries(violations).sort((a,b) => b[1]-a[1]);
  if (violationEntries.length > 0) {
    h += '<div style="flex:1;min-width:200px;"><h3 style="font-size:0.9em;margin:0 0 6px;">🚫 Violations</h3><table class="trade-table">';
    h += '<tr><th>Rule</th><th>Count</th></tr>';
    violationEntries.slice(0, 8).forEach(([r, c]) => {
      h += `<tr><td>${r}</td><td>${c}</td></tr>`;
    });
    h += '</table></div>';
  }

  // ── NEW: Pattern Summary ─────────────────────────────────────────
  const patterns = d.pattern_summary || {};
  const patternEntries = Object.entries(patterns).sort((a,b) => b[1]-a[1]);
  if (patternEntries.length > 0) {
    h += '<div style="flex:1;min-width:200px;"><h3 style="font-size:0.9em;margin:0 0 6px;">🎯 Patterns</h3><table class="trade-table">';
    h += '<tr><th>Pattern</th><th>Trades</th></tr>';
    patternEntries.slice(0, 8).forEach(([p, c]) => {
      h += `<tr><td>${p}</td><td>${c}</td></tr>`;
    });
    h += '</table></div>';
  }

  // ── NEW: Exit Timing Quality ─────────────────────────────────────
  if (d.avg_exit_timing_quality) {
    h += '<div style="flex:1;min-width:200px;"><h3 style="font-size:0.9em;margin:0 0 6px;">⏰ Exit Timing</h3><table class="trade-table">';
    h += `<tr><td>Dominant Timing</td><td>${d.avg_exit_timing_quality}</td></tr>`;
    h += `<tr><td>Total Violations</td><td class="${d.total_violations > 10 ? 'cell-bad' : d.total_violations > 0 ? 'cell-warn' : 'cell-good'}">${d.total_violations || 0}</td></tr>`;
    h += `<tr><td>Violation Cost</td><td class="cell-bad">${fmt(d.total_violation_cost)}</td></tr>`;
    h += '</table></div>';
  }

  // Individual trades
  if (d.trades && d.trades.length > 0) {
    h += '<div style="width:100%;"><h3 style="font-size:0.9em;margin:6px 0;">📊 Trades</h3>';
    h += '<div class="table-wrap"><table class="trade-table">';
    h += '<tr><th>#</th><th>Dir</th><th>Entry</th><th>Exit</th><th>Exit Type</th><th>P&L</th><th>MAE</th><th>MFE</th><th>Duration</th></tr>';
    d.trades.forEach(t => {
      const cls = (t.profit||0) > 0 ? 'win' : 'loss';
      h += `<tr><td>${t.trade_number||'?'}</td>`;
      h += `<td>${t.market_position||'?'}</td>`;
      h += `<td>${t.entry_price||'—'}</td>`;
      h += `<td>${t.exit_price||'—'}</td>`;
      h += `<td>${t.exit_name||'?'}</td>`;
      h += `<td class="${cls}">${fmt(t.profit)}</td>`;
      h += `<td>${fmt(t.mae||0,'',0)}</td>`;
      h += `<td>${fmt(t.mfe||0,'',0)}</td>`;
      h += `<td>${Math.round(t.etd||0)}s</td></tr>`;
    });
    h += '</table></div></div>';
  }

  h += '</div>';
  return h;
}
"""
