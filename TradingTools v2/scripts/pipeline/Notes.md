

We did some trades and experimenting in the same time in:
E:\1TradingApp\TradingTools\miniend\scripts\testing_trading-11_26

the original template should be still the same as E:\1TradingApp\TradingTools\miniend\scripts\testing_trading-11_25


but we also created E:\1TradingApp\TradingTools\miniend\scripts\scribe_v1 to let our local model handle the documentation of our trades so that the main model can manage the reasoning and save some turns on repetitiv tasks.

we also have E:\1TradingApp\TradingTools v2\Approved plan (not started)\Trading PRODUCTION.  a plan to remake all the trading related functions so we can have a long lasting format that will not change with every iteration

what we need to do now is:

    - Compare the content of  \testing_trading-11_25 vs \testing_trading-11_26. is 11-26 better due to having a local model processing every trade? or quality is negletable?
    -   Document the \scribe_v1 since ita a new tool and was not forseen in \Trading PRODUCTION so it will need a way to be integrated
    - same for  \testing_trading-11_26, if the template is the same, as 11-25, then we can skip it since 11-25 has been already considered in the plan so all we will have to do is import the data without the structure
    - \scribe_v1 still incomplete, some of its proposals should be medigated by the scripts mention in \Trading PRODUCTION but we will have to find a way to integrate with eachother. 
    - I dont know why but the model used HANDOFF.md as its main feedback file, so some of the data is useful while other is just instructions left from old session. 
    -  \scribe_v1 right now creates a bunch of .auto_grid_inbox and other temp files, i dont know if there is a better way to do it, but overal it should not be an issue since all trading session folders should be archived and everything left behind be deleted. 


thats it, i dont know where to start but it would be if we have  this mess documented and integrated in our plans because i want to start building it  and deviations like this will mess the plans in 5 different ways if we start building it before addresing them. 





