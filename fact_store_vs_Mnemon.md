# fact_store vs Mnemon — running trial & decision record

**Status: TRIAL · opened 2026-11-30 · decision due after session 5–10**
**Owner: user · reviewer: whoever is in the chair when reminded**

Two memory systems are live **side by side**. This file is the only record that matters at
the end: a per-session log, a fixed rubric, and a decision rule written *before* the data
arrives so the verdict can't be argued into existence afterwards.

| | fact_store (holographic) | Mnemon 0.2.15 |
|---|---|---|
provider | active, built-in | installed, hooks live |
store | `memory/holographic.db` (136 facts) | `~/.mnemon/data/default/mnemon.db` (136 facts, 1,612 edges) |
recall | harness injects `#id` facts every turn | `remind.sh` runs `mnemon recall` pre-call and injects `[mnemon recall]` |
write | `fact_store add/change/correct/merge` | `mnemon remember` + `mnemon forget` (two steps to correct) |
rating | `fact_feedback` helpful/unhelpful/confirmed | none — `access_count` + importance decay instead |
| removal | `hermes plugins` + archive skill | `mnemon setup --eject --target hermes` + restore `config.yaml.bak-mnemon-*` |

---

## 1. The rubric (score 1–5, anchors fixed now)

| metric | 1 | 3 | 5 |
|---|---|---|---|
**Usefulness** — did a recalled fact change the answer? | never recalled anything usable | recalled something, sometimes used | recalled the decisive fact, repeatedly |
**Precision** — of what was injected, how much was relevant? | mostly noise | half relevant | nearly all relevant, right rank |
**Ease of use** — steps to store / correct / find | 3+ steps, easy to get wrong | 2 steps | 1 step, hard to get wrong |
**Cost efficiency** — tokens + round-trips per turn | heavy injection or a tool call every turn | moderate | near-zero, no round-trips |
**Trust & maintenance** — how much babysitting? | constant curation | occasional | self-maintaining |

**Veto rule:** a single *wrong* fact that changes a real decision scores 0 for the session
regardless of everything else. Confidence is not correctness.

---

## 2. Objective benchmark — run this monthly, not from memory

Ten questions with known answers. Record **rank-1 hit** and **correct/incorrect**.

| # | question | expected fact |
|---|---|---|
1 | which section owns 10-11am? | restructure status #135 |
2 | what timezone must trading dates use? | UTC-only hard rule |
3 | bonsai llama-server binary path / fork | prism-b12178-03ec600, E:/models/Bonsai-demo |
4 | why section_findings as evidence store | global_processed, core/store.py single writer |
5 | what is the chart payload budget? | 250 KB target, 400 KB hard fail |
6 | which db holds raw bars? | replaydata.duckdb, read-only |
7 | what tier is Bonsai trusted to? | T2 in-place, 3 named files |
8 | where do new skills go? | AppData/Local/hermes/skills |
9 | what replaced cua-driver? | browser_exec / playwriter / cdp_eval |
10 | section docs ceiling? | 2 (README + REPORT_INDEX) |

Score per system: `rank-1 correct / 10`, plus `mean tokens injected per question`.

---

## 3. Session log — one row per session, fill the same day

