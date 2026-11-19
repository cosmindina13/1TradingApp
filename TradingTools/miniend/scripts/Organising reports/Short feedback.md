

## -------- shared/anchors.py -------- 
 is not an event scanner or measurement engine. It measures what minute belongs to which section
 07:00 (anchor_minute=420) → section="07-09am_open"
    ---- Used in ----
 - report_start_of_hour.md  @TheHoleFile
    - ## 1. The anchor-tolerance ladder — the load-bearing result  @Opening
        - Check if price Opens UP and if its delayed +0-4mins
    - ## 2. Linking the coin flip to volume — the surviving form   @Opening
        - Checks if volumes is extra High, does this means Price goes Up?
        - Looks likes yes
    - ## 3. What happens after the event @PostOpening
        - basic metric if price countermoved after for +35min. HELD (<50%) | PARTIAL (50–99%) | FULL (≥100%)
    - ## 5. The pre-anchor padding (:45 → :00) @PreOpening
        - measure pre-anchor direction vs event direction agreement. padding AGREES with event direction | 07:00 | 11/17 (64.7%) |
    -  ## 6. Per-day raw rows ( The main table)
        - | date | event start | dir | move (pt) | dur | pad | agrees | first bar | vol ratio | wipe | grade |
        | 2026-07-30 | 07:07 | DOWN | 50.25 | 4m | DOWN | yes | DOWN | 0.8 | 84.1% | PARTIAL |


 - report_start_of_hour.md  @TheHoleFile
    - ## 1. Coverage
    - ## 2. Tolerance ladder, all six anchors
    - ## 5. Per-anchor detail
        - Same details as the main file. 


## Mentions: for report_start_of_hour.md
    -  | grade | does not print anything at ## 6. 
    -  ## 6. Per-day raw rows  should be in json or db not in the report
    - the table from ## 6. Per-day raw rows  should show % of each of its metrics insted of individual numbers for  each day
    - move (pt) should have a low average, medium average and high average in pt
    - same for dur, kinda the same for most measurments in that table, replace individual day measurments with averages and %, keep the real individual days in the json/ db format

    - ## 1. The anchor-tolerance ladder should be  restructured 
        - keep the + 0/2/4 but add average as well . i guess that it


report_start_of_hour_all_sections.md
    - main file should be adapted to all the sections insted tring to create a mini version for all sections



## -------- shared/consumption.py -------- 
    - Big tool 
    
 - event_1100_consumption.md  @TheHoleFile
    - is built with 'detect_event7' imports mechanics from  'consumption.py'
    ## 1. The two basic validations (asked for first) @LocalEvent
    ## 2. Outcome distribution @LocalEvent
    ## 3. Per session

TOO BIG,WILL COME BACK LATER 

1. Is event_1100_consumption.md fully built with consumption.py mechanics?

No (~75%) — it calls detect_event7() (which runs all 5 internal functions: find_wide_event, measure_wipe, grade_wipe, section_wipe, count_secondary_attempts, measure_event_geometry) and run_consumption.py manually computes the sensitivity ladders (min_minutes 20/25/30, max_lookback 15/25/40/60, min_attempt_pts 5/10).
2. Are mechanics inside consumption.py that are not used/printed inside event_1100_consumption.md?

The 6 public functions (the whole toolkit)
Function	Job
- find_wide_event
	locate the widest directional move in a search window
- measure_wipe
	how much of that move was given back (pts + %)
- grade_wipe
	bucket the wipe % → HELD (<50%) / PARTIAL (50–99%) / FULL (≥100%)
- section_wipe
	same, but measured against the pre-section extreme (section-wide)
- count_secondary_attempts
	did the move get consumed twice? (double-consumption)
- measure_event_geometry
	initial leg vs. what happened after (post-high/low/bars/drift)
- detect_event7	the orchestrator — runs all 5 above and returns one record


3. Can you use event_1100_consumption.md to deconstruct what each component of consumption.py does?

