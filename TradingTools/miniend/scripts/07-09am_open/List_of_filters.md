Ideas

1. have a shared tool that measures all the start of hour events from :45 - :15 for every section that way we have a uniform tool for all the sections and we dont have to calibrate it every time we add a new section
    - the extra large padding  is to measure the last 2 movment until the precise event, often market dumps or loads itself before a segnificant event like this and sometimes that phase is bigger then the event itself when volume spike can result just in a small conflict zone ( and of course in other days it boosts the already defined direction of the market) 
    - measure the coin flip % of the event , does it start with up bar or a down bar 
    - sometimes the event is been delayed but 2-4min so  the measurments should be a little bit flexible 
    - measure how many leg movments happened, most volatile days we should be able to record up and down before the event a 3rd movment for the event itself and then a 4th movments for the countermovment. most days would follow the classic V  shape with one leg before the event, the even building and boosting the second leg and maybe some market reset with a smaller 3rd leg at the end. 
    - each section it should have its own table, dont polute the results, you can save all the data in a .json if we want to extract more filters 
    - then we can record for each section :
        ^ how many leg movment happened 2-5
        ^ coin flip %
        ^ how often market changes direction of return to original direction ofter the small event (we might need extra measurments to determin if coutermovment after the event will consume more then ~80% of the event )
    - more advanced filters with volume corelations like what was the average volume spike when the event is small around 1 bar for each direction, when event boosts seginifcantly market direction in the opposite side , when event is of little seginficance and market continues in the same original direction 


2.  use the 30min filter to map all the sections and print  up/ down and weak/ medium / high diferenciation between days (from 6:30am to 2:30pm) 
    - measure each section in its 30min half and add the adjusted 30min section to see if there is corelation. exemple take 9:30 (as adjusted parts) 3x of 30 from 10-11:30am (as main parts) ->  then check if there are corelations between them ,
        ^ if early 1adjusted is UP, will 1st main will continue up or will which direction
        ^ if early 1adjusted is UP, will 2st main will reset back to adjusted 1 market price direction up or will continue with main1 direction 
        ^ if early 1adjusted is UP, will 3rd main will alin itselfe more back to 1adjusted direction, main1 direction or main 3 direction
    Then repat untill all the time frame will be covered.
If we find corelations and associationsbetween market sections and deduct if one section like to relate more to the direction o others, then we can determin the tempo of the market and predict to a % the chanses a section will follow a certain patternand to associate more with the tempo of one rather the others at large scale.
Expect large faulse positives like when market goes in one direction and we get results that all sections allign with eachother and other false positive then medium event start in the middle  of one section and end in the middle of other section with our scanners not registrating any of  that. we keep it rudimetary with up/ down precicecly because  it might not  provide the most useful associations but it something we  should check, maybe the matket will provide some patterens 








# 07–09am — filter list

One line per filter: what it answers, what it returned, and whether you can trade it. **Generated from `findings/07-09am_scan.json`; regenerate with `render_report.py`.**

**Population** 17 sessions · 355 events · 210 volume spikes · 314 structure breaks · volume ≥2.0× its own time-of-day · spike↔break within 5 min · significant = SMC-calibrated: leg >= 2 bars AND >= 10% of the section's own range

## Verdict at a glance

| filter | answer | verdict |
|---|---|---|
| **Spike ↔ break timing** | they **coincide** beyond chance (p=0.024) | ✅ **use it** |
| **Consumption** | median leg gives back **100%** | ✅ **use it** |
| **Which minute spikes** | best minute = chance (P=0.977) | ❌ **dead filter** |
| **Which minute breaks** | best minute 6/17, spread thin | ❌ dead filter |
| **Direction from a break** | BULL agrees 47.1% — chance | ❌ dead filter |
| **Consumption by direction** | UP 86.0% vs DOWN 82.8% | ❌ no asymmetry |

---

## The filters, with numbers

### 1. Volume ↔ structure alignment — ✅ the section's one real signal

Breaks land on a volume-spike minute **27/197 (13.7%)** against a random-placement model median of 21 (95th pct 25), **P(random ≥ observed) = 0.024**. Within ±2 min: **39/197 (19.8%)**, **P < 0.001**.

**Use:** a spike tells you a break is likely *nearby*, and vice versa. It does **not** say which way.

### 2. Consumption — ✅ how much survives

| grade | n | of 331 | % |
|---|---:|---:|---:|
| HELD (<50% given back) | 39 | 331 | 11.8% |
| PARTIAL (50–99%) | 104 | 331 | 31.4% |
| FULL (≥100%) | 188 | 331 | 56.8% |

Mean **84.3%** · median **100.0%**. Give-back completes at a median of **08:06**, **12 min** after the leg's own extreme.

**Use:** the `give-back starts` column per range. It is a lag, not a deadline, and it is the only timing number here that transfers.

### 3. Clock windows — ❌ dead

4,000-trial random-placement model: observed best minute 4/17, random median best 4, 95th pct 5, **P = 0.977**. No minute in 07:00–09:00 beats chance.

Densest recurring ranges, for completeness:

| UTC range | n/days | consumed | give-back starts |
|---|---:|---:|---|
| 07:24–07:30 | 14/17 | 100.0% | ~08:01 (+27m) |
| 07:55–08:01 | 13/17 | 100.0% | ~08:18 (+12m) |
| 08:20–08:26 | 13/17 | 100.0% | ~08:37 (+8m) |
| 07:12–07:18 | 12/17 | 100.0% | ~07:25 (+5m) |
| 08:08–08:14 | 11/17 | 65.3% | ~08:36 (+18m) |

### 4. Direction — ❌ not established

| leg | n | mean consumed | HELD | PARTIAL | FULL |
|---|---:|---:|---:|---:|---:|
| UP | 159 | 86.0% | 17 | 49 | 93 |
| DOWN | 172 | 82.8% | 22 | 55 | 95 |

Identical medians. BULL breaks were followed by price up only **47.1%** of the time; BEAR breaks were *inverted* (31.9% agree, median +8.50pt up after a bearish break). **Do not trade direction off a 07–09am break.**

### 5. Best surviving window — ✅ candidate, not yet a rule

**07:29–07:31** — 16/17 sessions (94%) in `volume_filter_scanner`, 13/17 in the main scan. Two independent implementations agree, and it is **not** a round hour, so the boundary artifact cannot explain it. Retention there is also better than the section average.

**But** n=17. This is a candidate to keep collecting, not a rule. `detect_changes.py` tracks it as the population grows.

---

*Regenerate: `scan_07_09am.py` → `render_report.py`. Rates carry both numerator and denominator; n=17 is descriptive only.*
