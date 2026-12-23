# 2026-11-26 — Lesson sheets (preview, prediction-shaped)

Session: 2026-11-26_NQ · source: `miniend/rules/INSTANCE-TABLE-v1.csv` (57 rows) · read-only preview · the report points here (`**Lesson:** <id|None>`), nothing is repeated there

## Summary
- sheets: 57 · verdicts: COMPLIED=25 · UNKNOWN=15 · VIOLATED=17

# 7-9am

### L-2026-11-26-T01 — V-REVERSAL
**Time:** 06:57 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Observation 1 · Trades #1, #2
**Event:** The opening pullback played out as the expected V shape; the trader shorted at 26220.0 and closed 30s later.
**Lesson:** Shorting the opening leg of the named V open and closing on the close followed the read with no deviation.
**Rule:** R-SESSION-02
**Cluster:** V-REVERSAL · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 13:00-14:30 | | A2 | trend-up |
| A3 | vwap_ticks=26.5;range_pos=28.2%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.91x |
| B3 | none | | B4 | 1-2 follow-through;chase=35t |
| C1 | ? | | C2 | in-trade(25.0,240.0,30,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T02 — V-REVERSAL
**Time:** 06:59 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Observation 1 · Trades #1, #2
**Event:** The trader went long at 26214.25 as the opening pullback ended and closed 140s later.
**Lesson:** Flipping long on the pullback with a short follow-through captured the upward build of the V open.
**Rule:** R-ENTRY-06
**Cluster:** V-REVERSAL · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 13:00-14:30 | | A2 | trend-up |
| A3 | vwap_ticks=-6;range_pos=28.9%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.9x |
| B3 | none | | B4 | 3-bar stabilized;chase=5t |
| C1 | ? | | C2 | in-trade(180.0,435.0,140,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T03 — -
**Time:** 07:03 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Observation 4 · Trades #1, #2, #3, #4, #5
**Event:** The trader went long at 26234.25 on a bullish read, but price kept falling and the trade closed 530s later in the red.
**Lesson:** A long entered on a bullish vibe against a falling tape ignored the actual direction, and the entry was a deliberate data-gathering experiment.
**Rule:** R-ENTRY-02
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-10.8;range_pos=34.8%;level=? | | A4 | mixed |
| B1 | agree | | B2 | 0.97x |
| B3 | none | | B4 | 1-2 follow-through;chase=17t |
| C1 | ? | | C2 | in-trade(560.0,15.0,530,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T04 — -
**Time:** 07:07 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Observation 4 · Trades #1, #2, #3, #4, #5
**Event:** The trader shorted at 26209.75 in an upward trend and closed 310s later, breakeven.
**Lesson:** Fading the uptrend at the range low without a bar-close and divergence confirmation left the short without a real edge.
**Rule:** R-ENTRY-07
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-25.1;range_pos=29.2%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.01x |
| B3 | none | | B4 | 1-2 follow-through;chase=17t |
| C1 | ? | | C2 | in-trade(90.0,310.0,310,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T05 — -
**Time:** 07:08 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Observation 4 · Trades #1, #2, #3, #4, #5
**Event:** The trader shorted at 26194.5 during the down phase and closed 65s later.
**Lesson:** Shorting with the down trend and short follow-through kept the trade on the side of the tape.
**Rule:** R-ENTRY-02
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=37.2;range_pos=21.7%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.05x |
| B3 | none | | B4 | 1-2 follow-through;chase=8t |
| C1 | ? | | C2 | in-trade(120.0,350.0,65,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T06 — -
**Time:** 07:12 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Trades #6
**Event:** The trader went long at 26178.0 in the down phase and closed 85s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=12.7;range_pos=16.2%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.63x |
| B3 | none | | B4 | 1-2 follow-through;chase=4t |
| C1 | ? | | C2 | in-trade(35.0,355.0,85,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T07 — V-REVERSAL
**Time:** 07:58 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Prediction #5 · Trades #7
**Event:** The trader longed the drop at 26222.0 expecting a V recovery, but price broke below the low and kept falling; the trade closed 685s later.
**Lesson:** The V-recovery call was wrong because price broke below the low and kept dropping, so the long needed the confirmed reversal, not the expected one.
**Rule:** R-ENTRY-10
**Cluster:** V-REVERSAL · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=25.6;range_pos=31.9%;level=? | | A4 | LH/LL |
| B1 | agree | | B2 | 1.58x |
| B3 | MFI<30 | | B4 | 3-bar stabilized;chase=1t |
| C1 | ? | | C2 | in-trade(440.0,355.0,685,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T08 — -
**Time:** 08:02 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Prediction #6 · Trades #8
**Event:** The trader longed at 26211.0 on the recovery read after the down event and closed 115s later.
**Lesson:** No lesson yet: the recovery prediction is still pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-15.6;range_pos=30.2%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.97x |
| B3 | MFI<30 | | B4 | 3-bar stabilized;chase=23t |
| C1 | ? | | C2 | in-trade(320.0,445.0,115,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T09 — -
**Time:** 08:10 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Prediction #7 · Trades #9, #10, #11
**Event:** The trader shorted at 26211.0 in the upward momentum and closed 50s later.
**Lesson:** No lesson yet: the V-at-08:10 prediction is still pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=7.2;range_pos=29.8%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.09x |
| B3 | none | | B4 | 1-2 follow-through;chase=19t |
| C1 | ? | | C2 | in-trade(140.0,485.0,50,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T10 — CHASE-ENTRY
**Time:** 08:15 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Prediction #7 · Trades #9, #10, #11
**Event:** The trader shorted at 26158.75 near the low and exited at entry 260s later.
**Lesson:** Shorting into the low against the up momentum, without a confirmed exhaustion close, flipped against the trader immediately.
**Rule:** R-ENTRY-10
**Cluster:** CHASE-ENTRY · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=-0.9;range_pos=13.8%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.47x |
| B3 | MFI<30 | | B4 | closed;chase=45t |
| C1 | ? | | C2 | in-trade(270.0,15.0,260,Entry) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T11 — -
**Time:** 08:16 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Prediction #7 · Trades #9, #10, #11
**Event:** The trader longed at 26171.5 and closed 5s later.
**Lesson:** No lesson yet: the V-at-08:10 prediction is still pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=-35;range_pos=18.2%;level=? | | A4 | mixed |
| B1 | agree | | B2 | 1.01x |
| B3 | none | | B4 | closed;chase=45t |
| C1 | ? | | C2 | in-trade(180.0,180.0,5,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T12 — CHOP-OVERTRADE
**Time:** 08:17 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Observation 8 · Trades #12, #13, #14, #15, #16, #17
**Event:** After the correct 08:14 WAIT read, price chopped inside 26154-26196; the trader shorted 26182.25 into that chop and closed on the close 200s later for a small win.
**Lesson:** The short after the correct WAIT still finished green, but closing on the close gave back most of the favourable move, so the chop short needed a defined target instead of an open hold.
**Rule:** R-ENTRY-03|R-MGMT-05
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=6.8;range_pos=17.6%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.19x |
| B3 | none | | B4 | 1-2 follow-through;chase=5t |
| C1 | ? | | C2 | in-trade(10.0,220.0,200,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T13 — CHOP-OVERTRADE
**Time:** 08:19 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Observation 8 · Trades #12, #13, #14, #15, #16, #17
**Event:** Price was still chopping inside the 08:14-08:31 range after the correct WAIT read; the trader bought 26196.0 near the top of the chop and closed 140s later with a loss.
**Lesson:** Buying a chop bounce without a bar closing against the down tape turned the entry into a fade of the tape, so the confirm gate was the missing step.
**Rule:** R-ENTRY-02
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=-12.3;range_pos=20.1%;level=? | | A4 | mixed |
| B1 | agree | | B2 | 1.05x |
| B3 | none | | B4 | 1-2 follow-through;chase=32t |
| C1 | ? | | C2 | in-trade(220.0,5.0,140,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T14 — CHOP-OVERTRADE
**Time:** 08:21 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Observation 8 · Trades #12, #13, #14, #15, #16, #17
**Event:** Inside the same 08:14-08:31 chop, the trader bought 26194.0 in the middle of the range and closed 230s later for a near-flat loss.
**Lesson:** The long in the middle of the chop gave back its favourable move and ended a small loss, so chop longs need a defined target taken at the range edge, not a hold through the middle.
**Rule:** R-ENTRY-05
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-18.4;range_pos=24.4%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.82x |
| B3 | none | | B4 | 1-2 follow-through;chase=25t |
| C1 | ? | | C2 | in-trade(305.0,210.0,230,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T15 — CHOP-OVERTRADE
**Time:** 08:23 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Observation 8 · Trades #12, #13, #14, #15, #16, #17
**Event:** The chop held its 08:14-08:31 range after the correct WAIT read, and the trader bought 26190.5, then held the long for 605s into the down leg and closed with a deep loss.
**Lesson:** The chop long was held through the whole down leg instead of being time-stopped, so a small adverse move became the session's deepest drawdown.
**Rule:** R-MGMT-03|R-ENTRY-02
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-13.6;range_pos=21.9%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.87x |
| B3 | none | | B4 | closed;chase=11t |
| C1 | ? | | C2 | in-trade(570.0,170.0,605,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T16 — CHOP-OVERTRADE
**Time:** 08:29 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Observation 8 · Trades #12, #13, #14, #15, #16, #17
**Event:** Price made its chop low near 26172 after the correct 08:14 WAIT read; the trader bought 26172.5 late in the move and closed 95s later with a win.
**Lesson:** The long caught the bottom of the chop and paid, but the entry chased the move, so the same read taken on the bar close is the repeatable version.
**Rule:** R-ENTRY-08|R-ENTRY-01
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=-23.9;range_pos=18.5%;level=? | | A4 | mixed |
| B1 | agree | | B2 | 1.03x |
| B3 | none | | B4 | mid-bar;chase=44t |
| C1 | ? | | C2 | in-trade(40.0,260.0,95,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T17 — CHOP-OVERTRADE
**Time:** 08:31 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Observation 8 · Trades #12, #13, #14, #15, #16, #17
**Event:** The 08:14-08:31 chop turned up at the end of the range; the trader shorted 26180.5 against that up move and closed 250s later with a loss, never in profit.
**Lesson:** Shorting into an up phase with no bar closing against it never went the trader's way, so fading the tape without that close was the whole mistake.
**Rule:** R-ENTRY-03
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=13.7;range_pos=18.0%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.01x |
| B3 | none | | B4 | closed;chase=6t |
| C1 | ? | | C2 | in-trade(370.0,0.0,250,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T18 — -
**Time:** 08:33 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Trades #18
**Event:** The trader longed at 26188.75 in the up phase and closed 45s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-18.3;range_pos=23.5%;level=? | | A4 | HH/HL |
| B1 | diverge | | B2 | 1.02x |
| B3 | none | | B4 | 1-2 follow-through;chase=36t |
| C1 | ? | | C2 | in-trade(35.0,525.0,45,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T19 — -
**Time:** 08:36 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Trades #19
**Event:** The trader longed at 26212.0 in the up phase and closed 85s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-22.6;range_pos=31.4%;level=? | | A4 | HH/HL |
| B1 | diverge | | B2 | 0.97x |
| B3 | none | | B4 | 1-2 follow-through;chase=33t |
| C1 | ? | | C2 | in-trade(15.0,345.0,85,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T20 — -
**Time:** 08:38 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Trades #20
**Event:** The trader shorted at 26239.25 in the up phase and closed 75s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-24.8;range_pos=40.3%;level=? | | A4 | HH/HL |
| B1 | diverge | | B2 | 1.08x |
| B3 | MFI>70 | | B4 | 1-2 follow-through;chase=25t |
| C1 | ? | | C2 | in-trade(265.0,165.0,75,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T21 — -
**Time:** 08:41 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Trades #21
**Event:** The trader longed at 26222.75 in the down phase and closed 120s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-down |
| A3 | vwap_ticks=0.2;range_pos=32.7%;level=? | | A4 | LH/LL |
| B1 | diverge | | B2 | 0.99x |
| B3 | MFI>70 | | B4 | 1-2 follow-through;chase=5t |
| C1 | ? | | C2 | in-trade(5.0,425.0,120,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T22 — -
**Time:** 08:45 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Prediction #9 · Trades #22, #23, #24
**Event:** The trader shorted at 26233.5 in the up phase and closed 585s later.
**Lesson:** No lesson yet: the 08:44 direction-change prediction is still pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-11.8;range_pos=37.7%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.03x |
| B3 | MFI>70 | | B4 | closed;chase=19t |
| C1 | ? | | C2 | in-trade(580.0,0.0,585,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T23 — -
**Time:** 08:49 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Prediction #9 · Trades #22, #23, #24
**Event:** The trader shorted at 26296.5 in the up phase and closed 370s later.
**Lesson:** No lesson yet: the 08:44 direction-change prediction is still pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=10.4;range_pos=58.4%;level=? | | A4 | mixed |
| B1 | agree | | B2 | 0.88x |
| B3 | MFI>70 | | B4 | 1-2 follow-through;chase=3t |
| C1 | ? | | C2 | in-trade(350.0,245.0,370,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T24 — -
**Time:** 08:55 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Prediction #9 · Trades #22, #23, #24
**Event:** The trader longed at 26308.75 in the up phase and closed 530s later.
**Lesson:** No lesson yet: the 08:44 direction-change prediction is still pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=6.2;range_pos=61.1%;level=? | | A4 | HH/HL |
| B1 | diverge | | B2 | 0.86x |
| B3 | none | | B4 | 1-2 follow-through;chase=16t |
| C1 | ? | | C2 | in-trade(390.0,165.0,530,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T25 — CHOP-OVERTRADE
**Time:** 08:57 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Observation 10 · Trades #22, #23, #24, #25
**Event:** After the 08:33 clean read and the 08:44 note on bad direction anticipation, the trader sold the top of the chop at 26294.0 and the short hit Target1 5s later for a clean win.
**Lesson:** The short sold the top of the chop and paid to target, so the read was right and the only fix is entering it earlier instead of chasing it.
**Rule:** R-ENTRY-08|R-ENTRY-03
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 7-9am | | A2 | trend-up |
| A3 | vwap_ticks=-37.1;range_pos=61.8%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.21x |
| B3 | none | | B4 | 1-2 follow-through;chase=52t |
| C1 | ? | | C2 | in-trade(420.0,600.0,5,Target1) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B01 — -
**Time:** 06:48 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Observation 1 · Trades #1, #2
**Event:** The trader deferred the 7am opening call to 06:55, expecting a V-shape opening with a 40-60% give-back.
**Lesson:** No lesson yet: the observation deferred the call, so no prediction was committed.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B02 — -
**Time:** 06:55 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Prediction #2
**Event:** The prediction was a V-shape open with a 40-60% give-back followed by an upward build.
**Lesson:** No lesson yet: the outcome is pending and will be scored after 07:00.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B03 — V-REVERSAL
**Time:** 06:55 UTC | **Window:** 7-9am | **Verdict:** COMPLIED
**Related:** Prediction #3 · Trades #1, #2
**Event:** The V-open prediction (short the range, flip long) was confirmed; price made a V with a 07:01 high and OBV/MFI agreed.
**Lesson:** The V-open prediction was confirmed by the 07:01 high and OBV/MFI agreement, so the named-event read held.
**Rule:** R-SESSION-02
**Cluster:** V-REVERSAL · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B04 — -
**Time:** 06:55 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Observation 4 · Trades #1, #2, #3, #4, #5
**Event:** The observation block was N/A with no text supplied.
**Lesson:** No lesson yet: no observation text was supplied for this block.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B05 — V-REVERSAL
**Time:** 07:59 UTC | **Window:** 7-9am | **Verdict:** VIOLATED
**Related:** Prediction #5 · Trades #7
**Event:** The V-recovery long prediction failed; price broke below the low and kept dropping.
**Lesson:** The V-recovery prediction was wrong because price broke below the low and never recovered, so the long needed the confirmed reversal.
**Rule:** R-ENTRY-10
**Cluster:** V-REVERSAL · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B06 — -
**Time:** 08:02 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Prediction #6 · Trades #8
**Event:** The prediction was that the downward event was over and the trader should go long for recovery.
**Lesson:** No lesson yet: the outcome is pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B07 — -
**Time:** 08:10 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Prediction #7 · Trades #9, #10, #11
**Event:** The prediction was upward momentum with a possible V at 08:10, waiting until 08:11.
**Lesson:** No lesson yet: the outcome is pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B08 — -
**Time:** 08:18 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Observation 8 · Trades #12, #13, #14, #15, #16, #17
**Event:** The 08:18 observation logged a correct WAIT at 08:14, an early exit at 08:12:26, and a wrong-direction short at 08:15:37.
**Lesson:** The WAIT at 08:14 was correct, but the early exit and the wrong-direction short show the exit read was less reliable than the entry read.
**Rule:** R-MGMT-01
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B09 — -
**Time:** 08:44 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Prediction #9 · Trades #22, #23, #24
**Event:** The prediction was a direction change at 08:44 with a short if the market stayed chopped until 08:48.
**Lesson:** No lesson yet: the outcome is pending.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B10 — CHOP-OVERTRADE
**Time:** 08:44 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Observation 10 · Trades #22, #23, #24, #25
**Event:** The 08:44 observation logged many trades and many mistakes in the chop phase, with a bad rate of direction anticipation.
**Lesson:** The chop phase was hard to predict and the rate of direction anticipation was bad, so the trader should have waited for a cleaner setup.
**Rule:** -
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B11 — -
**Time:** 08:44 UTC | **Window:** 7-9am | **Verdict:** UNKNOWN
**Related:** Observation 11 · Trades #22, #23, #24, #25
**Event:** The 08:44 observation logged a terrible day with the expected market reset not happening and recuperation only after 09:00.
**Lesson:** The expected market reset did not happen, so the trader should have waited for the actual reset signal rather than forcing entries.
**Rule:** R-SESSION-03
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

# 9-10am

### L-2026-11-26-T26 — WAIT-CORRECT
**Time:** 09:04 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Observation 12 · Trades #26, #27
**Event:** The trader longed at 26246.5 at the bottom and closed 5s later at target.
**Lesson:** Waiting a minute at the bottom and waiting for the MFI+OBV flicker before going long turned the dangerous section into a clean win.
**Rule:** R-ENTRY-06
**Cluster:** WAIT-CORRECT · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | mixed |
| A3 | vwap_ticks=-23.9;range_pos=40.9%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.99x |
| B3 | MFI<30 | | B4 | 1-2 follow-through;chase=3t |
| C1 | ? | | C2 | in-trade(50.0,600.0,5,Target1) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T27 — WAIT-CORRECT
**Time:** 09:11 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Observation 12 · Trades #26, #27
**Event:** The trader longed at 26240.0 and closed 160s later.
**Lesson:** The 09:03 observation confirmed the MFI+OBV flicker read, so the long on the reverse move of the box event held.
**Rule:** R-ENTRY-06
**Cluster:** WAIT-CORRECT · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=-3.4;range_pos=38.8%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.92x |
| B3 | none | | B4 | 1-2 follow-through;chase=5t |
| C1 | ? | | C2 | in-trade(60.0,415.0,160,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T28 — -
**Time:** 09:19 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Observation 13 · Trades #27, #28, #29
**Event:** The trader longed at 26215.0 and closed 30s later.
**Lesson:** The 09:07 read called a liquidity dump and a wait, so the 09:19 long went in before that read had resolved.
**Rule:** R-ENTRY-06
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-down |
| A3 | vwap_ticks=-22;range_pos=31.0%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.97x |
| B3 | none | | B4 | closed;chase=16t |
| C1 | ? | | C2 | in-trade(170.0,190.0,30,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T29 — -
**Time:** 09:21 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Observation 13 · Trades #27, #28, #29
**Event:** The trader shorted at 26205.0 and closed 160s later.
**Lesson:** The 09:07 observation read dying upward momentum with high MFI, so the short followed the liquidity-dump read.
**Rule:** R-ENTRY-03
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-down |
| A3 | vwap_ticks=46.6;range_pos=22.5%;level=? | | A4 | mixed |
| B1 | agree | | B2 | 0.98x |
| B3 | none | | B4 | 1-2 follow-through;chase=41t |
| C1 | ? | | C2 | in-trade(50.0,480.0,160,Stop1) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T30 — CHOP-OVERTRADE
**Time:** 09:23 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Observation 14 · Trades #27, #28, #29, #30
**Event:** The trader longed at 26185.5 in the down phase and closed 235s later.
**Lesson:** The 09:11 observation read the down move losing momentum, so the long on the bounce followed the chop read.
**Rule:** R-ENTRY-06
**Cluster:** CHOP-OVERTRADE · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-down |
| A3 | vwap_ticks=-19.9;range_pos=21.4%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.08x |
| B3 | none | | B4 | 1-2 follow-through;chase=25t |
| C1 | ? | | C2 | in-trade(75.0,365.0,235,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T31 — CHASE-ENTRY
**Time:** 09:27 UTC | **Window:** 9-10am | **Verdict:** VIOLATED
**Related:** Observation 16 · Trades #28, #29, #30, #31, #32
**Event:** The trader shorted at 26200.25 in the up phase and exited at entry 350s later.
**Lesson:** The 09:15 observation said to wait for clear downward momentum, so the short into the up phase contradicted that read.
**Rule:** R-ENTRY-03
**Cluster:** CHASE-ENTRY · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=16.2;range_pos=23.2%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.89x |
| B3 | none | | B4 | closed;chase=13t |
| C1 | ? | | C2 | in-trade(305.0,85.0,350,Entry) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T32 — -
**Time:** 09:29 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Observation 16 · Trades #28, #29, #30, #31, #32
**Event:** The trader longed at 26213.25 in the up phase and closed 345s later.
**Lesson:** The 09:15 observation expected the upward momentum to continue, so the long followed the read.
**Rule:** R-ENTRY-02
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=-15;range_pos=28.0%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.08x |
| B3 | none | | B4 | closed;chase=11t |
| C1 | ? | | C2 | in-trade(170.0,170.0,345,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T33 — -
**Time:** 09:30 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Trades #33
**Event:** The trader shorted at 26204.75 in the up phase and closed 140s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=2.1;range_pos=26.6%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.81x |
| B3 | none | | B4 | 1-2 follow-through;chase=7t |
| C1 | ? | | C2 | in-trade(5.0,220.0,140,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T34 — -
**Time:** 09:32 UTC | **Window:** 9-10am | **Verdict:** VIOLATED
**Related:** Trades #34
**Event:** The trader longed at 26205.5 in the up phase and closed 40s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=-5.1;range_pos=25.7%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.83x |
| B3 | none | | B4 | 3-bar stabilized;chase=6t |
| C1 | ? | | C2 | in-trade(320.0,210.0,40,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T35 — -
**Time:** 09:36 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Trades #35
**Event:** The trader longed at 26220.25 in the up phase and closed 80s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=-22.9;range_pos=33.4%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 1.05x |
| B3 | MFI>70 | | B4 | 1-2 follow-through;chase=23t |
| C1 | ? | | C2 | in-trade(35.0,335.0,80,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T36 — -
**Time:** 09:38 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Trades #36
**Event:** The trader shorted at 26231.75 in the up phase and closed 75s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=-0;range_pos=35.7%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.97x |
| B3 | MFI>70 | | B4 | 3-bar stabilized;chase=3t |
| C1 | ? | | C2 | in-trade(45.0,420.0,75,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T37 — -
**Time:** 09:41 UTC | **Window:** 9-10am | **Verdict:** VIOLATED
**Related:** Trades #37
**Event:** The trader longed at 26225.5 in the down phase and closed 55s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-down |
| A3 | vwap_ticks=-7.2;range_pos=31.3%;level=? | | A4 | mixed |
| B1 | agree | | B2 | 1.23x |
| B3 | none | | B4 | 1-2 follow-through;chase=22t |
| C1 | ? | | C2 | in-trade(185.0,35.0,55,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T38 — -
**Time:** 09:47 UTC | **Window:** 9-10am | **Verdict:** VIOLATED
**Related:** Trades #38
**Event:** The trader shorted at 26216.25 in the down phase and closed 75s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-down |
| A3 | vwap_ticks=-17.3;range_pos=32.4%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.77x |
| B3 | none | | B4 | 3-bar stabilized;chase=27t |
| C1 | ? | | C2 | in-trade(915.0,35.0,75,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T39 — -
**Time:** 09:48 UTC | **Window:** 9-10am | **Verdict:** VIOLATED
**Related:** Trades #39
**Event:** The trader shorted at 26225.75 in the up phase and closed 70s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=7.5;range_pos=32.7%;level=? | | A4 | mixed |
| B1 | diverge | | B2 | 0.76x |
| B3 | none | | B4 | 3-bar stabilized;chase=7t |
| C1 | ? | | C2 | in-trade(725.0,225.0,70,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-T40 — -
**Time:** 09:55 UTC | **Window:** 9-10am | **Verdict:** COMPLIED
**Related:** Trades #40
**Event:** The trader shorted at 26250.5 in the up phase and closed 70s later.
**Lesson:** No lesson yet: no linked block to score the read against.
**Rule:** -
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | 9-10am | | A2 | trend-up |
| A3 | vwap_ticks=-12.5;range_pos=41.9%;level=? | | A4 | HH/HL |
| B1 | agree | | B2 | 1.06x |
| B3 | none | | B4 | 3-bar stabilized;chase=1t |
| C1 | ? | | C2 | in-trade(230.0,720.0,70,Close) |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B12 — WAIT-CORRECT
**Time:** 09:03 UTC | **Window:** 9-10am | **Verdict:** UNKNOWN
**Related:** Observation 12 · Trades #26, #27
**Event:** The 09:03 observation logged waiting 1 minute at the bottom and waiting for the MFI+OBV flicker before going long.
**Lesson:** Waiting at the bottom and waiting for the MFI+OBV flicker before entering long turned the dangerous section into a clean win.
**Rule:** R-ENTRY-06
**Cluster:** WAIT-CORRECT · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B13 — WAIT-CORRECT
**Time:** 09:07 UTC | **Window:** 9-10am | **Verdict:** UNKNOWN
**Related:** Observation 13 · Trades #27, #28, #29
**Event:** The 09:07 observation read dying upward momentum with high MFI and a plausible liquidity dump.
**Lesson:** The WAIT at 09:07 with high MFI and dying upward momentum was correct, as the 09:08:45 dump confirmed the read.
**Rule:** R-ENTRY-03
**Cluster:** WAIT-CORRECT · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B14 — WAIT-CORRECT
**Time:** 09:11 UTC | **Window:** 9-10am | **Verdict:** UNKNOWN
**Related:** Observation 14 · Trades #27, #28, #29, #30
**Event:** The 09:11 observation read the down move losing momentum but flagged the market as already in the choppy section.
**Lesson:** The WAIT at 09:11 was correct, as the down move was losing momentum and waiting avoided a short that the bounce would have wiped.
**Rule:** R-ENTRY-03
**Cluster:** WAIT-CORRECT · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B15 — -
**Time:** 09:11 UTC | **Window:** 9-10am | **Verdict:** UNKNOWN
**Related:** Observation 15 · Trades #27
**Event:** The 09:11 observation logged a chop + zig-zag pattern read that led to a long, held longer than planned.
**Lesson:** The chop + zig-zag pattern read paid off because patience held the position, but the full move was left uncaptured by holding too long.
**Rule:** R-MGMT-02
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

### L-2026-11-26-B16 — CHASE-ENTRY
**Time:** 09:15 UTC | **Window:** 9-10am | **Verdict:** UNKNOWN
**Related:** Observation 16 · Trades #28, #29, #30, #31, #32
**Event:** The 09:15 observation said no V event was expected and the trader would wait for clear downward momentum.
**Lesson:** The WAIT at 09:15 was correct so far, but the chase risk was high once the price had moved.
**Rule:** R-ENTRY-08
**Cluster:** CHASE-ENTRY · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

# post-session

### L-2026-11-26-B17 — -
**Time:** N/A UTC | **Window:** post-session | **Verdict:** UNKNOWN
**Related:** Observation 17
**Event:** The observation logged entering on a bullish vibe, price going down, and recovering with the same vibe logic.
**Lesson:** The bullish vibe was contradicted by price, so the entry violated trend alignment, but the recovery from the actual tape direction was the correct follow-through.
**Rule:** R-ENTRY-02
**Cluster:** - · recurrence 1 · open

| facet | value | | facet | value |
|---|---|---|---|---|
| A1 | ? | | A2 | ? |
| A3 | ? | | A4 | ? |
| B1 | ? | | B2 | ? |
| B3 | ? | | B4 | ? |
| C1 | ? | | C2 | ? |
| C3 | ? | | C4 | ? |

