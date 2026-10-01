
12-1pm looks less chotic thne 11-12am 

we will measure from 11:50 to 1:10 to get some context for the market movment, sometimes with an even wider window if necessary. 

1. most common, happened in every other section, the opening, should measure about them, if it builds with a increace vs decreace in price, most common opening is V shape, 

2. large V shape event, many days seems to have a V shape the covers the whole section we the market changing direction around 12:30 or 12:43 ( -/+ 5min). the import bit should be to measure the extrems to see if it happens , does the 12-1pm start at an exprime value (or close), drops segnificatly, then reverses and end up back to the same price value before the movment happens, there should already be a script that  measurs comsumption, total, partial etc. not unheard of to have +1 or +2 major movments but if the V shape happens it sohuld be considered a success, it sohuld spted for at least +15min, small spikes do happen but we dont measure thme with this tool. 

3. end of the hour, lets isolate this event, gonna try to get as much  information as we can to determin some % since direction is to subjective  in order to try to model it for a template. time should be 12:45-1:10 to get some context. Question looking to answer and measure;
    - if market has a direction (direction sohuld be calculated for the last 30min, we sohuld have a tool that already does that), does the 1pm event goes with the market direction or offeres rezistace (up to 5min before the event happens)? how often?
    - on average how many minutes the event lasts before the market tries to recover?
    - often the event seems to have 1-2 min delay until  the price start to show segnificant movment (true? often? )
    - what is the % of the coin flip of having the first bar going up vs down? 
    - can we find a corelation between market direction in the last 30min to the coin flip? does it go down first if the market does down? does it go up first if the market goes up?

4. since this section seems a little bit more structure, we can get some decient results by measuring the major  movments
    - first how many they are, there sohuld be around 2-4 per day
    - they can be defined it high price movment in one direction (we sohuld have tools to measure legs)
    - and if at least 40% of the first movments is been consumed, it can be considered the reset and conclusion of the first measurments 
    - we can probably measure only major movments with our tool  so constructs like ladder wont affect the measurments 
    - we that parts is acurate, we can start document our findings like  how many major events start (inicial leg movment), how many ends  (leg movment in the opposite direction), the average duration, if it repeats in other days.

5. Change market direction  around 12:30, often seems the market changes direction between 12:20- 12:40 , around 12:45 seems to be a lot of motion . might be hard to distinguish between the 2 events since, either market changes direction at :30 and prues to push until :40-50  then changes direction again  often boyond 1pm. problem is that the change of diretion is very flexible, sometimes act like a ladder structure when it only drops mildely before continues of the same direction, other times is full reversal  until beyond 1pm. Which makes it difficult to separete small componets from the main event. We might be better if we just  mesure the volume spikes and build a library after since there are clar points of volatility, but the direction of price is mostly random (like 12:45). 

An example might look like this: drop  12:15 - recovery start 12:25-12:30 - drop 12:45 - recovery 12:50 drop 1:00 - drop 1:03.
Except drop/ recover chance every day and timings are flexible as well.




Ignore 6. for  now, it doesn't seems to have to strongest corelation  
6. undecided market, there are moments when price just fluxiets in smal-medium zig zag, problem is that ther not in the same time period, so we need a method to scan  for low % in price changes , or a way to detect if price values leave a certain price range to determin the the undecision ended. Example aug 12, 12:17-12-37, price zig-zag mostle around the same price range, shooting up after unil 1:02, same AUg 17, 12:25-35 mostle flap, then after a short recovery, price drops masivly by 1pm. is not the strongest corelation since 