Yes — every core function in shared/consumption.py maps 1-to-1 to a section in event_1100_consumption.md:
find_wide_event + _origin_before 
→
→ §1 & §2 (start, peak, min, move) and §2d (max_lookback / min_minutes ladders)
measure_wipe + grade_wipe (HELD / PARTIAL / FULL) 
→
→ §1, §2, and wipe % / at / consumed / drift columns in §3
section_wipe (pre-11:00 extreme vs event peak) 
→
→ section / sect-wide (Y / .) in §1 and §3
count_secondary_attempts 
→
→ §2c and §2d (secondary-attempt threshold ladder)
measure_event_geometry 
→
→ §2b (Initial leg vs. what happens after it).

---------------------------------------


## -------- shared/coverage.py -------- 
 - Small Tool, used for measurment, not producing anything. Consolidation over all its veriaties. Thats about it 

## -------- shared/event_phase.py -------- @LargeEvent
 - Measures the large event with FLOW  / PRIMING  / SPIKE / POST / RESIDUAL 

 - 1-230pm.md — Chapter 3: Legs & Phase Decomposition :56-113
    ## 3. Legs & Phase Decomposition (covers this section)
     - ### Phase windows (fixed literal)
        - Basic, does each section happens? 
     - ### Phase outcome
        - Basic metrics
     - ### Phase sequence
        - Common Directions: DOWN → UP → DOWN → UP → DOWN | 6 |

## Mentions 
- I can we can try to export it to all sections. needs its own report to be easy to find in all sections.

## -------- shared/measurements.py --------
    Converts numbers into all the averages
        Quest, collect all the form of averages so they can live in one place
        Possible already done. 

## -------- shared/population.py --------
 - Import the data from all  20-day database table and mark usable_sessions

## -------- shared/price_normalizer.py --------
Got Removed -> measurment primitives have been move into measurements.py

## -------- shared/query.py --------
Renamed to query_market_features_30m and does the queries for market_features_30m

## -------- shared/returns.py --------
Build events from 12-1pm. Should be documented in:
E:\1TradingApp\TradingTools\miniend\scripts\12-1pm_open\Report  summery and notes 12-1pm.md

## -------- shared/smc_events.py --------

best report in 
11-12am_open/reports/event_1100_structures.md
should have my opinion in E:\1TradingApp\TradingTools\miniend\scripts\11-12am_open\Report  summery and notes 11-12am.md

## -------- shared/smc_structure.py --------
This is the orginal package

## -------- shared/spike_builder.py --------
The main tool

## -------- shared/spike_measurement.py --------
The interpretation of the dats from the main tool . measurment parameters 

## -------- shared/spike_recurrence.py --------
Default measurment parameters , Local tools are adapting it at each section so its techically not used. maybe keep since its the default template. 


## -------- shared/start_of_hour.py --------

Conflicted with other tools ,  it runs other tools ( I think)

Five measurements, per anchor per session:
 
EVENT	locate_event  
PADDING	measure_paddding  
COIN FLIP	measure_coin_flip  
AFTERMATH	measure_aftermath  

1. It reuses rather than reimplements (:37-42) — every piece is another shared tool: leg count → shared/zigzag.detect_zigzag countermove → shared/consumption.measure_wipe / grade_wipe event location → shared/consumption.find_wide_event volume join → shared/spike_recurrence.session_spikes

2. It documents its own weakness up front (:56-64): the coin flip has come back ~50% three separate times in this project (pooled spike direction 48.5%, BULL breaks 47.1%, consumption 86.0/82.8%). So it's labelled "a CONTROL, not a candidate edge", and the load-bearing outputs are named as leg-count distribution and aftermath.

3. It encodes a fixed bug you'd otherwise re-hit (:275-291) — the tercile-basis correction:


## -------- shared/structure.py --------
shared/structure.py is a library of pattern detectors, not a scanner and not a report generator. 

LegConfig + detect_legs (104) + bucket_by_start (146)
	Splits the window into legs — directional runs that only break after end_opp_bars opposite bars. Then buckets legs by START minute into exclusive zones, with overlap zones suppressed when an exclusive zone fires.
    	Live
BoxConfig + detect_boxes (259)
	drop → shelf → recover (flag/box) pattern. Shelf is a band, and it terminates at the first bar that breaks the band.	Live but section-locked to 09-10, parked at 
        LOW CONFIDENCE
