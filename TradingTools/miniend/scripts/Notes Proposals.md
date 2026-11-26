

SOme more, mostly cosmetic changes
----------------------------
- can you remove this text or  move it at the bottom of the page after the charts if its important to keep.
'07-09am_open·NQ·window 07:00–09:00 UTC (420–540, 120 bars, half-open)·17 sessions·121 minute points each·payload 59.3 KB·spike rule x=2·baseline: hour_slot·scope: cross-day leave-one-out mean of the SAME clock minute on other days'
- since we added more colores, can you add them  as well where is  sais 2026-08-04 bars 121 spikes 5 -> add red and green depending what they  mean
- can you remove all the ' delimiter marker reference ' and add a button that opens a box that holds all the symbol desciptions inside since not we have horizontal, vertical lines, points, lines and dotted lines of 5 colors. it would be easier to keep all of them in one box, that was the design  remains clean and you can provide descriptions longet then 1 word.
- can you make so that when i add a new  chart it get created on the top insted of at the bottom
- are the orange dots alright? 07-30 has 85 orange dots while all the other days have like 5-15. and the average has no  dots on it , the  avgvol has plenty of dots on it. 



Stuff to fix

- there is a btn to remove last line but not to remove individual, selective line like how do i delete nr 3 our of 5 ?
- insted of delete last and clear line, reaplce them with a drop down that has all the like inside  with last on top and a remove btn. that way if i want to remove last, the last one will allways be on top of the list, but if i want a selective one, i can select it  from the list and delete it. 
-  the big one, i was suppose to add and remove graphs on demand inted of having all of them on display.  eash section should have a small X btn to close them if i dont need them anymore. and of  menu with each section and each day  from  newest on top to oldest. Idealy would be nice to be able to swap around the order of the graphs ones placed but if such a features is too complicated, no need to bother.
- the dots are present, are they based on the spike measurments? but they  need to display more info when hovered above, similar to section_overlay_2026-09-15_avgvol.html
- you can try to recreate the (on 7-9am chart) blue, green, red and other color events. but not essencial, a single dot of adifferent ccolor would be  enough as well.
- we need an average of all the sections like section_overlay_2026-09-15_avgvol to be selected from the list with all the days and one average for each section.   


-we have E:\1TradingApp\TradingTools\miniend\scripts\charttools\pages spike_chart.html that we use to compare  the market in different days , its almost complete but it needs more data integrated on top of the chart
- we have file:///E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/reports/section_overlay_2026-09-15_avgvol.html, an earlyer version of the chart that has more information on it including events. we will have to see if we can integrate most of them into this new version , we will probably have to generate more data in our db if sections of it are missing
- we will focuse on 7-9am first, if we get this section done it should be  easy to copy  paste it after into the other sections.
- we will not copy all the events at once since our report structure has  changed and i also want to review them before we commit
- I want to create different color dot events for Average event size/ large event size/ unique events, based on other measurments tools from our reports
-  we will focues on the main chart for now.

