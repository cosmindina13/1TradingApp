This is about the latest version of the reports
E:\1TradingApp\TradingTools\miniend\scripts\09-10am_open\reports\09-10am.md

The file is a bit bloated, some areas can be removed if the are genereated along side the data.

## 1. Scope & Coverage
'Percentages everywhere in this report use complete records only. Missing/partial
records remain visible but do not enter the denominator, so every published rate is
`n/17` on a fixed window.' - can be removed 

These sections are unimportant during trading time
"
## 1. Scope & Coverage
### Secondary analyzers (own declared windows)
### 15-second comparison availability
### Data-quality notes "



## 2. 09:00 Opening

### 2a. 09:00–09:10 shape
    - shows event count
    - type
    - direction
    -  mean, median, min, max size

### 2b. Resistance and flow timing
Shows rezistance chanse vs flow chanse

### 2c. 15-second normalized surge (08:58–09:15 UTC)
Possibley same but on 15 sec measurments

### 2d. London-open engine (08:45–09:15 UTC)
Same but with a buffer timer . is this section suitable to replace 2c. , 2b. , 2a. ? and by that i meand should we combine all the metrics into one script since they mesure the same section and since 2d. covers all the  other ragions in this setion, should we make it the main one and incorperate the metrics from the rest of ## 2. 09:00 Opening into that one?

Request more details explanation of this section

## 3. Legs & Phase

### 3a. 09:15–10:00 structure (5-minute clock windows)
- Trend direction
? what does - Final-drop timing: measure? is it the timing of a single event or the average of something to happen whitin that time frame 

= should include 9-10am time frame, kinda strange it includes only 45min insted of the full hour

### 3b. Sustained legs — 15-tick set (09:00–10:00 UTC)

? does this measures anything new besides the same legs that we have many  other tools for? how are `CLEAR_0900` `LATE_BUILD` `BUILDING` boundries? by structure  or time location?

 ### 3c. Phase classifier — 20-tick set (08:45–10:00 UTC)
 - nice clasification, we should keep it

 ## 4. 09:19 Drop
 - local event we can keep it 
 - may consider making a graph for it


 ## 5. Volume & Spikes

### 5a. 30-minute regime ratio (global layer)
### 5b. Exact 1-minute spike episodes
### 5c. Recurring volume windows (cross-day)
- the whole 5. section seems to be the default volume global/ shared tool in action. if its not that, can we marge them?

## 6. Cross-event Combination
- we will keep it, but work a bit on its presentation 

## 7. Parked / Low-confidence

### 7a. BOX / FLAG — LOW CONFIDENCE
### 7b. Prior-session / current-pattern association — LOW CONFIDENCE
- as mentioned, box event will be restructured into an uniform measurment tool once we callect all the box event interpretations from all other section


---------------------------------------------
E:\1TradingApp\TradingTools\miniend\scripts\09-10am_open\reports\09-10am_outcomes.md

## 1. Consumption — did the wide move get given back?
- this addition is good, it should be added to the main report

## 2. Post-window resolution past 09:35
- good metric we can add it to the main report

## 3. Give-back timing
- sounds good, no metrics presented to know if it bring any value

## 4. Anchor ladder 09:00 / 10:00 (link-only)
- i guess its the same information, no need to copy duplicates, we can keep it as a link if there are not any specific to 9-10am information that needs to be added.

## 5. Per-session roster
- good metric, not the most essencial but we can addit somewere close to the end of the file. 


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

2. 09:00 Opening ( delay change since this whole section will be reorganised)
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
- make sub agents to investigate each area and all the work ncessary to correct, improve, combines, separate and remove. 
-make checkpoints for them to stop, report back, we review their work and proposals and adapt before continuing, some of the steps might need ajustments before implementing. 
- Combine the 2 report
- Verify if we can combine the mentioned area
- Propose restructure of both script and report if they mention the same information but in different areas, we should have the tools to measure the whole section and then take the information that we need  for printing the report, insted of mesuring small chunkes with multiple scripts.
- how is the .html been built, can we break it into smaller scripts to make it easier to edit section? or it has not reached a size large enough to matter?
- deparate table html section from the  chart section. 


UPDATE
----------------------------------

All ## 2. 09:00 Opening sections are alright to keep
## 3. Legs & Phase (should have a identifiable name if its a local event) its a local event, can be considered into a separate chart to reflect visualy all the data we have about it (later)




To remember for cleanup 
---------------------

- I forgot the location but i believe its E:\1TradingApp\SECTION_ORG_ASSESSMENT.md; where we should have a template about how to structure each section in order to make  them more uniform. we should add adapting spike_measurements.md for all sections and instructions about how to implment it and verifiy if  the section already have similar mechanisams and how to mesure if we can combine or remove similar measurments. should add other mesurments that we have added into 9-10am section from global tools or other sections, because they would probably be usefull in other sections as well. 

- try to save the ' mean 18.4 / median 13.0 / min 3.0 / max 58.0 ' mesurments and consider finding a wat to implement it globaly to tools that qualify for it 





what html is eligeble to be added into the main chart, what desirves its own chart, how we make the design uniform with the charts from 7-9am so they follow the same structure and look similar. 




 is eligeble to be added into the main chart, what desirves its own chart, how we make the design uniform with the charts from 7-9am so they follow the same structure and look similar. 