RunConfig + detect_runs (199), filter_by_report_floor (191)	
    Sustained directional runs measured against a baseline close.
    	DEAD — 09-10 reimplemented it in tools/legs.py::detect_events/measure_session (the 15-tick set). Grep across all sections: zero users of RunConfig/detect_runs.

detect_legs is already window-agnostic — it is the closest thing to a universal structural primitive we have. Real coverage:

07-09 → uses zigzag + smc_events instead (different grammar, same job)
11-12 → smc_events.build_legs (pivot/leg grammar) + smc_structure (pyvsmc breaks)
12-1 → smc_events.build_legs
1-230 → has NO leg detector at all. It only calls event_phase.decompose. So there are four different leg engines for the same concept. structure.py is the only parameterised one.

WE need to unify all the leg measuerment tools

This is one proposed idea 

---
📋 Planning stack — where we are
The Organising reports/ folder holds the master plan. Ranked backlog from _shared_tool_usadge.md §7 (your "improve them" pipeline):

#	Move	Tool	Sections	Effort
0	← YOU ARE HERE — structure.py audit	—	09-10, 10-11	done (this)
1	Replace 3× hand-copied spike_minutes_by_date with imports	spike_measurement	10-11, 11-12, 12-1	Low
2	Wire window_registry into every run_section.py	window_registry	all 6	Low
3	Collapse 2× expected_timestamps copies	coverage	10-11	Very low
4	Merge 09-10 ≡ 1-230 renderer/parser (~600 dup lines)	new report_parts	2	Medium
5	Merge 8-function run_section.py stage machinery	new section_runner	2	Medium
6	Route SQL through query_feature_rows	—	—	WITHDRAWN
7	Replace local hour-move math with measure_hours	trend	07-09, 1-230	Medium
8	Adopt spike_builder in 1-230 (has none)	spike_builder	1-230	Medium
—	NEW from this audit: retire detect_runs + add test_structure.py
---


## -------- shared/trend.py --------

yes but right not i have 2 similar tools that do simmilar thinks but on a different itime intervals. Most of the measurments should be easely transferable and easely scaleble across the whole day, so they should be in shared tools and save their data in global_processed. should we not make a tool  that uses the same instruments for both 30min and 1h measurments and have a small layer that separates the 2 when needed ?  and are the diferences even that substancial? the one min difference sounds like a rounding error. would it not make sense to merge these 2 tools into one? 


## -------- shared/volume.py --------
Retired

## -------- shared/window_registry.py --------
Measures all the min in the day, makes sure they are insync, used by charttools/sections/registry.json 

## -------- shared/zigzag.py --------

The other sections use
 zigzag 
 structure.detect_legs (pivot-free leg segmentation) or
 smc_events.build_legs — three different leg engines again (zigzag / structure / smc_events), same concept, different algorithms.

 Well have to organise all the leg measurment tools, soon.


Comparing all LEG Measurment tools
--------------------------------------------------

The honest summary
zigzag vs structure = pivot-confirmed vs pivot-free. Same "leg" word, different splitting rule (genuine reversal vs N opposite bars).

smc_events vs pivot_separation = pyvsmc pivots vs own numpy pivots. Both alternating-pivot → extreme-to-extreme leg; the difference is who finds the pivots.

structure vs smc_events = the biggest split: structure never looks at pivots (runs until reversal), smc_events is entirely pivot-pair-driven.


---------------------- 
zigzag
## 1. Coverage
Short Intro
    - first bar UP
    - p vs 50% (idk what this is)
    !3 How often it reseted  | HELD | PARTIAL | FULL |
    - Covers full day

## 2. Tolerance ladder, all six anchors
    !1 using the same  | ±0m | ±2m | ±4m | (like  anchor.py does?)
    - chanses to happen at each interval 
    - covers all day

## 3. and 4. have been reaplced by -> 30min_map_prototype &  spike_measurements

## 5. Per-anchor detail
    - Chanses to give back for each event present
    - Covers all day

## 6. Limits
    - descripitons 


----------------------
structure.detect_legs

## 3. Legs & Phase
    !1 Measures if trend continues or direction changes
    !3 Measures when is likely to change diretion 
    - Measures 08:45–10:00 large events
        - How many
        - Start Early/ Late
        - All temporal measurments/ averages
        - All price size measurments 
        - DIrection Up/ DOWN

