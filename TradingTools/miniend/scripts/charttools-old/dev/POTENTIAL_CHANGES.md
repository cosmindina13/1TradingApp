# Potential changes — revisit after the other sections are wired

Not bugs. Deliberate choices made on 07-09am that may need revisiting once
07-09am's UI is copied to the other five sections.

## 1. Volume dots carry no price evidence (by definition)

The orange spike dots are volume-only: the cross-day hour-slot rule flags
`volume >= 2x` the same clock minute on other days. Price is never consulted.

Measured on 07-09am (247 spike minutes, 17 sessions, 06:45-09:15):

| | median bar range |
|---|---|
| at spike minutes | 61.0 ticks |
| elsewhere | 37.0 ticks |
| ratio | **1.65x** |

So price expansion is real but weaker and noisier than the volume signal.
If the other sections show the same 1.5-1.7x pattern, consider a measured
price-expansion dot (bar range >= 1.5x that minute's cross-day median) as a
second colour, so volume spikes without price evidence are visually distinct.

## 2. The 09:00-09:15 buffer has spikes but no family dots

Family dots (BOTH / VOL_ONLY / PRICE_ONLY) come from `findings/07-09am_scan.json`
clusters, and the scan itself only measured 07:00-09:00. Widening the chart
window does not widen the scan. If the buffer is wanted on every section, the
section scanner needs a widened window — a data job, not a chart job.

## 3. AVG pane shows recurrence only (>=2 sessions)

A single-session dot layer was tried and reverted: it covered 135 of 151
minutes and read as a rendering bug. If a section is genuinely quiet, its AVG
pane will look empty outside the recurring minutes. A recurrence/all toggle in
the pane menu is the right answer if that becomes a problem.

## 4. Artifact bands are excluded by decision

The 07:00/08:00 round-hour bands (kind `artifact`) are not drawn on 07-09am —
they only added clutter, and the honest cross-day rule already shows the round
hours fire ~0-1/17. Other sections may want them as a control; the filter is
one line in `clock_bands()`.