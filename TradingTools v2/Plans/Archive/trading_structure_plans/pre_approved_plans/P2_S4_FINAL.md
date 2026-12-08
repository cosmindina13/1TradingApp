# P2-XHIGH OPEN — S4 (old model)

## 0. Target + why this one
S4 is the most load-bearing and most internally inconsistent plan. It carries the disposition of the largest content block (old Feedback/ sessions + archive, plus the 11-24 split) and contradicts S1, S2-xhigh and S5 in at least four places. The other plans have converged (S2/S3 xhigh carry ID ranges, file names, folder destinations); S4 has not.

## 1. What the existing plan(s) already got right (keep)
- The keep/merge/archive shape: old Feedback sessions -> D-SESSION-REPORT-ARCHIVE, CSVs -> D-EVIDENCE-DB flatten, findings JSON -> D-EVIDENCE-DB, templates merged into the canonical template.
- The section-mapping table (§2) is the right instrument — it is what makes the merge mechanical. Keep it, re-keyed to S2's final 8 sections.
- "One day file per date" (07-28 Session1+2) and "one summary per session" are sound.
- The risk's core concern — flattening old-model analysis (scorecards, interpretations, cluster P&L) into generic tables — is real; carry it forward.

## 2. Improvements (concrete, numbered — what to change and why)

1. **Re-resolve the 11-24 split: migrate, not archive.** S4 §1 says the 11-24 four-file split "→ ARCHIVE as one merged session report", but S1 §1/§4 says 11-24 is one of the 5 CURRENT reports migrated into session/ with deletions applied, and S2-xhigh already names the target files (2026-11-24_NQ_EU.md, 2026-11-25_NQ_0800-0900.md, 2026-11-25_NQ_0900-1000.md). The 4-doc split is the old-model artifact; its content's destination is the current session report, not the archive. Change to: MERGE into the current session report (8 sections); only unmergeable leftovers go to archive. This is the biggest fix: the current session is the working state of the new model; archiving it deletes it.

2. **Fix the 08-10 byte-identity contradiction.** S1 says "one copy of each byte-identical 08-10 pair" (two pairs, md5 dc7778c7.../d659ac7f...). S4 says only 08-10_NQ_MID.md is a copy of 08-10_NQ_US.md (with a corrupt filename: "2026-08-010_NQ_US.md" — an impossible date). S5 says the filled 08-10 report (wearing template_NQ_EU_session.md) is the only surviving record and is re-filed as an orphan. These cannot all be true. Resolution: the 08-10 group has one orphan (the filled template, re-filed as a session report) plus one byte-identical pair (the two other 08-10 files); verify with md5 before step 5. Fix the "08-010" typo to the real filename.

3. **Re-key §2 to S2-xhigh's 8 sections and drop stale additions.**
   - "Prediction ... (keep as core; add scorecard)" contradicts §3 ("Prediction Scorecards — redundant, dies") and S2-xhigh (prediction outcome kept as a short comparison). Remove "add scorecard"; keep the prediction block as S4 with a short outcome comparison.
   - "Session summary → S8 (one summary per session, at end)" contradicts S2-xhigh, where session-summary metrics die entirely (they duplicate the trades table; the net row is the single source). Change to: session summary metrics → TRADES (net row); no separate summary section.
   - "Keep session structure section? → recommend yes" contradicts S1 ("exactly ONE session_template.md (8 sections)") and S2's design. Remove the 9th section; fold regime/time-of-day mapping into Header or Measured Facts.

4. **Retire the EU/US vs time-of-day question.** S4 §4 asks "per-region file for now" — but the actual current reports are already region+window-named (11-24 EU full-day; 11-25 split 0800-0900/0900-1000). The decision is already made by the data: per-region/per-window, as S2-xhigh names. Remove the open decision, cite S2-xhigh §4.

5. **Pin destinations to the locked label vocabulary.** The map §5 says the vocabulary must be locked before S3 starts, but S4's own dispositions use free-text destinations not in S3-xhigh's locked set. S4 should cite only locked destinations (D-SESSION-REPORT-ARCHIVE, D-EVIDENCE-DB, D-GUIDANCE, D-RULES, D-SESSION-TEMPLATE) and map each block to a locked label.

6. **Make the 08-03 template merge conditional.** S4 §1 asserts the 08-03 template pair merges, but §5 says byte-identity is unverified. Move both to "measure before building"; keep the disposition conditional.

## 3. Second-order effects the existing plan missed
The old session reports (07-27, 07-28, 08-03) are the only sources of certain evidence blocks (prediction scorecards, subjective/supported/disproven interpretations, cluster P&L). S4 proposes merging them into the 8-section template, but S2-xhigh §6 says the S6/S8 fields (MAE/MFE, exit-quality score, violations by R-ID, L-IDs) are NEW — no prototype produced them. The old scorecard/interpretation content has no home in the 8 sections: it is not a trade, not a lesson, not a rule. The merge would either drop it as "decorative prose" (wrong — it is data) or force a new section (contradicts the 8-section contract). Fix: these blocks are EVIDENCE, not report content — flatten them into D-EVIDENCE-DB keyed by session + trade ID, and let S8 (Lessons) reference them by ID. Old reports merge as structure only. Same principle S3-xhigh §7 applies to the rulebook, which S4 never applied to its own richest material.

## 4. Open decisions + my recommendation

- **11-24 split: archive or migrate?** Recommend migrate (§2.1). Load-bearing; getting it wrong loses the working current session.
- **08-10 orphan: delete or re-file?** S5 already recommends re-file. S4 should adopt it, not treat 08-10 as a pure duplicate.
- **Session summary: keep in S8 or drop?** Recommend drop (per S2-xhigh); the net row is the single source.
- **9th section (session structure)?** Recommend drop; fold into Header/Measured Facts.

## 5. What must be MEASURED before building

- Re-measure the 08-10 group with md5 to resolve the "two pairs" vs "one pair + orphan" contradiction (S1 vs S4 vs S5).
- Reconcile the current-report file list for 11_24/11_25 (S1 says 5; S2-xhigh names 3) before migration step 4.
- Verify the 08-03 template pair (byte-identity + which is canonical).
- Verify the "subset duplicate" claim for 2026-07-27_Session_Live.md vs _0815.md.
- Measure old scorecard/interpretation evidence (line count, unique trade rows) to size the D-EVIDENCE-DB flatten job.
- Confirm which findings JSON files are live vs stale.

## 6. One risk
The 11-24 split is the only current session still in active work. If the "archive" disposition executes before this correction, the working current session is deleted and the new template has no live example to validate against — the whole S2 rebuild loses its ground truth. Fix the disposition before any migration step touches 11-24.