## phase — multi-leg detection, fixed-window buckets
    - Used to confirm if event has EVENT_1 + EVENT_2
    - Buckets: EVENT_1 10:00-10:24, EVENT_2 10:25-10:59, MIDDLE 10:10-10:40





----------------------
smc_events.build_legs

## 1. The two basic validations
    !2 Looks for BOX and V and LADDER

## 2. Market direction
    - determin if BOX direction
    - UP/ DOWN direction
    - NET difference at the end

## 3. Structure mix, and the BOX threshold ladder
    - idk, i think % for box to happen 
    - does legs happen -> what the max

## 4. Ladders — a count, not a label
    - Max same direction steps (by day)

## 5. Per-session detail
 The important one
    - Measures all BOX + V
    - Covers all day
    - UP/ DOWn
    - Movment in pts, 
    - pts measured in - and -%
    - Merdict = bear/ bull



----------------------
(local 11-12am) pivot_separation

event_1100_ladder_vs_pivots.md
### Pivot legs across the depth ladder
    !1 How often happens, how many up/Down, average price movment
## Pivot legs at depth=3, in time order
    - When it happens min by min , Up/ DOwn, pts value


event_1100_ladder
## Cross-day summary
    - All days
    - All the averages
    -  FLAT | CONFLICT | 
### Atom distribution
### Every named structure, in time order
    !2 structure shape
    - average start/ end 

### Full atom timeline
    - The important one containes all the metrics 



E:\1TradingApp\TradingTools\miniend\scripts\07-09am_open\reports\07-09am_large_event_french_market_v4.md
-------------------


## Pre-London scanner — 06:45–07:50 UTC
### Phase distribution
    - we should have something that measurs all of this, and we should integrate this into it, that way we have something that can describe the pre- hour opening event the 45:50 to fit with that the average time is for such a movment. something like :45 - (next hour): 10 should be quite a generouse window to capture both this movment and the opening event.

### Confidence distribution
    - same for this part, in term of measurments its probably nothing new but we can use it to unifie the terminology 

### Measurements @Save
    - should already have them in measurements 


### Post-peak stall — peak to sell bar @Save
    - i guess its a good metric


## A · Pre-peak — the run up
## B · Post-peak — the resolution
    - Is this an event? or  does it mention the Pre-peak of the  opening event?
    - or is it the main event for 7-9am?

## C · When each half happens

## D · Leg structure — how many moves, how big
- is our shared tool better then this? should we reaplce it with our shared tool?

## E · Per session — both halves combined
- is this the same information like in A and B?  | read | seems unique, mostly cosmetic 

## F · Per phase — both halves combined
- does it cover the main event? it doesn't say

## G · Event: the 07:16–07:19 spike (baseline 07:11–07:16)
 - Seems alright, short event, basic metrics
 - should be saved as event in general events .md

## H1 · What happened to every session
 -  sound like our 30min or 1h measurment but with different vocabulary, should consider rrmoving it if its the same.

 ## H2 · How long until it resolves
 - generic measurments of, the main event i assume

 ## H3 · Late resolutions and extra-long movements
  Not needed  anymore, wenow know what happens after this section

## H4 · Per session
 How is this different then A and B? is it a different event?

 ## Peak-time distribution (5-minute buckets)
  Can  be removed we have 5min measurments in shareed/ tools


After first revision
---------------------

    can we or do we have to import  count/mean/median/min/max block  into our shared tools? do we not have them ?  can we adapt them for any  similar sections after that?

  for Adjacent corrections, yes, its part of the restructuring names have changed and tool content so some measurments might have been moved in a different shared .py. 

  does H4 uses a different methatology for measurment or can we combine A, B and H4 into one table that contains all the metrics? 

  sure, fold h3 with h2

  remove F we have that information in other parts of the report

  we should remove E , might be kept in a json or db but we should keep only averages  not indivisual days

  remove D if its already avialable though shared tools. 

  we can keep C

  same with the E, table A and B should be stored in the json or db and only keep  count of  of each possible outcome and quantitive averages. but we we alrady have these measurments from shared tools, all we need is a script to truncate the information to recreated these tables .  




















