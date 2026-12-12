# Bonsai 27B vs main-model critique — 11-24 plan comparison

Reviewer: raccoon. Both judged against the reports only; no 11-24 outcome used.
Main-model critique = `11-24_trading_critique.md` (call it **M**, 21-row scorecard).
Bonsai critique = `bonsai_critique_11-24.md` (call it **B**, ~400-word, 4-part).

## Citation reliability
- **B: 6/6 cited numbers verified** against the actual reports (07:00 41.2%/p=1.000; 08:00 82.4%/p=0.013; §4 83–87%; French §H 10/17 DOWN + 1/17 UP invisible; news 0.877/0.70/0.90; 07:29–07:31 16/17 two impls; 50.8% <20pt, 56.8% FULL, 12-min lag). Zero fabricated stats.
- **M: every quoted number matches too** (independently grepped earlier in session).
→ Both are factually clean. The difference is COVERAGE and INTERPRETATION, not accuracy.

## Where they AGREE (high confidence both are right)
1. 07:00 is NOT an anchor (B: chance, p=1.000 · M: §3 chance, §4 volume 08:00-only).
2. 08:00 is the only real anchor (B explicit · M §4 volume edge 08:00).
3. News divergence 0.877 ≠ direction; it's a low-conviction/no-edge day (B "no edge" · M "sign error, size down").
4. The plan has NO stop/size/invalidation (B proposes one · M §8 flags it).
5. Legs mostly give back (B: 56.8% consumed/12-min lag · M: §5 mean 69.2%).

## Where they DIVERGE — each caught something the other missed
**Bonsai-unique (adds real value):**
- **French §H structural blind spot:** Bonsai says the tool is one-directional so "RESOLVED_DOWN 10/17" is an *artifact*, not a directional fact (1/17 UP is invisible). M cited 10/17 DOWN as a usable base rate for exit timing and did *not* stress the artifact. → **Bonsai is sharper here** (report line 270 backs it).
- **Concrete stop rule:** B gives a grounded exit ("50% retrace within 10 min; <20pt leg → 3-bar reversal"). M only says "add a stop." → **Bonsai more actionable.**
- **07:29–07:31 window (16/17, two implementations):** B flagged it as the clean non-round-hour signal. M instead flagged recurrence §C 07:02 (13/17). Different clean windows, both valid — B's is the stronger rate.

**Main-model-unique (Bonsai MISSED these):**
- **§7 padding INVERSION** — M calls it the single decision-changing error ("fade vs chase"). **Bonsai never mentions §7 padding at all.** Biggest B gap.
- **§4 volume at the wrong hour** nailed explicitly by M; B only implies it via "07:00 is chance."
- **§5 "half" vs measured 69.2%** — M catches the optimism gap; B silent.
- **smc §B direction (8D/9U, 6/17 disagreement)**, **french H2 clock (median 40 min, end 08:09)**, **§9 Limits unread**, **recurrence §C 07:02** — M's five "more to extract"; B lists none of these.
- **Granularity fixes:** 07:04→07:07, V-shape overcall, 20/120 leg magnitude — M audits line-by-line; B does not.

## Tally
| Dimension | Winner |
|---|---|
| Citation accuracy | tie (both clean) |
| Catching decision-changing errors | **M** (§7 inversion) |
| Granular per-section audit | **M** (21 rows vs B's 4 points) |
| Independent insight not in the other | **B** (tool blind spot) + **M** (padding, H2 clock) |
| Concrete exit rule | **B** |
| Coverage of "missed extractions" | **M** (5 vs B's 3, different lists) |

## Verdict
Bonsai is a **reliable, well-cited second opinion — trustworthy for what it says, but INCOMPLETE.** It will not hallucinate numbers and it corrects the trader's core premises (07:00 not guaranteed, news no-edge, tool blind spot), and it goes further than the main model by proposing a concrete stop. But it is **not exhaustive**: it missed the §7 padding inversion entirely and the per-section over-reads that the main model caught.

**Use it as:** a fast, independent sanity check that will surface the big load-bearing corrections and a usable exit rule — read it, trust its numbers, but do NOT treat it as a substitute for the line-by-line audit. **Do not rely on Bonsai alone to catch a subtle inversion** like §7 padding.
