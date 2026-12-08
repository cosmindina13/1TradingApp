# P2 POLISH — cross-section improvements (pass 1)

## 1. Per-section improvements (S1..S6, one line each — what to change and why)
- **S1:** Add a `tooling/` folder (D-TOOLING) — S5 §2 routes scripts there but the S1 tree has no such folder. Also resolve `event-list.md`, listed in both rules/ (line 7) and index/ (line 16).
- **S2:** Resolve the "5 current reports" (S1) vs 3 named (S2) gap; the 2 unnamed reports are a measurement item, not an assumption.
- **S3:** Close R-MGMT-07 now (RETIRE + tombstone recommended). Audit the locked vocab — SESSION.PRE-LONDON / SESSION.LONDON-OPEN / MANAGEMENT.POSITION-SIZE map to no labelled rule. Activate the dormant REPORT.* labels when the S2 template is built.
- **S4:** The "11-24 four-file split" is the old-model 4-doc template artifact, not 4 live reports — scope migrate to actual report files; replace the "pair + orphan" 08-10 model with a measured md5 matrix.
- **S5:** Assign ownership of the D-EVIDENCE-DB schema + writer (every other section dumps into it; none names the store); reconcile the findings count (53 unexamined + 1 read = 54).
- **S6:** State the 200-line target as a proxy and the 5-turn reach target (Phase 1 spec) as the governing constraint; make the project-root anchor guard a mechanical check.

## 2. Cross-section seams to smooth (label vocab, naming, build order, cross-refs)
- **One label vocabulary, one home.** S3 §3 is the only ID/label source; S5/S6 cite, never redefine.
- **Dormant REPORT.* labels must be activated.** S2's sections 4/5/7/8 are exactly those dormant blocks; old content routes to them during the merge.
- **Build order.** S3 label pass → S2 template build → S5 disposition → S4 flatten → S1 migration → S6 skill trims. S1 builds the template (step 3) before the label pass.
- **D-EVIDENCE-DB has no owner.** S4, S5, S6 all dump into it; none names the schema or writer. S5 owns schema + writer; S1 keeps the folder.
- **S1 migration step 7 names no docs.** Only reference/pattern-log.md lands in reference/ (S2 §2, S5 §1); name it so the step is executable.
- **Skill placement.** Skills stay global (.hermes/skills); references live in the project tree. Never duplicate a reference into a skill.

## 3. Second-order effects the six plans miss when read together
- **Backfill is absent from every plan.** Rebuilt reports have empty mandatory S6/S8 fields (MAE/MFE, exit-quality, violations, L-IDs); no plan says backfill from bars_1min or leave empty until next live session.
- **Old reports don't fit the 8-section template.** Scorecards/interpretations/cluster P&L have no field in S2 and S5 only produces the skeleton — they need D-EVIDENCE-DB with a schema first.
- **Append-only vocabulary vs "drop the 9th section" conflict.** Drop blocks, never labels; dropped blocks leave tombstone labels.
- **Global-but-project-coupled skills.** If the tree moves, the 3 global skills break with dead reference paths; the S6 anchor guard only helps if the tree path is stable.
- **09 (trading-reference.md) under-specified.** S3 §4.1 / S5 §1 merge the 13 unique blocks into the rulebook; S3 §2 also gives 09 a thin-wrapper survivor — die or pointer stub?

## 4. Open decisions that remain + my recommendation
- **R-MGMT-07 (S3):** RETIRE + tombstone.
- **08-10 group (S1/S4/S5):** md5 matrix first.
- **5 vs 3 current reports (S1/S2):** measure, assign destinations.
- **9th section (S4):** drop as a block drop with labels tombstoned.
- **D-EVIDENCE-DB ownership (all):** S5 owns schema + writer; S1 keeps the folder.
- **09 (trading-reference.md) disposition (S3/S5):** merge + delete 09, or keep as pointer stub?
- **event-list.md placement (S1):** rules/ or index/.
- **Backfill for current reports (S2/S5):** DB-backfill at migration, or leave empty?

## 5. What must be MEASURED before building
- md5 matrix of the whole 08-10 group (incl. the "2026-08-010_NQ_US.md" corrupted filename).
- md5 matrix of the whole 08-03 group (incl. the template pair).
- Confirm the 5 current session reports by name; reconcile S2's 3.
- Verify R-MGMT-07 in the appendix (line range) before retiring.
- Read TradingRuleBook.md lines 121-1080 (S5 D1, single-source check).
- Line counts of all 3 skills vs the 200-line target (S6).
- DB: MAE/MFE and OBV/MFI per bar in bars_1min for the current sessions (S2).
- Line count + unique trade rows of old scorecard/interpretation evidence (S4).
- event-list.md actual location (rules/ or index/).
- Locations of the 13 unique 09 blocks (S3/S5).

## 6. Top risks
1. S2 cites rule IDs S3 never labels (R-MGMT-07) — silent broken cross-reference tree-wide.
2. 08-10/08-03 byte-identity contradictions — wrong disposition deletes the only surviving record.
3. D-EVIDENCE-DB has no schema/owner — the flatten principle fails without a designed store.
4. Global skills with project references break if the tree path moves.
5. Rebuilding current reports with empty mandatory S6/S8 fields — no backfill rule, new format looks hollow.
6. 09 (trading-reference.md) disposition under-specified — merge into rulebook vs thin-wrapper survivor.
7. The 5 current reports are not fully named — S1 says 5, S2 names 3.

## 7. Pass log (what you changed this pass; write "none found" if nothing real)
- Rewrote a prior pass-1 draft that had unverified claims presented as measured (a full 5-report list; "08-10 orphan is 2026-08-10_NQ_EU.md"); replaced with measurement items. Prior draft backed up to scratch.
- Added the D-TOOLING/tooling/ folder gap (S5 references it, S1 tree does not) — missed by the prior draft.
- Added the dormant REPORT.* label activation seam (S2 sections 4/5/7/8 map to S3's dormant labels).
- Added the S3 vocabulary audit: SESSION.PRE-LONDON / SESSION.LONDON-OPEN / MANAGEMENT.POSITION-SIZE map to no labelled rule.
- Corrected S4's "11-24 four-file split" framing (old-model 4-doc template artifact, not 4 live reports).
- Removed garbled 08-10/08-03 md5 bullets (stray parenthesis, duplicated 08-10 bullet) and near-duplicate risk entries.
- Added D-EVIDENCE-DB ownership, the backfill gap, and the 09 (trading-reference.md) disposition conflict.
- Reconciled the 53-vs-54 findings count (53 unexamined + 1 read = 54).
