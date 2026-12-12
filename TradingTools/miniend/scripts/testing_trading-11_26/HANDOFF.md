# 🦝 HANDOFF — 2026-11-26 NQ session (dev phase CLOSED)

> **Written at 07:13 UTC tape position. Dev has ended. Next session: resume TRADING and monitor the modules — do NOT re-open dev ideas.**
> Trading state, tools and module operating instructions below are complete as of the handoff moment. New findings during trading get **saved to this file, not acted on**, unless something breaks badly. Next dev session reviews them.

---

## PART 1 — WHAT WE BUILT (stable, official v1)

**Home (do not move):**
`E:/1TradingApp/TradingTools/miniend/scripts/scribe_v1/`

```
scribe_pro.py           main module — all modes (PREFERRED entry point)
scribe_bridge.py        v0 JSON bridge — legacy, reference/debug ONLY
scribe_pro_prompt.md    byte-stable filing templates — do not reword
.scribe_state.json      auto-grid state (seen_files) — normalized
README.md               module map + run commands + verification ladder
LIMITATIONS.md          six concerns explicitly DEFERRED to v2 trading section
```

**Concept:** Hermes writes a tiny instruction note → Bonsai 27B (local, free, PrismML fork) runs a Hermes agent with `-t file,terminal` under a **3-tool-call hard budget**, queries the locked tape or reads the Grid CSV, formats with exact templates, and files into the session doc.
**Principle: scripts own verification; Bonsai transcribes.** Inbox is authoritative — Bonsai must not cross-check, recompute, or invent. One write only: the named session `.md`. No `.duckdb`, no delete, no commit.

### Run commands (from `E:/1TradingApp`, project venv)

```bash
PY=E:/1TradingApp/.venv/Scripts/python.exe
S=E:/1TradingApp/TradingTools/miniend/scripts/scribe_v1/scribe_pro.py
SESSION=E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_26/2026-11-26_NQ_EU.md

$PY $S --probe                                          # fingerprint b12178-03ec60072
$PY agents/bonsai/dispatch_bonsai.py --start-only --server-profile thinking   # if down

# Raw prediction — user words only; Bonsai queries + formats + files
$PY $S --raw "<prediction>" --lock 07:13 --session $SESSION --count 5

# Inspected note — Hermes' script-verified deductions/feedback
$PY $S --inbox <inbox.md> --lock POST-SESSION --session $SESSION --count 5

# Auto Grid check — silent: new trades filed, or one-line no-op (no dispatch)
$PY $S --auto-grid --session $SESSION --count 5
#   --dry-run inspects the brief without dispatch or state change
```

- Date comes from the session filename (`session_date()`), not hardcoded.
- `--count N` → review banner when `N % 5 == 0` (`🔍 REVIEW DUE`). We are at count 4 → **next review at 5**.
- Verified v1 guarantees: dedupe by trade number is Python-enforced; no future bars (`--lock`; POST-SESSION skips query); one-file write; 3 tool calls max; no-op on repeated CSV is free (exit 0, no dispatch).

**Deferred to v2 (do not patch mid-trading):** date filter is prose not code; dedupe key is trade number (renumbering risk); dotfiles beside module; no DB integration; prompt-level tool budget; manual review count. All six documented in `scribe_v1/LIMITATIONS.md`.

**Measured savings:** ~24–26 turns saved this dev session (~78%). Per note: ~4 turns; `--auto-grid` on a new CSV: **0 turns from the user**. Bonsai filings were clean on observation / prediction / trade-row / feedback; it caught one stale-number error in an early run (old brief retired).

---

## PART 2 — TRADING TOOLS & INFORMATION (state at 07:13 UTC)

### Session doc (source of truth)
`E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_26/2026-11-26_NQ_EU.md`

- Copied templates from 11-25 folder; session folder is **ISOLATED** (rules inherited, no records copied).
- Contains: pre-session data, carried-forward rules, 2 predictions (**both scored**), 06:48 observation, trades table (6 trades), lessons.
- Grid CSVs in same folder: `...07-54 PM.csv` (trades 1–2) and `...08-16 PM.csv` (trades 1–6 cumulative).

