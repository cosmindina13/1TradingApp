// The band hover rows: what tends to happen at this minute of the session.
//
// ONE source. The page renders these rows in tipContent; dev/check_band_hover.mjs imports
// this same function, so the test can never drift from what the chart actually shows.
//
// The lookup and the grid both arrive from the payload (B1), so this module holds no file
// path and no clock range of its own.
export function initBandTip(CTX) {
  const { BAND_LOOKUP, MIN, getState, getGrid } = CTX;

  function bandTipRows(date, minute) {
    if (getState() === 'missing') return ['band lookup MISSING (payload.band_lookup)'];
    if (getState() !== 'ok') return ['band lookup pending (payload.band_lookup)'];
    if (!(minute >= getGrid().start_min && minute <= getGrid().end_min)) return [];
    const bin = getGrid().start_min + getGrid().bin_min * Math.floor((minute - getGrid().start_min) / getGrid().bin_min);
    const rec = BAND_LOOKUP.get(MIN(bin));
    if (!rec) return ['band lookup: no bin ' + MIN(bin)];
    const nullish = x => x === null || x === undefined;
    const dec = x => Number.isInteger(Number(x)) ? String(Number(x)) : Number(x).toFixed(1);
    const shapes = (rec.shapes && typeof rec.shapes === 'object') ? rec.shapes : null;
    const pct = (rec.pct && typeof rec.pct === 'object') ? rec.pct : null;
    const shapesText = shapes
      ? ['ANY', 'BOX', 'V'].map(k => {
          if (nullish(shapes[k])) return k + ' —';
          const p = (pct && !nullish(pct[k])) ? ' (' + Number(pct[k]).toFixed(1) + '%)' : '';
          return k + ' ' + shapes[k] + p;
        }).join(' · ')
      : '—';
    return [
      'shapes ' + shapesText,
      'median ' + (nullish(rec.median_pts) ? '—' : dec(rec.median_pts) + ' pts'),
      'length ' + (nullish(rec.length_min) ? '—' : dec(rec.length_min) + ' min'),
      'up ' + (nullish(rec.up_pct) ? '—' : Number(rec.up_pct).toFixed(1) + '%'),
    ];
  }

  return { bandTipRows };
}
