# Medium vs xhigh — REAL-WORK comparison (S3 RULEBOOK)

The toy smoke said "medium wins." The real section says otherwise. Same S3 rulebook input, same
brief (xhigh added a §7 "second-order effects" section).

| | medium (`tool`) | xhigh (`plan`) |
|---|---|---|
| wall | **4m11s** | **4m49s** (+38s, only 1.15×) |
| words | 598 | 648 |
| rule-ID ranges | given | given + counts + "old sections 4/5/6 dropped" |
| R-MGMT-07 gap | caught | caught + "locate or retire" (dropping an ID is worse than a gap) |
| 09 survivor blocks | ~9, loosely listed | **13, enumerated; "4 need IDs at merge time"** |
| label vocab | list | list + **"dormant labels" + 05d debts as append candidates** |
| §7 second-order | — | **persona-voice wrapper carries session evidence (dates, P&L, MAE/MFE) → flatten to DuckDB keyed by trade ID; don't delete the block** |

## Verdict: **xhigh IS worth it on real work — the opposite of the toy result.**

- **Time:** +38s on a 4m11s run = negligible. The big input (prefill) dominates wall time, so xhigh's extra thinking is nearly free on real sections. (The 2.3× from the toy was a small-input artifact.)
- **Quality:** xhigh is strictly more specific: exact survivor-block count (13 vs ~9), "4 need IDs," dormant-label awareness, and a §7 catch (persona wrapper ≠ delete; flatten the session evidence to DuckDB keyed by trade ID) that medium completely missed.
- **Rule:** **xhigh for the load-bearing / keystone sections (S1 skeleton, S2 report, S3 rulebook); medium for the mechanical ones (S4 old-model, S5 templates+scripts, S6 skills).** On big-input sections the toll is ~1 min; on small ones it's still 2.3×.

## Toy smoke (kept for the record)
- medium 59s / 7 decisions; xhigh 139s / 6 decisions → "medium wins" on a ~1-page toy. The real section reverses it because prefill dominates and §7 is where xhigh earns its keep.

## Data point 2 — S2 NEW REPORT at xhigh (with the already-proposed plans as input)
First run where Bonsai got the section map + S1 + S3 + the medium S2 → ordered to IMPROVE, not reinvent.

| | medium S2 | xhigh S2 (improve) |
|---|---|---|
| wall | ~9m (cap, file landed) | **12m10s** |
| words | ~600 | **1,044 (49% OVER the 700 cap; hit iteration limit before `wc`)** |
| §7 improvements | — | **8 concrete: S1 destination folders, S3 locked R-ID ranges, caught phantom R-EXIT-01, S1 naming applied to real files, pattern-log/prep destinations, S3→S2 build-order dependency** |
| §8 second-order | — | **S2 citing unlabelled S3 IDs (R-MGMT-07) = silent broken cross-refs; pin S3 §3 as only ID source** |

**Pattern verdict (2 real data points): xhigh is PERSISTENTLY better on real work, not a one-off.**
- S3: +38s, strictly more specific, caught the persona-voice trap.
- S2: +3m, 8 concrete improvements + a real second-order catch — but overran the word cap.
- **Standing rule:** xhigh for keystones (S1/S2/S3), medium for mechanical (S4/S5/S6). Keep §7/§8.
- **New pitfall:** with 4+ input plans, xhigh OVER-PRODUCES (1,044 vs 700). Cap the brief tighter or accept a compression pass. The content was worth the overrun; the cap was the only failure.

## Note
- All runs: reasoning genuinely ON, no empty answers, no 500s.
- Keep §7 in xhigh briefs — it is where second-order reasoning shows up.