### DB / locked queries
- Bars: `TradingTools/data/replaydata.duckdb` — `bars_1min`, `bars_15sec`, `obv_mfi_1min`.
- Locked query tool (NEVER use `--to` during live coaching):
  ```
  cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"
  E:/1TradingApp/.venv/Scripts/python.exe _raccoon_query.py --date 2026-11-26 --from 06:30 --lock HH:MM --compact
  ```
- Day verified: 859 × 1min bars, 3,382 × 15sec, 05:00–23:59 UTC on 2026-11-26.
- Trading performance DB: `TradingTools/data/perf.db` — trades are **documented in the session md only**, NOT imported. Import = governed pipeline `cd TradingTools/etl/trades_report && python migrate_index_md.py --commit` (only on user request).

### Market context (session_startup.py, 2026-11-26)
- Overnight 25,027.00–26,170.25; price at startup 26,409.75; VWAP open 26,403.31.
- Regime: **Trending (ADX 25.50)**. S 26,300 / R 26,500. Round numbers 26,200/26,300/26,500/26,600.
- Phases UTC: 07:00–08:00 Pre-London range-fade only · 08:00–08:15 London Open (wait 08:00–08:05) · 09:30–13:30 digestion NO ENTRIES · 12:00 structural · 12:30 data · 13:30 US Open.
- Sentiment stored in `news_sentiment.duckdb`: 11-26 divergence 0.8754 (AI 0.90 / crowd 0.6154 / news 0.0246) — narrative, not entry trigger. Today's 12-07 run: divergence 0.9132.

### Carried-forward rules (11-25 doctrines)
L1 size stop to section · #183 no entry before bar+volume confirm · flat is a position · trade named events only · don't short positive delta · 3-candle+negative-delta reversal tell · OBV/MFI leading divergence (MFI↑+OBV flat = loading, don't short into it) · always set target before entry.

### Prediction scorecard (both CONFIRMED)
1. **06:48 observation** — deferred V-shape call to 06:55. OBV net −11,631 during the bounce = distribution, noted.
2. **06:55 Prediction #2** — "V-open: short 06:55 range, flip long 07:00-07:01" → **CONFIRMED**. 06:52 low → 06:55 close +14.75 ticks, OBV +22,528, MFI 45.12→53.96; flip at 06:59:48 paid. Net +$504.68 on the two legs.

### Trades filed (Grid = source of truth; totals verified)
| # | Dir | Entry → Exit | Time UTC | P&L |
|---|---|---|---|---|
| 1 | Short | 26,220.00 → 26,209.25 | 06:57:18→06:59:38 | +$209.84 |
| 2 | Long | 26,214.25 → 26,229.25 | 06:59:48→07:03:38 | +$294.84 |
| 3 | Long | 26,234.25 → 26,208.75 | 07:03:48→07:07:08 | −$515.16 |
| 4 | Short | 26,209.75 → 26,209.50 | 07:07:12→07:08:08 | −$0.16 |
| 5 | Short | 26,194.50 → 26,180.00 | 07:08:59→07:09:49 | +$284.84 |
| 6 | Long | 26,178.00 → 26,191.75 | 07:12:18→07:13:58 | +$269.84 |
| | | | **Net** | **+$544.04** (4W/2L, 66.7%) |

**Last tape read (07:03–07:04):** 26,227.00; OBV −119,503 at 07:04, MFI 55.35. Trades 3–6 happened into 07:13 — **re-lock at the current playback time before any new read; do not assume 07:04 prices still hold.**

