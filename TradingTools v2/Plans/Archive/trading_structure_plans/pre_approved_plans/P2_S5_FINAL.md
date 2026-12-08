# P2-S5 — TEMPLATES + SCRIPTS (xhigh, improved)

## 1. Template disposition (template -> KEEP / CHANGE / REMOVE, aligned to S1 tree + S2 8 sections)

- TradingRuleBook.md -> KEEP: rules/ (D-RULES); single source of truth; 860 unread lines gate D1.
- TradingRuleBook-index.md -> CHANGE: rules/; appendix becomes single index (S3 §1); 8 tag/cross-ref blocks die.
- trading-reference.md -> CHANGE: pointer stub per S3-xhigh §2 (13 unique blocks); merge into rulebook coaching section (S3 open decision 1).
- trade-analysis.md -> CHANGE: skeleton + 3-level framework fold into session/template/session_template.md; pattern library dies.
- template_11_25_session.md -> CHANGE (input): 4-doc skeleton + prediction block feed ONE new session_template.md (S1 §1); 6 standing rules die as copies, cited by R-ID (S2 §3).
- template_NQ_EU_session.md -> REMOVE: filled 08-10 report wearing a template name; skeleton absorbed; 08-10 content re-filed as orphan (S4-xhigh).
- template_NQ_EU_patterns.md -> CHANGE: 25-field schema + 5 heuristics + event-log survive as pattern-log schema (session/template/); event entries + 14-day aggregates die -> replaydata.duckdb; log -> reference/pattern-log.md (S2-xhigh §2).
- 11-24_trading_prep_9_10am.md -> KEEP: session/template/pre_session_prep.md (separate document type, S2-xhigh §4).

## 2. Script disposition (script -> KEEP / IMPROVE / REMOVE)

- _raccoon_query.py -> KEEP (improve): query-ai-scripts/ (D-TOOLING); core replay query; fix hardcoded --levels, parameterize --mid-setup, f-string SQL (S3 DATA.SQL-PARAMETER).
- session_startup.py -> IMPROVE (merge): keep overnight H/L, VWAP, first-bar queries + phase schedule; old template + un-smoothed ADX die (D3 pre-build).
- chunk_writer.py -> REMOVE: free-tier ~8KB payload workaround; note in TOOL-ISSUES.md.
- benchmark_subagent.py -> REMOVE: one-off Sep-2026 benchmark; selection is now sync_free_agents.py.
- TOOL-ISSUES.md -> KEEP consolidated: #2/#3/#4/#5/#11 live; #1/#7/#10 dated; #6 obsolete.
- measure_*.py / event_phase_classifier_* (Trading sessons/) -> ARCHIVE or D-TOOLING (S4 §1).

## 3. The duplication map (what dies)

- 08-10 filled content (template_NQ_EU_session.md) — re-filed orphan (S4-xhigh).
- trading-reference.md rule content — 1:1 in TradingRuleBook.md; 13 unique blocks merge into rulebook.
- trade-analysis.md pattern library + duplicate fields — die; skeleton survives in session_template.md.
- template_NQ_EU_patterns.md event entries + 14-day aggregates — DB-derivable (replaydata.duckdb).
- 53 unexamined findings files — evidence only (S1 §3).
- 4-doc-per-session split (template_11_25_session.md skeleton) — dies with merge into one 8-section file.
- chunk_writer.py, benchmark_subagent.py — die entirely.
- 08-10 byte-identical pair (md5 dc7778c7.../d659ac7f...) — keep one, kill the other (S1 §3).

## 4. Improvements over the medium run (numbered — what to change and why)

1. **trading-reference.md: REMOVE -> CHANGE.** Medium said the file dies entirely, but S3-xhigh §2 measures 13 unique blocks not in the rulebook — killing it loses the only copy. Merge target: the rulebook's coaching section (S3 open decision 1).
2. **template_11_25_session.md: KEEP -> CHANGE (input, not target).** S1 §1 mandates ONE new session_template.md (8 sections) and S2-xhigh kills the 4-doc split; its 6 standing rules die as copies, cited by R-ID (S2 §3).
3. **Resolved the 08-10 contradiction.** Medium: "only surviving record"; S1: two byte-identical pairs; S4: one pair. Corrected: one orphan (re-filed) + one pair (one copy dies) — verify by md5 before step 5.
4. **Pinned fixes to locked labels/destinations.** f-string SQL fix cites S3 DATA.SQL-PARAMETER; ADX fix (D3) flagged pre-build; pattern log: schema in session/template/, cross-session log in reference/pattern-log.md (S2-xhigh §2).
5. **Added the pre-session prep file** (11-24_trading_prep_9_10am.md -> session/template/pre_session_prep.md), missed entirely by the medium run (S1 §5, S2-xhigh §4).

## 5. Second-order effects the medium run missed

The 11-25 merge IS the S2 8-section build: the old 4-doc split had no S3/S6 fields (MAE/MFE, exit-quality, violations by R-ID), so the new template has empty mandatory sections for every past session — the trader skips them or fills with guesses (S2-xhigh §6 failure mode). Mitigation: merge produces only the 8-section skeleton, placeholders marked DB-derivable (MAE/MFE from bars_1min, OBV/MFI for S7), never free text.

## 6. Open decisions + my recommendation

- D1: Are lines 121-1080 of TradingRuleBook.md the single source of truth? Rec: measure before removing trading-reference.md / trade-analysis.md.
- D2: Orphaned 08-10 session — delete or re-file? Rec: re-file as standalone report (S4-xhigh).
- D3: Regime indicator — proper Wilder ADX? Rec: proper ADX (not comparable across sessions).
- D4: Are all 53 unexamined findings files machine evidence? Rec: findings/ = EVIDENCE-only (S1 §3: all 54).
- NEW: 08-10 group structure — one orphan + one pair (S1/S5) or one pair only (S4)? Rec: md5 first.

## 7. What must be MEASURED before building

- Read TradingRuleBook.md lines 121-1080; verify rule mapping for trading-reference.md / trade-analysis.md.
- Sample the 53 findings files (grep for script-output markers) to confirm EVIDENCE-only.
- Grep for external call sites of _raccoon_query.py / session_startup.py.
- Verify session_startup.py output dir (Trading sessons/).
- Verify 08-10 orphan status AND re-measure all 08-10 files by md5 to resolve the pair/orphan contradiction.
- Re-derive the 14-day pre-London aggregates from replaydata.duckdb (DB-derivability).

## 8. One risk

The "single source of truth" call rests on 860 unread lines of TradingRuleBook.md; if those rules carry content not mirrored in trading-reference.md / trade-analysis.md, removals are premature and rules are lost without a holder. S3-xhigh's 13-block survivor list mitigates this, but only after measurement.
