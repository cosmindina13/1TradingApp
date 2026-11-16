
## 1. Scope & Coverage
### Secondary analyzers (own declared windows)
### 15-second comparison availability
### Data-quality notes "



## ----------------------------  2. 09:00 Opening ----------------------------

### 2a. 09:00–09:10 shape
    - shows event count
    - type
    - direction
    -  mean, median, min, max size

### 2b. Resistance and flow timing
 $Event 9:05-9:10am Shows rezistance chanse vs flow chanse

### 2c. 15-second normalized surge (08:58–09:15 UTC)
 $Event Possibley same but on 15 sec measurments

### 2d. London-open engine (08:45–09:15 UTC)
 $Event Shows where event peaks -> when sell happens


## ----------------------------  3. Legs & Phase ----------------------------


### 3a. 09:15–10:00 structure (5-minute clock windows)
 $Event
    - Shows % for trent to continue 
    - Event timings
### 3c. Phase classifier — 20-tick set (08:45–10:00 UTC)
 $Event
    - Leg duration
    - Leg range

## ----------------------------  4. 09:19 Drop ----------------------------
 ## 4. 09:19 Drop
 $Event
  - Event size
  - Direction

## ---------------------------- 5. Volume & Spikes ----------------------------
Volume detail lives in `reports/09-10am_spike_measurements.md`

## ---------------------------- 6. Cross-event Combination ----------------------------
 $Comparison
    -  Shows chances for a trend to persist after an opening

## ---------------------------- 7. Parked / Low-confidence ----------------------------
- as mentioned, box event will be restructured into an uniform measurment tool once we callect all the box event interpretations from all other section

## ---------------------------- 8. Consumption 09:00–09:45 ----------------------------
 $Event
    - % has Market reset after the event

## ---------------------------- 9 Post-window resolution past 09:35 ----------------------------
 $Event
    - Has the event happened. - what direction.  

## ---------------------------- 10. Per-session roster ----------------------------
 $Event 
    - Main event
    - Kinda the main table for most of the event tables
    - Event shape, reset, resolution, time, duration, reverse 

## ---------------------------- 11. Per-session roster ----------------------------
Rules

This is a human writen file, Ai should not edit it unles requested, it has information easy to read for humans and reflects a summery of the 9-10am section reports with some extra notes.

## ----------------------------  Some Notes ----------------------------


Additional changes 
file:///E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/reports/09-10am.html and file:///E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open/reports/09-10am_outcomes.html
what the difference? its the same html file . 

the .html should be for  ease of use and better visualization, some section will be removed only to keep the most essencial information and make it easier to see

Sections that are not  important enough for .html version . remove it.
1. Scope & Coverage
Secondary analyzers (own declared windows)
15-second comparison availability
Data-quality notes
 all of 5. Volume & Spikes. but because we have a new report to measure those metrics


Sections to be restrustured, reorganised or change position 

2. 09:00 Opening 
3. Legs & Phase
5. Volume & Spikes

3. Legs & Phase and 4. 09:19 Drop; seem to be local events, we should make an grapth only for them to avoid cluther in the main grapth.

Consider removing it from report and make its own .html, seems like the type of event that would benefit from  its own grapth 4. 09:19 Drop

Proposed addition for the .html 
- data presented in the graps should be more similar to file:///E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/reports/section_overlay_2026-09-15_avgvol.html. but dont copy  the design, i allways disliked the look. 
- graphs should have their own file so i can look in paralel, but keep the dark grey background to make them uniform in design and easy to look at for long periouds of time
- current chart shows some points but veri limited information when it comes to the information box that shows when you hover over one of the red dots. should copt the information the is presented in the  07-09am_open/reports/section_overlay_2026-09-15_avgvol.html. but dont make any changes yet since we are still restructuring the report and what is viable to present in the html version.

- is the spike threshold similar to  spike ratio ? not sure which one to keep as default.
- recurrence across sessions, seems to be similar to the one used in the 7-9am chart but simplar and on a different chart insted of on top on the main one like in 7-9am chart. we can keep it simple but it should be on top of the main graph .

---------------------------------------

Plan

- Make plans before acting
- make opencode sub-agents to investigate each area and all the work ncessary to correct, improve, combines, separate and remove. 
- deparate table html section from the  chart section into seperate html files. 

inside E:\1TradingApp\TradingTools\miniend\scripts\09-10am_open\reports\09-10am.md  we have the main  report and another one associate report in the same folder. all thats left is to update the html files 
    - as metioned above, visual design should be similar for the table section
    - visual design should be more closesly related to 9-10am section for graph section, mostly the background color that should be similar to the one in the tables section
    - we will focus mostly on the table side
    - graph side will be changed across all sections so there is no point in updating it yet
    - for table side section of the html, it should have its sections organised similar to the html file in the 7-9am section to maintain consistent. if we have tables similar to the once in the 7-9am section, they should be place in the same order, otherwise try to maintain the order presented in this file or the .md report. 

    - Create opencode subagents to do the searching, execution plan and implementation, there should be a lot of searching and reading but the dificulty  should not be that high so let the subagents do it.   



To remember for cleanup 
---------------------

- try to save the ' mean 18.4 / median 13.0 / min 3.0 / max 58.0 ' mesurments and consider finding a wat to implement it globaly to tools that qualify for it 





