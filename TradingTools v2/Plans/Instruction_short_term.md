


## Phase 1 (should be mostly done)
----------------

WE have a bunch or of old trading feed back and reports about old trades in this folder E:\1TradingApp\TradingTools\miniend\TradingWorkflow, also documents with guidelines about how to rate, analyse or judge a trade or a situation during trading

then we have E:\1TradingApp\TradingTools\miniend\scripts\testing_trading-11_25 and \testing_trading-11_24 that are kinda the new model but not quite fully organised and some of the files  do not have a full identity

We also have skills, and referencess and  there should be a full list of them in /TRADING_SESSION_SKILLS.md . 

Task one, send Bonsai to check the project for more trading related files around the project so we have a clear map of what we are working with.



FInal goal is trstructuring, as you see we already have a begining plan in this folder and we need to expands of that. the next reorganisation would be that trading related parts. 
    - new structure for trading reports, a combination of both old and new structure
    - new workflow structure, where new session are created, what scripts we bring in that help structure the data or convert the data or store the data in the db
    - what templates we keep/ change or remove
    - what structure is recomanded for long term from organising the files and db to grouping them in the correct categories 
    - and how to organise the information itself, which one is guidens, which is documentation, or reports or etc
    - and of course the skills and their referencess, we should keep only one copy, should we keep it inside the project or global hermes
    - how we reorganise the skill so they dont become too large but now small enough so it take 5 turns just to get to them 
    - what gets to be a skill or a refence to one

    any other aspects should be incuded if you can think of any, the goal is to be organised inside one folder (+ one for the skills) with robust structure, flexible for expanding but organised so its easy to navigate.

    Bonsai should do all of it, it has unlimited time and turns (if we keep sending it once , i know there is a max turn limit). all that is limitating for bonsai is its tokens but hopefuly this docs wount take that many tokens or we will have to divide them a bit so bonsai can manage them one section at a time.

    bonsai should go again and again, nothing is stoping it. actualy if bonsai is successful send it again and ask bonsai to improve its originial design.

    All we are going is ploting for now, just like with the other plan present in folder, we are gathering plans to minigate the usefull parts from the old folder into this one , but the aplication is to large to do it at once so we do it in stages. and is too tangled to fix so we move only the important parts. 


    What the main model does is only provide guidence every 13-15steps if it gets stuck. and make a small .md file to take notes of its performance and limitations, a review to test is capabilities so we can expand its responsabilits in the future. starting with the server instructions and optimisation for it so we know what configuration works best and after that is behaviour and guidance that improves its peformance. 



## Phase 2 
----------------


Structuring all these files and  their content. we leave the skills for last, no point in restructuring them in the content of our new templace is unsure.

Proposed structure.

what if:
    - have a folder for old files, easiest, probably nobody will visit it but why not, even better if a script does it
    - data into the db, we already have a system for this, but probably will not match our new structure so all the data will have to be adapted. also expands in other areas like feedback and additional data that we take notes of during trading so we dont have to scan many cumulating documents insted of having them in one place in the db
    - trading session, a place where we have fresh templates that we can just jump into without having to worry is we missed to mention some structure of supporting material, again doing it by a script would make it much faster and easier for everyone, even though we might need to sustain an additional script. 
    - currentlys should have 2 templates for how a trading session should look like, both competing and having similarities in them, which one would be the best model, i dont know. combining them would be the easier method but that also means more data to maintain and write for every trade. os in the very least adding importance rating is needed  or a way for the model to decide if its worth filling a section of the report just so its not empty even though the information might repeating itself or providing little value to the report 
    - we have about 3-5 files  with trading guidance and rules, but thay are still getting bigger and harder to edit. i dont know if trimiing or restructuring needs to be happen, but thats why we are in the planning phase, we can review the planning for this section again and again as we get a better understanding of how this information is been used and were until we get a clear and flexible structure( most important, optimised for AI, sing the model will do most of the reviewing most of the time).
    - probably a folder for our scripts as well,  since we have a few old once and new once, so having all in one folder should be a good idea. 
    - ajusting the script to our new structure and decide which features are still useful and which need improving uppon or removing them.
    - we have the Eu, US and post-US, clasification that is still useful but we also have the trading sections 7-9am etc.  i dont know if its better to have all the trades in one file for the larger reagions like EU, US etc or devided for the 1-2h sections, that should be debated. not against any but from 11-24 it shows quite a few trades for only 7-10am and i dont if having all the trades in one  large EU file will become detrimental until the next large region begins.
    - any other organnizational structure can be added, this is just the areas that i remember.

Not changes to the original files should be made, everything goes into plans, we are ajust making and proposing a lot of ideas and planning for them.

there will be many iterations so maybe make a folder for all these ideas and keep different version available when reaching certain milestones like prototypeing using our tag vs prototyping vs breaking the planning into sestions and using the actual structural data form the files.

End of Phase 2.v1




### Phase 3 Mixing the plans with the files.  
-----------


IF the plans using only the lables have provided improvements over the current or ganization, then its time to add the actualy data.  lables should have marked where to find all the similar data structures, but now its time to plan in accordance to what we fine in those files. most of it have been itereated in the last phases since the methodology is the same, perhaps the biggest change is just the quantity of data and the shape of data . This phase should deal with the shape of all the tables, all the dections inside each documents, with what is slop, too verborouse , nor clear enough or been repeated in several locatios . 

How to mitigate the data from the old format to the new one, what is worth keeping , or be sent to the db and leave it there until requested. all the old trading docs can be removed in sotred in the db, if we got the data structure, thats  all that we needed for future trades.  only the 11-24 and 11-25 can be saved in the archive as examples in whatever the new formal will look like  as examples.  

Eventhing should be done in plan format, no changes to the actually file should happen . A new set of plans sohuld be created.

#### Phase 3 — adjusted recommendations (from the coordinator, refined by the user)

1. **Target DB schema is a deliverable.** Produce the target schema (tables, fields, types, PK/FK) + the old→new mapping. All data already in the DB is flattened to ONE model and converted to the latest (in-development) format; the quality/importance rating drives the flatten, so every table in the DB follows the latest design.
2. **Data-quality pass before migration.** Dedupe, missing-field handling, type check, the 08-10 byte-identical pairs, the "08-010" typo — all resolved before any migration step.
3. **Field-level disposition table.** Per field: KEEP / MERGE / DB-ONLY / DROP.
4. **Migration validation.** Row counts, trade-count reconciliation, md5 — how we verify migrated data matches the source.
5. **Archive rule (reconciled).** Do NOT archive the existing old docs — that would leave 3-4 old templates + the one being built, causing confusion. The archive is for FUTURE trading sessions that become old. Only 11-24 / 11-25 stay as examples of the new format.
6. **What Phase 3 does NOT do.** No file moves, no DB writes, no touching replaydata.duckdb / perf.db. Plans only.




#### Phase 4 improvment  
-------------

The bulk work should be done so we will send a few models to look at what we found and ask them to improve uppon we already found , documented and organised . we will do one prompt for each model so we will let them do one section at a time. Once all 3-4 models has their opinion in their own section we can considering all their opiniion and build the last final report. they can read eachother's plans so they dont come up with the same proposals.

Orca hy4-preview-free and Seaglass are slow so leae them last. the main model should go first in every section so it has a decent idea what the other models will work on and asses their finding. 
Instructions should be present here.
E:\1TradingApp\TradingTools v2\pre_approved_plans\model_proposals\_shared_reference









