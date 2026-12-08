# P2-S6 — SKILLS (xhigh, improved)

## 1. Skill vs reference (the rule, aligned to S1 tree)
A skill is a procedure ("what to do"), ≤200 lines of pure procedure, loaded by default. A reference is stable data ("what is true"), any length, never loaded by default, pulled in on demand. If a block is both, split: the "do" part stays in the skill, the "true" part moves to a project reference.
Placement: skills stay GLOBAL (.hermes/skills, one copy — S1 line 21); references go PROJECT (TradingTools v2 tree), because they are tied to this project's file/DB paths. Reference pointers inside skills must use the final S1 tree paths (rules/, session/template/, reference/) — never the old paths.

## 2. The 3 surviving trading skills (what stays, what moves to a reference)
- **miniend** — keep: the "how to query" procedure (query DuckDB/perf.db, run session metrics, spike analysis). Moves: query-catalog.md → rules/query-catalog.md; perf.db.schema.md → rules/perf.db.schema.md (both already in the S1 tree, so this is pinning, not relocating).
- **raccoon-coach** — keep: session start protocol + time-jump lock + in-trade analysis. Moves: post-session review — the review *procedure* stays in the skill; the review *output* goes to the 8-section template (S8 Lessons, S2-xhigh §1) and its evidence (scorecards, interpretations, cluster P&L) flattens to D-EVIDENCE-DB keyed by session+trade ID (S4-xhigh §3). The medium run's "template or trade-analysis reference?" ambiguity is resolved by S2/S3/S4.
- **daily-events** — keep: two-pass resistance detection, buildup, sell-off measurement procedure. Moves: event window definitions → rules/Daily_Events_UTC.md (S1 tree). quick-checklist.md stays as a standalone reference (it is a lookup, not a procedure).

## 3. How skills stay small (size target, split rule)
- Line target: every skill under 200 lines of pure procedure (miniend ~150-180, raccoon-coach ~200, daily-events ~180).
- Turn target (from the user's Phase 1 spec: "small enough so it takes 5 turns just to get to them"): a skill must be loadable in one read and executable without chasing more than one reference lookup per step. Line count is the proxy; the turn target is the real constraint.
- Split rule: apply the "what to do" vs "what is true" test to every block; any "true" block moves to a project reference. References may be long, never loaded by default.

## 4. Improvements over the medium run (numbered — what to change and why)
1. **Resolved the post-session review ambiguity.** Medium left it as an open decision ("template or trade-analysis reference?"). S2-xhigh fixed the 8-section shape and S4-xhigh §3 ruled that review evidence is D-EVIDENCE-DB material, not report content. Decision closed: procedure stays in the skill, output goes to S8, evidence goes to the DB.
2. **Pinned reference destinations to the S1 tree.** Medium said "move to project references" without naming files. query-catalog.md and perf.db.schema.md already live in rules/ in S1 — the improvement is that the skill's pointers must now reference the final tree paths, and the rebuild must not rename them.
3. **Added the turn-based size target.** Medium only specified lines. The user's Phase 1 spec demands the 5-turn reach target — added as the governing constraint, with lines as the measurable proxy.
4. **Added the locked-vocabulary pin.** Map §5 requires one locked label vocabulary before S3 starts; S3-xhigh §3 defines it. Skill blocks that move into references must carry locked labels (e.g., PROCESS.WORKFLOW for the session start protocol), or the rebuild cannot route them mechanically.
5. **Closed the "6 dev skills" decision differently.** Medium deferred it as out of scope. Correct framing: the 6 non-trading global skills are unrelated to this rebuild and untouched — but the 3 trading skills become project-coupled (their references live in the project tree), which is a new property the medium run never stated (see §5).

## 5. Second-order effects the medium run missed
The skills stay global but their references move into the project tree — after this rebuild, the global skill store contains 3 skills that only work inside this project. If Hermes is run in any other directory, those skills load with dead reference paths. The medium run treated "global skills + project references" as a non-issue. Fix: each skill's reference section must carry an explicit project-root anchor (e.g., "references live at TradingTools v2/rules/") and a one-line "if the project tree is missing, do not guess — report it" guard, so a stray load fails loudly instead of silently using stale knowledge.

## 6. Open decisions + my recommendation
- daily-events quick-checklist.md: standalone reference or merged? Recommend standalone (it is a lookup, not a procedure) — kept from medium, unchanged.
- The 3 skills' current line counts vs the 200-line target: recommend measuring before the trim (S1 migration step 9), since the targets (150-180/200/180) are unmeasured estimates.

## 7. What must be MEASURED before building
- Line-by-line comparison of daily-events window definitions vs Daily_Events_UTC.md (overlap not yet confirmed).
- Overlap between raccoon-coach's post-session review section and the 8-section session report template (now narrowed to procedure-only overlap, since output goes to S8/DB).
- The 65% duplicate claim between trade-analysis.md and TradingRuleBook.md (unmeasured — S3-xhigh §5).
- Actual line counts of all 3 skills (to validate the <200-line target and the per-skill estimates).

## 8. One risk
Moving windows and post-session review into references before measuring overlap risks silent loss of the only copy of a procedure — which breaks the whole "one copy only" goal. Mitigation (carried from medium): measure overlap first; and per §5, add the project-root anchor guard so a broken reference path fails loudly rather than silently.
