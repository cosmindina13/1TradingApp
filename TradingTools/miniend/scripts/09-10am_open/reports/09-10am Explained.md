Your questions, answered
2a. 09:00–09:10 shape — is it in 7-9am? Is it identical?
No, and no. It's section-local to 09-10am (tools/event_0900_0910_patterns.py), not in shared/. 07-09am has no shape table at all — its §7c is a start-time distribution (which clock minute the event fired), which is a different measurement. So "is it identical?" — there's nothing to be identical to. This is the strongest candidate for promotion to shared, because 10-11am, 11-12am, 12-1pm, 1-230pm all have an opening hour and none of them can classify shape.

2c. What does COMPLETE mean?
build_event_data.py:231 — COMPLETE = observed bars ≥ EXPECTED_BARS for that module. It's a data-coverage flag, nothing to do with the market. MISSING_DATA = source returned no bars; NO_SURGE = bars present but no surge detected. So "COMPLETE" means "we had all the 15-second bars", not "the pattern completed". The label is misleading and should be renamed (e.g. BARS_OK).

2d. London-open engine — when do buy/sell peak?
Peak minute: 09:00 (4 sessions), then 09:05/09:06 (2 each). 17/17 have a post-open peak.
Sell bar: 09:00 (2), 09:30 (2), then a long tail to 09:30.
Confirmed fade (peak + terminated sell scan): 11/17 = 64.7%.
The report's own warning is the important part: "a post-open peak is NOT an event — every complete session has one." Read 64.7%, not 100%.

3a. 09:15–10:00 structure — large event / direction / when it resets
A_TREND_CONTINUATION 11 (64.7%) vs B_CHOP_RECOVERY_DROP 6 (35.3%)
Final-drop timing clusters hard at 09:50 (8/17 = 47.1%), then 09:55 (4). That's the "reset" you're asking about — but the report explicitly says it's not a fixed rule.
Direction is in 3d: UP 13 / DOWN 14 legs.
3c. Phase classifier — does it happen early or late?
EARLY_LEG 12 (70.6%) vs LATE_LEG 5 (29.4%) — early, clearly. But note the caveat: 66 legs total, and a session can hold several of the same class, so these are leg counts not session counts.

3d. Sustained legs — up/down
27 legs / 17 sessions (1.59 each) · UP 13 / DOWN 14. Baseline-relative (distance from 09:00 close), not the same as 3c's 20-tick leg-relative set. The report is emphatic: never add or average them.

4. 09:19 Drop — local event?
Yes — BIG 7 (41.2%), NONE 6, SMALL 3, MODERATE 1. Range NARROW 11 (64.7%). Aftermath MIXED 8. It's a named local threshold, not a shared detector.

6. Cross-event — does trend continue after the opening?
The table is descriptive co-occurrence only — CONTINUATION→A_TREND_CONTINUATION = 5 is the top cell, but the report states plainly it is not a conditional prediction table and has not been tested for outcomes. So: we cannot yet say the trend continues. That's the honest answer.

7. Parked — on-demand?
Agreed, and the report already demotes it (Spearman 0.0976 ≈ noise). Move to an on-demand tool.

8. Consumption — has everything been given back?
HELD 5 / PARTIAL 5 / FULL 5 of 15 graded (2 ungraded: NO_WIDE_EVENT). So it's a genuine three-way split — no single answer.

9. Post-window resolution — how did the first half end?
RESOLVED_UP 8 / RESOLVED_DOWN 6 / CHOPPED 1 / NO_PEAK 2. Median time to resolve 4 min after 09:35.

10. Per-session roster — the important table
Correct, and it's the only place the joint outcome is visible per date. It should stay per-session, not averaged — averaging destroys the only row-level view you have.