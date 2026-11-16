
Well thse reports sure are unrefined and most of the data should have been left in the .json or be refined before been placeed into a report.

-----------------------------------------
From E:\1TradingApp\TradingTools\miniend\scripts\11-12am_open\reports\event_1100_consumption.md
This report is good, most information is relevant, no need to change for now. 

## 1. The two basic validations (asked for first)
 $Event 
    -  **middle_event**  ≥20 min in 10:40–12:00
    - Can extend boyond **section_wide_event** by 12:45

## 2. Outcome distribution

    - Consumtion of the **middle_event**
    - ### Direction
    - ### Timing and size (descriptive, n small)

## 2b. Section-2 filters — averages across sessions
    - Variation of starting time for **middle_event**

### Initial leg vs. what happens after it

## 2c. Does it happen ONCE, or twice? (double consumption)
#### How much do the secondary moves contribute?


## 2d. Sensitivity ladders — the only free parameters
### `min_minutes` — how long a move must last to be a middle_event
### `max_lookback` — how far back the origin may sit
### secondary-attempt thresholds


## 2e. What is stable, and what is not
### how much is a retry worth? (the weakest number in this report)


## 3. Per session
    - Most important table, also the most likely to be moved in the json as the db expands


-----------------------------------------
From E:\1TradingApp\TradingTools\miniend\scripts\11-12am_open\reports\event_1100_ladder.md
Definatly all this data should be in the .json not in the final report. 

What is should be kept in this report are :

## What this tool measures
## Cross-day summary

ANd keep only one example of 
### Atom distribution
### Named structures
<details><summary>Every named structure, in time order</summary> format it with  ' ### ' 
### Full atom timeline

 keep only one example in the main report, is useful to resquest information in the moment, but not useful to read each day. keep  the summary and one example and let the user request other days if he needs them. clean the report/ script that make it and delete all the individual days



-----------------------------------------
E:\1TradingApp\TradingTools\miniend\scripts\11-12am_open\reports\event_1100_ladder_BASELINE.md

looks identical with event_1100_ladder.md, what the point of this report? retire it and its script of does not provide anything unique


-----------------------------------------
E:\1TradingApp\TradingTools\miniend\scripts\11-12am_open\reports\event_1100_ladder_vs_pivots.md

Same as before, every day is been printed  insted of been ket inside the json until requested. 
Also there are mentions of external tools and methods like zigzag-indicator. is this the precoursor for out shared spike measurment tool ? 

oooo.... this is box mesurment tool, i've been looking for this . we should have have different variations that try to measure boxes across the sections .

obviously, only one example should be kept in the report.

This tools should be mention along side with the other box measurment tools. after one more section we will return and finally address it and see which one is worth keeping, this one looks way more complex though. 



-----------------------------------------
E:\1TradingApp\TradingTools\miniend\scripts\11-12am_open\reports\event_1100_ladder_vs_pivots.md

Good tool, seems like  by this section most tools have been created and more stime was spent into refining them. COuld consider it as template for improving our Global opening hours tool. 

## The four phases
 $Event
   - the 4 stages of the event 

## Cumulative walk — the main result
   - Fluctuation in % of each stage

## Final outcome distribution
    - Final price in % at the end of the event

## Raw points, for checking
    - Final price in points at the end of the event

## Direction counts
    - direction for price to go at each stage 

## Average percentage per phase
    - averages for each stage 

## Stage 1 — up/down per session
    - Table with Direction only, for each day



-----------------------------------------
E:\1TradingApp\TradingTools\miniend\scripts\11-12am_open\reports\event_1100_smc.md

I remember this one, is it not a global/ shared tool right now?

Same like the rest, only one example is needed, al the other should un the the .json. 

Should look into if this has been used in one of our global tools 


-----------------------------------------
E:\1TradingApp\TradingTools\miniend\scripts\11-12am_open\reports\event_1100_structures.md


This seems to be the result/ merger of the previous reports / tools is this suppose to be the final version of previous reports.

 Seems to be quite well structured but i would put in the category of analysis tools insted of report. keep ## 1-4 sections and only one example from .5 . that should be enough to know when to request to be deployed  for a certain day insted of having all of them present.


-----------------------------------------

Looks like  that was all the reports and they need a lot of cleaning

Overall they look solid and developed after the basic tools already existed, which made this tools more precice but also more situational. Should consider adding some of these tools as a different layer, one that gets deployed when needed for more refined feedback insted of general report. but we will leave them in this section untill re finish all the sections. 