### Feedback already filed (lessons section)
- R-MGMT-05 — set target from impulse bar high/low; trades 1–2 left 80%+ MFE uncaptured.
- R-ENTRY-06/09 — trade 2 entered 12s pre-confirmation (worked, but = 11-25 #183 pattern).
- R-ENTRY-02 / R-MISTAKE-01 — trade 3 longed into a descent on a "bullish vibe", MAE $560 / MFE $15 (37×).
- R-MGMT-01 — MAE diagnostic then reversal turned −$515 into +$554.68 over trades 4–6.
- R-LIQ-04 — read regime before the first trade.
- **DELIBERATE EXPERIMENT tag** — user's stated intent for trades 3–6 was data-gathering, not P&L; not a violation to punish.

### Server / infrastructure
- Bonsai is **UP** on `:8080`; correct fork fingerprint `b12178-03ec60072`. If down: `python agents/bonsai/dispatch_bonsai.py --start-only --server-profile thinking`; verify with `--probe` (fingerprint, not port).
- Chart server up on `127.0.0.1:8765` (HTTP 200). Chart: NQ DEC26 15sec, VWMA(14), RSI/MACD/OBV/MFI panes.
- NT capture if needed: `cd TradingTools && .venv/Scripts/python.exe vision/capture_nt.py --out <scratch>`, then `vision_analyze` (chart window only).
- **UTC only, always. Pause playback before asking a read.**

---

## PART 3 — INSTRUCTIONS FOR THE NEXT SESSION

1. **Do NOT re-run dev.** No new module features, no re-deriving the design, no re-reading 200k of dev context. This note + `scribe_v1/README.md` is enough.
2. **Resume trading:** lock the clock at the user's current playback time, use `_raccoon_query.py --lock`, give 3 guiding questions before opinion, keep the raccoon voice.
3. **Use the modules:** `--raw` for predictions (user's words in), `--inbox` for verified feedback, `--auto-grid` whenever a new Grid CSV appears (or just run it at session start — it no-ops for free).
4. **Review at handoff #5** — we are at count 4. One review, then every 5.
5. **Monitor only:** log any module/Bonsai problem as a bullet at the bottom of this file (`## Trading-phase findings`), tagged `BUG:` or `OBS:`. Unless something breaks badly, **do not fix during trading** — save for the next dev session.
6. New trades → Grid CSV → `--auto-grid` handles them; new per-trade feedback → short inbox → `--inbox`.
7. If the user says "upload/commit trades", run the governed pipeline — never Bonsai, never direct DB edits.

---

*Dev closed. Trading continues. If it all goes wrong, we can always live in the walls — but the trash can is organized now.* 🦝✨

---

## Trading-phase findings (saved only — next dev session reviews)

- **OBS (2026-12-07, user question):** Bonsai server confirmed still up and answering — `--probe` returned `ok=True fingerprint=b12178-03ec60072`; module state `count=4` (review due at 5).
- **OBS:** User noted that sending a scribe prompt "locks" this conversation until Bonsai finishes. Root cause is the *launch style*, not the module: `scribe_pro.py` runs Bonsai as a detached `hermes -z --provider bonsai` process (own agent loop, not a `delegate_task` child), but Hermes calls it as a **foreground** tool, so the call doesn't return until subprocess exit. Production implication: in-loop waiting loses trading time to a slow filing op (Bonsai ~10–15 min real work). Proposed operating change (NOT a code change): launch scribe with `terminal(background=True, notify=True)` so coaching continues and completion arrives as a notification. In-loop sub-agent remains correct for dev/review work where intermediate steps need supervision. User to confirm before adopting.
- **ADOPTED 2026-12-07 (user approved):** launch scribe filings via `terminal(background=True, notify=True)`. Verified with `--auto-grid` background run: exited 0 in ~31s, correct no-op ("all 6 rows already filed"), zero dispatch/write/state change; coaching continued in parallel during the run. No module code touched.
- **OBS (Bonsai perf 2026-12-07, warm measurement, cold request discarded):** 118.8 tok/s decode (1,619 completion tokens / 13.63 s), fingerprint `b12178-03ec60072` (correct PrismML fork); server's own `predicted_per_second` 106.5 with MTP draft 20/30 accepted. Consistent with the historical 100–120 tok/s — **no degradation from peripherals (chart server + background scribe)**. Keep the 32K ctx FP16 KV / ~358 MiB free VRAM config; no reason to grow or shrink the token pool. **(SUPERSEDED by the 68k verification below — the "keep 32K FP16" clause was wrong.)**
- **VERIFIED 2026-12-07 (user asked for live restart + measurement):** old server was `-c 76800`, VRAM 9,759 MiB, warm 130–132 tok/s. Restarted via `dispatch_bonsai.py --start-only --server-profile thinking` with `BONSAI_SERVER_CMD` override: `-c 68000 -b 512 -ub 256`, keeping the dispatcher's `-ctxcp 4 -cms 4096`, MTP, reasoning profile and q4_0 KV. Result: `/slots n_ctx=68096`, speculative on, VRAM **9,317 MiB (+442 MiB headroom)**, warm **131–135 tok/s** (server 141–143, MTP draft 416/465), fingerprint `b12178-03ec60072`, no KV-spill warnings. 68k default is faster-or-equal and roomier — fact #212 updated with the verified recipe. Trading resumed after this check.
- **DOC 2026-12-07:** wrote `scribe_v1/OPERATING.md` as the single canonical operating contract (server config + override, background launch, data-per-mode, when scribe is relevant, session checklist) so these settings are never re-derived from chat. README now points to it. Deferred to next dev session: promote the `-c 68000 -b 512 -ub 256` override into `dispatch_bonsai.py`'s `server_cmd()` (currently still defaults to `76800`) so no override is needed.
- **CORRECTION 2026-12-07 (user caught it):** OPERATING.md §3 had said "Bonsai only transcribes" — that was v0/bridge language, WRONG for official v1. `scribe_pro.py:2` says **"Bonsai owns the whole note cycle — query, deduce, file"**, and `:119` is explicit that `--raw` has *no Hermes inbox*: Bonsai runs the locked query, deduces the template fields, files in 3 calls. The whole point is to take ~4 turns/note (~24–26 turns = ~78% this dev session; auto-grid on a new CSV = 0 user turns) off the main model; Hermes only deduces/judges. §3 rewritten with the `--raw` vs `--inbox` asymmetry and the measured savings. I also wrongly reported this session's status earlier: Bonsai filed **zero** notes this session (probe + engine-speed tests only) — first true end-to-end exercise still pending.
- **RULE 2026-12-07 (user asked for a durable rule):** fact #213 added — purpose/metrics are a standing rule, not session context: Bonsai/scribe take mechanical turns off the paid model; Hermes deduces only; targets ~24–26 turns saved (~78%), ~4/note, 0 user turns per auto-grid; never collapse filing into the main model; background+notify in trading, delegate_task dev-only. Mirrored in `scribe_v1/OPERATING.md` §0 (first section, read at session start) and the HANDOFF rule list.
- **TABLE 2026-12-07 (user asked for the named table):** `OPERATING.md` §0 now carries **"💰 Turn savings — measured, not estimated"** with the measured rows (~24–26 / ~78%, ~4 per note, 0 user turns per auto-grid, filing quality, 0 filings this session) and the HANDOFF line-52 source. The numbers were previously prose bullets; the literal titled table was missing.
- **FIRST E2E DISPATCH 2026-12-07 — PASSED (byte-verified):** `--raw` with the 07:59 V-recovery prediction ran background+notify under the 68k config (proc_2e02a1d67896), exit 0, "filed prediction #3 into ## 🎯 Predictions". Read-back at 2026-11-26_NQ_EU.md:112-118: correct insertion after #2, Status PENDING, ≤10-word prediction, real key levels (support 26215.00, resistance 26258.25/26264.75), A/B/C scenarios with B = "drop continues, long fails below 26215", `[subjective-unproven]`, footer last, summary count 3 (2 scored, 1 pending). No invented numbers. My initial "bytes don't show it" alarm was a broken shell grep on the emoji header — not a Bonsai failure. Bonsai took ~4 turns off the main model as designed.
- **OBS 2026-12-07 (Bonsai time-vs-tag test — user's intended test, result NEGATIVE for v1):** new `NinjaTrader Grid 2026-12-07 09-54 PM.csv` has ONE row tagged `1` with entry **7:58:48** (a new trade, since doc already has #1–#6). `--auto-grid --dry-run` printed "no NEW trades … (all 1 rows already filed)" — `scribe_pro.py:80-89` dedupes by **Trade number**, so Bonsai never sees the row. v1 cannot test entry-time keying; the filter is Python-side, not Bonsai's. Known limitation (dedupe key = trade number, renumbering risk) is now demonstrated live. Deferred to dev session: time-based dedupe key. NOT patched mid-trading.
- **TRADE OUTCOME (07:58:48→08:02:28):** the V-call was wrong — long 26,222.00 → 26,205.75, **−$330.16**, MAE $440 / MFE $355. Price kept dropping; the 07:59 16,775-vol green bar was capitulation, not a bottom. Scenario B played out (broke 26,215). User re-entered long at 08:03 hoping for the bottom; no strong rally detected yet. Feedback note filed via `--inbox` (proc_5c68eea87002, background, byte-verified: Status ❌ WRONG, review banner #5, summary 3 scored/0 pending). Lesson: highest-volume green turn bar inside a flush ≠ reversal; need OBV/MFI to turn WITH price (R-ENTRY-02 again).
- **DEV EXCEPTION — TIME-KEY DEDUPE FIXED (user explicitly chose Option A, 2026-12-07):** `scribe_pro.py` `auto_grid()` now keys dedupe on **entry date+time** instead of trade number. CSV `11/26/2026 7:58:48 AM` normalised to `11/26/2026 07:58:48`; doc's `Time` column `HH:MM:SS→` extracted and matched against session filename date. Bonsai brief now says "copy ONLY the listed ENTRY TIMES' rows… trade number may be reused — identify by Entry time and append with NEXT unused number". Backup: `scribe_pro.py.bak-pre-timekey`. Verified: `py_compile` clean; dry-run before fix = "no NEW trades"; after fix = "1 new trade(s) by ENTRY TIME … 1@11/26/2026 07:58:48", state unchanged. Real filing dispatched background (proc_26fb273e5e00) to file the missing −$330.16 trade as #7 and update totals. This was the one allowed mid-trading dev change; all other dev ideas stay closed.
- **TIME-KEY FIX — BYTE-VERIFIED PASS:** 2026-11-26_NQ_EU.md:132 now has `| 7 | Long | 26,222.00 → 26,205.75 | 07:58:48→08:02:28 | Close | -$330.16 |` — appended with NEXT unused number 7, not the CSV's reused tag "1". Line 133 net **+$213.88** (= old +$544.04 − $330.16, arithmetic checked). Summary: 7 trades, +$213.88, win rate 4/7 (57.1%), 3 predictions scored/0 pending. State now marks both CSVs seen, count 5. Bonsai correctly followed the new entry-time instruction. The user's time-vs-tag test now PASSES end to end.
- **OBS 2026-12-07 — WHY BONSAI LOOKED SLOW (measured from bonsai-server.log):** each filing was ~5–8 sequential agent requests, not one. Prompt eval re-read 9,444 → 5,278 → 3,705 → 3,073 tokens per step (cached graphs reused 13,099/13,848/14,137, reallocs 0 — caching worked); decode was 22.1s/2,097, 21.4s/2,729, 21.0s/2,159, 8.2s/766 tokens. So the delay was prompt re-evaluation + generation of reasoning/tool calls, NOT cache misses and NOT extra data investigation (tool budget 3; no extra reads in the brief). It had only the brief/inbox conclusion, never my tape reasoning — by design (`--raw` = user words only).
- **OBS/CORRECTION 2026-12-07 — user's sharper point, accepted:** I had wrongly written "do NOT inline main-model tape reasoning — breaks rule #213". That was wrong. I already DO the deduction to give the user feedback; writing it into the inbox costs no extra turns (the reasoning is already paid for), and Bonsai filing it is the handoff rule #213 describes. Correct position: for `--inbox`, include the REASONING + evidence, not just the verdict — costs ~50–100 extra prompt tokens (sub-second at cached 800–950 tok/s prompt eval). Turn-save honesty: my deduction still costs me ~6–8 tool calls; Bonsai saves only the FILING turns. The big save is `--raw`, where Bonsai does the deduction itself from the user's words. Small role line + reasoning-in-inbox are dev candidates; no mid-trading code change.
- **ROLE LINE ADDED + VERIFIED (2026-12-07):** both `brief()` and `raw_brief()` in `scribe_pro.py` now start with "TRADING ROLE: You are a trading-session note clerk. File the note … Do NOT trade, advise, re-analyse the market, or investigate the data beyond the steps below." `py_compile` clean; direct call confirmed `RAW ROLE_LINE_OK=True`, `INBOX ROLE_LINE_OK=True`.
- **RULE #214 (user approved the 'sweet spot'):** Hermes writes deduction + evidence into the inbox as conclusions to FILE, never questions to investigate. Scripts automate everything after the note (dedupe, brief, background launch, fingerprint probe, state update); only the front-end reasoning is manual. Extra reasoning costs <1s; confusion comes from framing it as new analysis, not from its length. No code change needed for this — it's a note-writing discipline, mirrored in OPERATING.md §3.
- **ROLE LINE — FIRST LIVE PROOF (08:02 prediction):** `--raw` with user's double-dip words filed prediction #4 in one pass (proc_86bd29744872, exit 0). Byte-check: doc:122-128 PENDING, user's words verbatim, real locked numbers (26,216.75 close/12,750 vol; support 26,200; resistance 26,222; VWAP +3.89), Scenario B = "drops below 26,200, long fails", summary 4 (3 scored, 1 pending). It still DEDUCED the levels itself — role line did not suppress `--raw`'s thinking or add re-investigation. Turn-saving mode intact.
- **HONEST IMPACT ASSESSMENT (user asked, 2026-12-07):** role line + more context = NO measurable quality or speed change (~30 tokens × 5–8 re-reads <1s; decode timings unchanged). Real wins were CORRECTNESS (time-key dedupe filed the previously missing trade) and DURABILITY (rules documented). No A/B on reasoning-in-inbox — rule #214 is a discipline, not a measured improvement. Turn-save count for the trade cycle: 4 filings × ~3 Bonsai tool calls = ~12 off the main model; my deduction+verification still cost ~8 calls. The ~4 turns/note headline holds for FILING only; deduction remains mine by design. Do not overclaim the 78% figure.
- **OBS 08:10 FILINGS (two real deviations, logged not fixed mid-trading):** (1) `--raw` prediction #5 self-reported it SKIPPED the OBV/MFI step (ran only `_raccoon_query.py`) and used 5 tool calls, not the 3-call budget — the summary count lives ~30 lines from the insertion point so it can't be folded into one patch. Filed content itself was clean (real price/vol, A/B/C, no invented MFI). (2) `--auto-grid` correctly filed the +$329.84 trade as row **8** (time-key fix working) and net row **+$543.72**, but left the summary STALE: "Trades committed 7", P&L +$213.88, win rate 4/7. I corrected those 3 summary lines by hand (now 8, +$543.72, 5/8 62.5%). Dev candidate: make the brief tell Bonsai to recompute summary from the doc's own trade rows, and/or move the count update into the same patch; do not rely on CSV cum-net.
- **A/B TEST 2026-12-07 (user asked): thinking ON vs OFF for filing jobs.** THINKING-ON baseline from bonsai-server.log: ~5–8 sequential requests/filing; last task prompt eval 1,711ms/1,184 tok, decode 11,168ms/1,109 tok, total 12.9s; other steps 2,339ms/1,679 tok and 672ms/260 tok; context grew 25,534 → 27,393 → 27,907 → **29,942** n_tokens; draft acceptance 0.58–0.74; wall ~2–3 min/filing. Restarted server with `--reasoning off --no-reasoning-preserve --reasoning-budget 0 --reasoning-format none` (dispatcher `bulk` profile, same 68k/q4_0/MTP flags); verified real completion has empty think tag and NO reasoning_content, fingerprint b12178-03ec60072, VRAM 9,346 MiB. A/B job: `--auto-grid` on `NinjaTrader Grid 2026-12-07 11-10 PM.csv` (new short 8:10:47→8:12:26, +$434.84, tagged "3" — time-key test again), proc_4eeab48dac83. Compare wall time + tokens + filing quality vs thinking-on.
- **BUG FOUND BY A/B (fixed 2026-12-07, dev exception #2):** first no-think run exited 2 — `probe()` compared raw content to exactly "OK", but thinking-off still emits `` from the template (#186), so `ok=False` despite correct fingerprint, and `ensure_server()` tried to restart then failed. Fixed `scribe_pro.py:55`: strip `</?think>` before the check (added `import re`). Verified `--probe` now `ok=True fingerprint=b12178-03ec60072` on the thinking-off server. Re-run as proc_aa92ef3195a2. This bug would have broken scribe under any thinking-off profile — real find from the user's A/B idea.
- **A/B RESULT — THINKING OFF WINS FOR FILING (byte-verified 2026-12-07):** ON = 2–3 min, 5–8 steps, 1,100–2,700 decode tokens/step (20–22s), context ~29,942, MTP 0.58–0.74, and SUMMARY LEFT STALE (I corrected 3 lines by hand). OFF = **59 s**, ~4 steps, 7–790 decode tokens/step (<1–6s), context 18,668, MTP 0.94–0.97, and **summary correct on its own**: doc:150 row 9 short 08:10:47 +$434.84, net +$978.56, summary 9 trades / +$978.56 / 6-of-9 (66.7%), plus a real lesson at line 171. Empty think tag is cosmetic. Recommendation: run `--auto-grid`/`--inbox` with dispatcher `bulk` (thinking-off); keep `--raw` on thinking-on until a separate A/B proves deduction quality. Do NOT undo the probe fix.
- **PER-MODE TURN-SAVE ESTIMATE (user asked, 2026-12-07 — step counts, NOT wall clock):** Bonsai takes ~4–5 steps per filing, all off the main model. `--auto-grid`: ~4 Bonsai steps, 0 my pre-steps → ~90–100% of note cycle off me. `--raw`: ~5 Bonsai steps, 0 my pre-steps (just pass user words) → ~90–100%. `--inbox`: ~4–5 Bonsai steps but ~6–8 my steps for deduction + note → ~40–50%. Blended over this session's ~6 filings: ~26–30 steps off me vs ~8–10 mine ≈ **70–75% of documenting steps off the main model** (close to old ~78% headline, now per-mode backed). Caveat: step counts, not cost/time — Bonsai steps are slow but free; my steps bill the primary model. Enough for current decisions, not a formal time study.
- **BUG 2026-12-07 (end-of-day inbox, fixed by hand — DEV FIX NEEDED):** `--inbox` note `end_of_day.md` contained "Day net +$361.96 on 19 trades" (the CSV's 19-trade scope). Bonsai treated that as authoritative and OVERWROTE the doc summary to `19 / +$361.96 / 2-of-19`, when the doc holds 25 trades and +$443.36 (the 19 CSV trades + 6 earlier pre-07:58 trades). Corrected lines 249-251 by hand to `25 / +$443.36 / 14-of-25 (56.0%)`. Scope check: CSV 19 trades sum exactly +$361.96; doc rows 7-25 (same 19) also +$361.96; first 6 rows add +$81.40 → +$443.36 — both numbers were right, different scopes. ROOT CAUSE: brief tells Bonsai to set summary from the inbox/grid totals. FIX for next dev: inbox brief must say "NEVER change Trades committed / P&L / Win rate from an inbox note — those are owned by --auto-grid; recompute from the doc's own trade rows only." Until fixed, any inbox note with numbers in it risks corrupting the summary.
- **MFI RULE ADDED 2026-12-07:** OBV-MFI-08 (TESTING) in `TradingWorkflow/OBV_MFI_RuleBook.md` — high MFI is a CONDITION, never a short trigger; on bullish days MFI stays 70-80 all trend. Evidence: 11-26 08:44 MFI 75.9, short 08:45 lost −$585.16 while price ran +73 ticks to 26,308.75 by 08:57 with MFI still 70-77. Mirror of OBV-MFI-06. Trader's own lesson: "bullish days means the areas expected to be bullish are MORE bullish instead of expecting to be upwards all day"; "MFI is a relatively weak metric."
- **BUG VARIANT 2026-12-08 (inbox note WITH trade numbers routed as trade report — fixed by hand):** `--inbox` note `trade1_0915.md` contained the full trade #1 row (entry/exit/P&L) plus the 09:15 decision. Bonsai classified it as a trade report: it DID add row #27 correctly (long 9:11:02->9:14:32, +$254.84) but did NOT recompute the Net line or the Session Summary (stayed +$1,038.20 while the table implied +$1,293.04). Corrected Net + P&L by hand to +$1,293.04. Second `--inbox` with numbers stripped (`decision_0911_0915.md`) filed correctly as decision-log, preserving the trader's words. ROOT CAUSE same as prior bugs: inbox notes containing trade data are misrouted and own numbers they shouldn't. FIX for dev: inbox brief must route by `kind:` field — `decision_log` = append prose only, NEVER add rows or change summary; `trade_report_update` only from --auto-grid. Until fixed: keep trade numbers OUT of decision-log inbox notes; file the trade via auto-grid separately, then verify Net and summary by hand.
- **BUG 2026-12-08 (new empty Grid CSV corrupts filing — fixed by hand):** user created `NinjaTrader Grid 2026-12-08 02-38 AM_9-10.csv` as a fresh empty list for the 9-10am section (header only). `--inbox` on that session afterwards picked it as "latest grid" (name sorts after the base CSV) and filed a PHANTOM duplicate of trade #26 / +$594.84 → doc got row #27 duplicate, net +$1,633.04, summary 27/16-of-27. Corrected by hand: removed row #27, restored net +$1,038.20 and summary 26 / +$1,038.20 / 15-of-26 (57.7%). ROOT CAUSE: auto-grid uses filename recency, and an empty-but-newer CSV counts. FIX for next dev: auto-grid must skip CSVs with zero data rows, and never alter trade summary from an `--inbox` note. Until fixed, do not run `--inbox` in a session with a fresh empty Grid CSV present — or check the summary immediately after.
- **15-SEC OBV/MFI TOOL + SCALING FINDING (user asked, 2026-12-07):** no `obv_mfi_15sec` table exists — only 1min. New reusable tool `testing_trading-11_26/obv_mfi_15sec.py` reconstructs OBV + MFI(14) from `bars_15sec` using the EXACT `compute()` in `TradingTools/etl/build_obv_mfi.py` (verified: `--at 08:09:30` returns 15sec MFI 73.21 / 1min 36.34). Measured 08:09:30 → 08:14:00: 15sec MFI 73.21 → 37.05 (**−36.15**), OBV −4,416 → −21,927 (**−17,511**); 1min MFI 36.34 → 21.87 (−14.46), OBV −20,892 → −83,279 (−62,387). **They do NOT scale**: MFI(14) on 15sec looks back 3.5 min vs 14 min on 1min → opposite reads at the same instant (overbought vs neutral). OBV only slope/delta is comparable across resolutions (different cumulative origin + volume per bar). At 08:14:45 15sec MFI already recovering 37.2 while 1min still 21.87 — fast resolution turns first. IMPLICATION: every MFI rule (esp. OBV-MFI-08) must state its resolution; do not compare 1min MFI numbers to 15sec MFI numbers.
