

seems like  section_baseline hase quite a few formated tables while grade_scale has more general information, so we will proalbly have to keep both for now.  would the steps:  in shared_market_features fold B into A, send C to the db if its useful 


- in shared_market_features fold B into A, send C to the db if its useful  or remove it if 30min_map has better measurment metrics
- Integrate shared_market_features into grade_scale 
- Adapt shared_market_features to 30min_map measurments and scale it so both cover 7am 2:30pm ( so thay cover all our time sections and we dont have to recalibrate again)
- Edit the db so all the 30min_map data and shared_market_features are combined or share the same cluster
- get rid of the json files if the db can do the same job, hopefully better
- restructure the .py that genereate the reports to generate grade_scale (with its new table A from shared_market_features) and section_baseline
- add 30min_map as a shared tool, or aorchastrator for it if 30min_map_prototype has multiple scripts inside
- regenerate the tables to see if everything works
- step-cleaning or whatever the command is to  cleat at the end. Does this sound like a plan?