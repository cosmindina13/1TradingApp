Some information is just mentioned in an informative way, it does not mean it needs ajusted or more feedback. 


## 2. 09:00 Opening

### 2a. 09:00–09:10 shape

- i dont know if we have this in the shared tools but i'm almost sure we have it in the 7-9am section, is it identical?

### 2c. 15-second normalized surge (08:58–09:15 UTC)
 what does it means by COMPLETE in 2c. ?
 Part of opening event 

 
### 2d. London-open engine (08:45–09:15 UTC)
 - when the buy/ sell peak ?


## 3. Legs & Phase

### 3a. 09:15–10:00 structure (5-minute clock windows)
   - Large event
   - Direction
   - when it resets
### 3c. Phase classifier — 20-tick set (08:45–10:00 UTC)  
    - Does it happen early/ late
### 3d. Sustained legs — 15-tick set (baseline-relative, 09:00–10:00 UTC)
   - up down

## 4. 09:19 Drop
   - Local event 


## 6. Cross-event Combination
 - Check  if trend continues after opening event


## 7. Parked / Low-confidence
  - should be on demand tool, not the most useful 


## 8. Consumption — did the wide move get given back?
 - has everything got consumed or not? 

 ## 9. Post-window resolution past 09:35
  - not sure, how first half ended RESOLVED_DOWN/ up


## 10. Per-session roster
 - The important table but its per session insted of average 


Should be checked
---------------------------------
 does \shared_smc_events.md needs to be extended to cover all the section from 7am - 2:30pm? or have the results been truncated only to cover this section

E:\1TradingApp\TradingTools\miniend\scripts\09-10am_open\reports\shared_event_phase.md us ## B · Phase outcome the same measurment as ### 2a. 09:00–09:10 shape and ### 2b. Resistance and flow timing



Events ments for graph
--------------------------
big events in  09-10am_open\reports\shared_spike_recurrence.md


time to check which one is more reliable 
spike measurment vs  \shared_smc_events.md vs \shared_legs.md

Some ideal version of what  report_start_of_hour should contain
-----------------------------------------------


09-10am_open

1. shape : CONTINUATION, V_SHAPE stc
2. First-half direction UP/ DOWN
3. Resistance and flow timing


\report_start_of_hour.md

4.  # 1. Coverage first bar UP
5.  ## 4. What happens after the event

6.  ### 7a · Magnitude ### A · Magnitude sounds great on the Chart, but a bit dense in a table, will keep but a bit lower in the report until i'm ready to add it to the chart  




Tools that do have some value but thay have not been tested in trading session to determin their value 

## 6. The pre-anchor padding (:45 → :00)


### 2b. Resistance and flow timing and ### 2d. London-open engine (08:45–09:15 UTC) and ### 7c · Start-time distribution ( from \report_start_of_hour.md ) have similar scope

Resistance, Flow - Peak minute , simmilar to Start-time

Plans
--------------------------------

Make the most complete opening tools, its been devided for too long and in too many placeses (also known as adding the useful stuff related to the opening from 9-10am into report_start_of_hour)
- I want for it to cover +15min on every session 

- from the same table ## 1. Coverage, consider adding the  | HELD | PARTIAL | FULL | measurments. possibly is the same as  (## 4. What happens after the event)

- ### 7b · Direction ### B · Direction is this just a condense table of the information has already been presented in the previous sections of this report?



Need some extra Context
---------------------------------------
From file \07-09am_open\reports\report_start_of_hour.md

- I need explication about what this is measuring
   - ## 2. The anchor-tolerance ladder — the load-bearing result
   - ## 5. Per-anchor detail
- 


---------------------------------------
From file \09-10am_open\reports\09-10am.md

- 2c. 15-second normalized surge (08:58–09:15 UTC) , we can keep it in the local report , not sure if we can promote it to a shared measurment tool yet, seems like general measurments but i'm unsure how it will translate into other sections. 
- not sure what  ### 2c. 15-second normalized surge (08:58–09:15 UTC) does, will need more explication 
- same for ### 2d. London-open engine (08:45–09:15 UTC)