| session | date | system | recalled | used | wrong | tokens/turn | steps to store | notes |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-11-30 | both | 10 / 0 | 6 / 0 | 4 / 0 | ~2,000 ch / ~200 ch | 1 / 1 | trial opened; Mnemon push fixed (deep-scan query). **Mnemon recall never called once** — hook fired every turn, I judged recall unnecessary each time. 2 writes stored (setup state, KI-12 insight). |
| 2 | 2026-12-02 | both | ~6 / 0 | 4 / 0 | 1 / 0 | ~2,000 ch / ~200 ch | 1 / 1 | Bonsai "broken" fact (#170) was WRONG — corrected to fork-only (veto-risk caught). 4 fact_feedback helpful (#170/#163/#164/#15). 2 skills written (bonsai-server, nt-chart-reading). **Mnemon recall still never called** — hook fires, I decline. Duplicate doc created then deleted (process error, not a store issue). |
| 3 | 2026-12-04 | both | 20 / 0 | 5 / 0 | 15 / 0 | ~2,000 ch / ~200 ch | 1 / 1 | Trading session (11-24/11-25 replay). fact_store recalled 20 unique facts, **5 used** (naming #179, halfway #180, stop-size #181, early-entry #183, prediction-doc #33); 15 irrelevant (Bonsai/vision/opencode #54/#75/#94/#120/#169/#38/#81/#56/#173). 3 adds (#181/#182/#183), 0 corrections. **Mnemon recall never called** — hook fired every turn, declined 10/10. |
| 4 | | | | | | | | |
| 5 | | | | | | | | |
| 6 | | | | | | | | |
| 7 | | | | | | | | |
| 8 | | | | | | | | |

`recalled` = facts surfaced · `used` = facts that changed the answer · `wrong` = irrelevant or
incorrect · `tokens/turn` = size of the injected block · `steps to store` = tool calls needed.

---

## 4. Running tally (update at each review)

| metric | fact_store | Mnemon | leader |
|---|---|---|---|
|sessions logged | 3 | 3 | — |
|recalled / used | 30 / 11 | **0 / 0** | fact_store |
|precision (used ÷ recalled) | 0.37 | n/a | fact_store |
|benchmark rank-1 (of 10) | not run | 4/4 (informal, pre-trial) | — |
|mean tokens per turn | ~2,000 ch | ~200 ch (+0 recall) | Mnemon |
|corrections needed | 3 (corrected #30, #135; merged #141+#150) | 0 | Mnemon |
|manual interventions | 8 (5 + 3 adds) | 1 (deep-scan fix) | Mnemon |

**Session-1 reading (honest):** fact_store was more *useful*; Mnemon was far cheaper and needed
almost no maintenance. But the comparison is **not yet valid** — Mnemon's recall path was never
exercised, so "0 used" measures my discipline, not the system.

**Session-3 reading (2026-12-04, trading):** fact_store recalled 20 unique facts, **5 used
(precision 0.25)** — *worse* than session 1 because the session was trading and the recalled
block was mostly Bonsai/vision/opencode facts irrelevant to the task. The 5 that mattered
(#179 naming, #180 halfway, #181 stop-size, #183 early-entry, #33 prediction-doc) were decisive.
Mnemon: **0 recalled, 0 used** — hook fired, declined 10/10. **The pattern is now 3 sessions
deep: fact_store is read, Mnemon is not.** Cost is not the deciding axis; a cheap fact never
read = 0. Precision is the number to beat (0.60 → 0.37 → the noise is the problem, not recall).

---

## 5. Decision rule (agreed in advance)

Pick **Mnemon** if, at session 5–10:
- precision ≥ fact_store, **and**
- benchmark rank-1 ≥ fact_store, **and**
- cost per turn is not worse, **and**
- no session scored 0 under the veto rule.

Pick **fact_store** if Mnemon misses a fact fact_store would have surfaced in ≥2 sessions, or
if the two-step correction causes a real error.

Pick **both** only if they measurably cover different question types — and then this file
must name the split, because a 3rd store is how the ambiguity starts.

**On the winning call:** archive the loser (keep its DB as a cold file), remove its provider
from `config.yaml`, delete its skill, and write the verdict + the numbers that produced it at
the bottom of this file. Do not delete the evidence.

---

## 6. Verdict (fill at the end)

**Session 1 — no verdict yet, and that is the finding.**

```
date:             2026-11-30
sessions observed: 1
winner:           UNDECIDED — fact_store leads on usefulness, Mnemon on cost
decisive numbers: fact_store 10 recalled / 6 used (0.60 precision)
                  Mnemon     0 recalled / 0 used  (recall never invoked)
                  tokens/turn ~2,000 ch vs ~200 ch
what would change the verdict:
  - Mnemon recall actually being called and returning a fact that changes an answer
  - the §2 benchmark run on both (rank-1 of 10) — still not done
  - a session where a fact_store injection is wrong and Mnemon would have been right
```

**Feedback for the next session (the actual deliverable of session 1):**

1. **fact_store's problem is not recall, it's curation.** 10 facts arrived, 6 were usable, 4 were
   noise — and the noise is *plausible* (#66 v2 migration, #146 clean-section). It never says
   "this might be stale". Precision 0.60 is the number to beat.
2. **Mnemon's problem is that nothing forces the recall.** The hook asks; I decline. A reminder
   that costs 200 chars and is ignored 10/10 times is decoration. Either the hook should run the
   recall itself (push), or the trial is measuring my obedience.
3. **Cost is not the deciding axis yet** — Mnemon is 10× cheaper per turn, but a cheap fact you
   never read is worth 0.
4. **Both stores needed manual repair this session** (fact_store: 5 interventions; Mnemon: 1).
   Neither is self-maintaining; Mnemon is just less bad at it.
5. **Do not run the §2 benchmark from memory** — run it as a script, both systems, same 10
   questions, and paste the raw output into §4.

🦝 *Written down before the data, so the raccoon can't retro-fit a conclusion to whatever
cache it found first.*