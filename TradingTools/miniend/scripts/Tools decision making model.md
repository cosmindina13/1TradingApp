Proof: 5 files, one call, $0, and it caught what the worker botched
I fed it the census you'd get from grep + a spec_from_file_location scan, then asked five noul questions:

consumption_0910.py p(live)=0.9987 LIVE ✓ event_london_opening.py p(live)=0.9642 LIVE ✓ legs.py p(live)=0.9968 LIVE ✓ event_0915_1000_patterns.py p(live)=0.9786 LIVE ✓ <- worker retired this one event_0919_drop_scanner.py p(live)=0.7594 LIVE ✓ <- worker retired this one cost 0 · 1,624 input tokens · ~1s

5/5, and the two it flagged as live are the two a worker deleted by grepping only for import. But read the honest caveat: it got them right because the census included the dynamic-load fact. It never looked at the files. Which is the whole design constraint.

So: "can it only follow a predefined template?" — yes, structurally
It is a calibrated judge, not an analyst:

it does	it cannot
answer noul / choice / score over text you hand it	open a file, search the tree, discover anything
return probabilities (0.99 confidence on clean evidence)	compute, count, or add up
32 questions per request, 16K tokens per question, DAG depth 3	remember anything between calls
cost $0, ~1s	verify pixels, run tests, or prove a move
Your doctrine already matches this: script gathers the evidence, model judges, a threshold decides. Where a script can compute equality, the model is theatre.

Where it genuinely pays off, ranked
1. The remaining four section flattens — the biggest, most repeatable workload. Phase 1 of your playbook demands "classify every .py (pinned / relocatable / orphaned)", and today that cost me a regression. A script collects the census (static imports + spec_from_file_location + imported by + declared LO/HI + git age), the model returns the disposition table, you review only the p < 0.9 rows. 40 files ≈ 2 calls.

2. Semantic doc claims — the gap check_doc_claims.py structurally cannot fill. That tool proves a path exists. It cannot catch what I found by hand today: README.md listing event_box_pattern_scanner.py as a live detector when SCANNERS holds only two modules. Feed "this README paragraph" + "these are the actual SCANNERS keys" → noul: "does this paragraph assert something the code contradicts?" That's a real, recurring class of lie.

3. /dev-style cleanup — yes, it fits, as a choice over dispositions. What I did by hand (which of 8 files is superseded) decomposes into: deterministic evidence (grep inbound refs, the file's own STATUS: SUPERSEDED header, last-referenced commit) + one semantic judgement ("is this plan still executed by the newer plan?"). That question is fair game; the ref counts are not.

4. The per-section 8-layer close audit. Model pre-fills the checklist from evidence; you confirm. Saves the mechanical part, keeps the pixel judgement yours — which per your own rule is the part that can't be delegated anyway.

5. Metadata: mostly not its job. registry.json vs section.meta.json vs SECTION_PAYLOADS vs contracts.toml are field-equality checks — that's gen_registry.py --check (charttools C2), a script, and it belongs in run_section --check. The model's only fair slice is prose-vs-code drift.

6. charttools restructuring: skip it. Every gate in that plan is numeric or visual — goldens identical, sha256 unchanged, hover pixel-identical, counts non-zero. A probability model adds nothing and can't see pixels.

Viable routine tasks you actually have
task	cadence	model's role
flatten 10-11am / 11-12am / 12-1pm / 1-230pm	4×, templated	Phase-1 dispositions (proven above)
close audit per section	5×	pre-fill the 15 ticks
doc-claims sweep across scripts/	after every refactor	semantic contradictions
/dev + archive hygiene	ad hoc	supersession triage
news sentiment tagging	daily	choice over your labels, thresholded
The rule I'd hold you to
p ≥ 0.9 → auto-apply. 0.6–0.9 → human queue. < 0.6 → the evidence pack is wrong, go back to the script. Note event_0919_drop_scanner.py scored lowest (0.76) of the five — the least self-evident file got the least confident answer, which is the behaviour you want from a judge.

Data boundary, since it's free tier: send census and metadata, never positions, P&L, or strategy internals.

Want me to build the two that pay first — scripts/tools/decisions.py (types baked, --selfcheck runs the exact call above) and scripts/tools/phase1_dispositions.py (census → typed questions → docs/PHASE0_LOCAL_TOOL_AUDIT.md draft with a threshold queue)? That tool would have blocked this morning's regression instead of me catching it by hand. ✨

















