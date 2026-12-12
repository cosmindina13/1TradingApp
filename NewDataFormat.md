


Your three questions:

1. Do we have to re-test every qualified script in the section? No — and that's by design. No existing table is read or modified; bars_1sec/5sec/15sec/1min and l2_snapshots are byte-identical. The verification that is needed is the ETL's own: --check on the section (cheap) plus the row-count/date-coverage check I already ran. If a bars table had changed, then yes — full section re-test. It didn't.

2. What do the rows represent? Two distinct things, not one:

side 2 = the trade tape. Price + size + aggressor. This is time & sales — every actual print.
side 5 = cumulative volume. Price 0, volume rising monotonically (2,488,638 → 2,493,826 on 11-24; 4,459,017 → 4,468,140 on 11-26). A running session total, emitted paired 1:1 with each print.
3. Why would NT add them, and how do we use them? NinjaTrader's replay export writes the tape for the chart's Time & Sales panel and a cumulative-volume marker so the platform can reconstruct volume without summing ticks. We currently derive volume by summing quote sizes — which is an approximation. With side 5 we get the authoritative running total, and with side 2 we get real aggressor flow.

Uses, in order of value:

Delta / aggressor imbalance per bar (buy vs sell prints) — the one thing bars can never tell you
Volume-at-price without tick reconstruction
Cross-check on bars_1min volume: side-5 deltas should equal the bar's volume. Any mismatch is a pipeline bug detector.
That last one is why I'd keep it even if no report uses it yet — it's a free integrity check on the bars path.


So the corrected answer to "what are they / why / how to use":

side	what it is	why NT writes it	how we use it
2	real trade print — price + size + aggressor	the Time & Sales panel	delta / aggressor imbalance per bar, volume-at-price — the thing bars can never show
5	sequence index (+1 per record)	deterministic ordering when timestamps tie	tiebreaker for same-timestamp prints; a stable row id






