- still gathering information i want to integrate all the information that can fit in that window 



First revision?
------------------------------------

### 2c. 15-second normalized surge (08:58–09:15 UTC)
if it means "we had all the 15-second bars", not "the pattern completed" . why  is it in the report in the same place, we dont care or if it has any relevance for the report, place it at the bottom of the report, nobody will read it.



PLan for integrating the leg movment into the spike chart
---------------------------------

but we can convert all of them into the same color and keep the name tag distinght so we differenciate between them . we can remove the dotted lines that represent the end since the end is estimative anyway. and add all the relevant data onto the dover box untill we decide on a color scheme for them. we can have them all be orage lines to begin with, no dotted lines for now, might add them back into the future depending how cheotic the grapth becomes.
 - i guess color scheme can have a basic structure like blue for opening events, green for known events (although those might  have to be maped before we decide what is a specific event compared to common market spike)
 - Do we have control over the thicknes on the vertical lines? we can use thicknes of the line to determin if its a short/medium/long event insted of using a dotted line to mark its lenght. 
 - we can let the label do the first identification for them; like opening, event, large movment, etc. 
 - then most information be displayed on hovering like
   - Likely shapes and show % or whatever measurment we use for liklyhood to happen
   - estimated/ median price size expected to happen
   - estimated lenght 
   - estimated Up/DOWN probability

- Then we can consider more advanced features like using a colored box (like the once used for band in Ratio chart) to coer the estimated lenght of the event, but to show only on hover so it does not cover the main chart all the time.  
- or add more novel metrics like H/P/F and other event specific metrics. 






Revision 1
-----------------------------

we are not removing the dots, we are removing the lines. and its nor even removing them  since most of them are represented in the let format as well so we mostly change the color and add more information in the hover box.

Thickness as a data channel, that why we use lable as short/ med / long , i dont want more then 3 clasifications.

we can keep the dotted line for clearly defined events. but on legs, showing the estimated lenght of a leg movment should be enough only when hover over it. 

should we make a copy of the tool first to make sure we have a backup or is it safe to start building? 

if Coloured box on hover only is viable, can we create it as showing the estimate lenght + the potencial close to maximum lenght in a dotted line box. that way we have the certanty of the average lenght of a movment, but also the close to maximum lenght possibility 



Revision 2
----------------------------------------

 thats not quite what we agreed on 

 There should be vertical lines of 3 colors (to begin with)
there should be distinght let events  marked as to stand out from the organge dots (now only green/red)
 there should be present only the most likely leg events to happen not all of them marked at a 1min increment

there is no 'Coloured box on hover ' visible 

Have we not determined what consists a high chanse to happen and the average time interval where is likely to happen so we can  mark its location with a vertical line and let the  Coloured box on hover to determen the average lenght of that event? 

What i ment for 'Coloured box on hover'
------------------------------

the trigger should indeed be when you hover   over the vertical line.
the event should be a filled box displayed on the chart itself, not on the hover box.  (like the once used for band in Ratio chart).
boarder of the same color as the line and fill with a slighty darker varient of the same color, opacity about 50% (might change after). and visible only while the coursor hover the vertical line so the chart does not get overcrowded with multiple filled areas of different color.  


Revision 3
--------------------------------

- all days have the same lines in the same place, of the same color and the same box animation
- the box animation breaks in  multiple ways, it keeps its position if new charts are been added and displayes even if there is no line present
- the box animation  breaks and does not display anymore after the 5th chart 
- the Avg chart does not have any lines and i cannot determin if the box animations are been generated with the chart of if they are leftover from the previous charts as it is pushing it down when avg is been generated.
-



Revision 3.5
--------------------------------

- What if we add Avg as default atthe begining insted of having to be ticked into place and set it fixed in  the place, if we do that we dont have to worry about the box animation moving or changind position
- focuse all th  leg lines onto the Avg,  if they have not been design to accomodate the shape of each day, then dont include them. keep all the legs day visible only on the Avg chart  