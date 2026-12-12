# Scribe v1 — Operating contract (live trading)

> Canonical answer to: *what server settings, how to launch Bonsai, what data it gets,
> how to call scribe without blocking trading, and when scribe becomes relevant.*
> Read this ONCE at session start. Do not re-derive settings from chat history or
> scattered fact-store entries. Fact-store #212 is the machine-readable mirror.
> Verified live 2026-12-07. Dev closed — do not patch mid-trading.

---

## 0. WHY THIS EXISTS — the rule you must not forget

**Bonsai + scribe_v1 exist to take mechanical note-cycle turns AWAY from the main
(paid) model. Hermes only DEDUCES.** Fact-store #213 is the durable mirror of this rule.

- Official v1 (`scribe_pro.py:2`): **"Bonsai owns the whole note cycle — query,
  deduce, file."** `--raw` takes the user's words ONLY (no Hermes inbox): Bonsai runs
  the locked query, reads OBV/MFI, deduces the template fields, files in 3 tool calls.
- **Measured result / performance target from the dev session (HANDOFF 11-26 line 52):**
  **~24–26 turns saved (~78%)**; **~4 turns per note**; **`--auto-grid` on a new CSV =
  0 turns from the user**. Bonsai filings were clean on observation / prediction /
  trade-row / feedback, and it caught one stale-number error in an early run.
- **Never collapse this back into the main model to "save a tool call"** — doing the
  filing inline is exactly the failure the module was built to eliminate.
- **The sweet spot (rule #214):** Hermes writes deduction + evidence into the inbox as
  **conclusions to file**, never questions to investigate. Everything after the note is
  scripted: dedupe, brief, background launch, fingerprint probe, state update. Only the
  front-end reasoning is manual — that's "Hermes deduces". Extra reasoning costs <1s;
  confusion comes from framing it as new analysis, not from its length. This is a
  note-writing discipline, not a code change.
- Launch scribe **background + notify** so Bonsai's ~10 min never blocks trading;
  `delegate_task` (in-loop) is for supervised dev work only.
- **Server profile by mode (measured 2026-12-07):** `bulk` = reasoning OFF — use for
  `--auto-grid` and `--inbox` (mechanical filing): 59s vs 2–3 min, ~4 steps, no stale
  summary. `thinking` = reasoning ON — use for `--raw` until a separate A/B proves
  deduction quality off. Switching is one flag: restart with
  `dispatch_bonsai.py --start-only --server-profile <thinking|bulk>`; both profiles
  keep 68k q4_0 / MTP / -b 512 -ub 256 via `BONSAI_SERVER_CMD`.
- **Probe compatibility:** `scribe_pro.py::probe()` strips `</?think>` before the
  exact-"OK" check, because thinking-off still emits an empty think tag from the
  template. It works on BOTH profiles — do not revert it, and don't "fix" the empty
  tag by changing server flags.
- **Cost clarification (user asked):** bulk mode does NOT move documentation back to
  Hermes. `--auto-grid`/`--inbox` still file trade rows, net, summary, counts, lessons
  (~59s). Only NEW deduction needs a source: `--raw` (thinking-on, ~2–3 min, 0 Hermes
  turns) or an inbox note where Hermes writes the already-made judgement as conclusions
  (rule #214) and Bonsai files it in bulk (~59s). The trade-off is Bonsai wall time vs
  Hermes tool calls — detached background filing makes the wall time nearly free.

### 💰 Turn savings — measured, not estimated

Measured during the 2026-11-26 dev session (source: `testing_trading-11_26/HANDOFF.md`
line 52). These are observed results against the design target, not projections.

| What | Measured | Target / meaning |
|---|---|---|
| Total turns saved (dev session) | **~24–26** | **~78%** of the session's turns — the module's stated performance target |
| Per note (`--raw` / `--inbox`) | **~4 turns** | main model writes a tiny note; Bonsai queries, deduces, formats, files |
| `--auto-grid` on a new Grid CSV | **0 turns from the user** | pure Python dedupe + detached filing; no main-model turns at all |
| Filing quality | clean on observation / prediction / trade-row / feedback | caught one stale-number error in an early run (old brief retired) |
| This session (2026-12-07) | **0 filings attempted** | probe + engine-speed tests only — first true end-to-end exercise pending |

If a session starts drifting toward "I'll just write the note myself", stop and read
this section. The raccoon does not carry the trash back up the ladder it just crawled down.

"
💰 Turn savings — measured, not estimated
What	Measured	Target / meaning
Total turns saved (dev session)	~24–26	~78% — the module's stated performance target
Per note (--raw / --inbox)	~4 turns	main writes tiny note; Bonsai queries, deduces, formats, files
--auto-grid on a new CSV	0 turns from the user	pure dedupe + detached filing
Filing quality	clean on observation / prediction / trade-row / feedback	caught one stale-number error in an early run
This session (2026-12-07)	0 filings attempted	probe + speed tests only — end-to-end exercise pending
"
---

## 1. Server configuration (default — verified 2026-12-07)

Bonsai 27B must run on the **PrismML fork** (`E:/models/Bonsai-demo/bin/cuda/llama-server.exe`,
fingerprint `b12178-03ec60072`). Stock llama.cpp refuses PTQ1_0 and loads PQ2_0 as
gibberish — never substitute it.

**Default context: 68K q4_0 KV.** Hermes refuses models/contexts under 50K; 68K clears
the 64K delegate gate with slack and cuts file re-load time. FP16 KV caps ~30K and is
never used unless explicitly requested. 90K is the max ceiling, not the default.

The dispatcher `agents/bonsai/dispatch_bonsai.py` still hardcodes `-c 76800` in its
`server_cmd()` (line 63). **Until that is changed in a dev session, override it per launch:**

```bash
cd "E:/1TradingApp"
export BONSAI_SERVER_CMD='E:\models\Bonsai-demo\bin\cuda\llama-server.exe -m E:\models\Bonsai-demo\models\bonsai25-gguf\27B\Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf -ngl 99 -c 68000 -fa on --jinja -np 1 -ctxcp 4 -cms 4096 -b 512 -ub 256 --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-p-min 0.1 --no-reasoning-preserve --reasoning-format deepseek --reasoning-budget 2048 --reasoning-max-tokens-floor 4000 --reasoning-effort-allow xhigh,medium,none,low --reasoning-effort-fallback medium --cache-type-k q4_0 --cache-type-v q4_0 --host 127.0.0.1 --port 8080'
E:/1TradingApp/.venv/Scripts/python.exe agents/bonsai/dispatch_bonsai.py --start-only --server-profile thinking
```

**Why `-b 512 -ub 256`:** at 68K only ~559 MiB free VRAM remains with default batch
sizes; `-b 1024 -ub 685` exhausts the KV cache ("failed to find free space in the KV
cache", "failed to prepare attention ubatches"). The reduced batch frees ~442 MiB.

**Verified measurements (cold first request discarded — it is always ~4–6 tok/s):**

| | old `-c 76800` | default `-c 68000 -b 512 -ub 256` |
|---|---|---|
| `/slots n_ctx` | 76800 | **68096** |
| VRAM | 9,759 MiB | **9,317 MiB** (+442 MiB headroom) |
| warm decode | 130–132 tok/s | **131–135 tok/s** (server 141–143) |
| MTP draft | — | 416/465 accepted |
| fingerprint | b12178-03ec60072 | b12178-03ec60072 |

Also: launch with GPU free — starting above ~9,800 MiB used makes Windows page weights
to RAM and collapses speed to ~4 tok/s. Probe with a real completion, not a port check:
`python scribe_v1/scribe_pro.py --probe` must print `fingerprint=b12178-03ec60072`.

---

## 2. How to run scribe during trading (non-blocking — the whole point)

**Bonsai runs DETACHED, never as a blocking Hermes sub-agent of the trading conversation.**
`scribe_pro.py` shells out to `hermes -z --provider bonsai -m bonsai-2.5-27b -t file,terminal`
— its own agent loop with its own budget, not a `delegate_task` child. The original
"lock" came from Hermes calling it as a **foreground** tool, so the call waited on
subprocess exit. Fixed by launch style, not code:

```
launch scribe with terminal(background=True, notify=True)
```

- Trading coaching continues in the foreground while Bonsai formats and files.
- The completion arrives as one notification; no polling, no waiting.
- `delegate_task` (true in-loop sub-agent) remains correct ONLY for supervised dev work
  where intermediate steps need inspection. It has a 13-step / 300s cap and would
  re-create the lock — never use it for live filing.

Verified 2026-12-07: `--auto-grid` launched in background exited 0 in ~31s, correct
no-op, zero dispatch/write/state change, coaching continued in parallel.

---

## 3. What data Bonsai gets (and does not get) during trading

**The whole point: Bonsai takes turns away from the main model; I only deduce.**
Per the official v1 design (`scribe_pro.py:2`: *"Bonsai owns the whole note cycle —
query, deduce, file"*) and the last handoff's measured savings: **~24–26 turns saved
(~78%)** across the dev session; **~4 turns per note**; `--auto-grid` on a new CSV =
**0 turns from the user**. So the main model does only the deduction/judgement —
reading the tape, deciding the bias, setting the target — and hands the mechanical
note cycle to Bonsai. That is the division of labour; do not collapse it back into
the main model to "save a tool call".

**What Bonsai gets, per mode (this is the contract):**

| Mode | Brief contains | Bonsai does |
|---|---|---|
| `--raw "<prediction>" --lock HH:MM` | **your words only**, no Hermes inbox | runs the locked query **itself**, reads OBV/MFI, **deduces the template fields** (status, key levels, scenarios, `[subjective-unproven]`), formats, files — 3 tool calls |
| `--inbox <file> --lock POST-SESSION` | Hermes-verified deductions/feedback | formats and files; inbox authoritative — no cross-check or recompute; POST-SESSION skips bar query |
| `--auto-grid` | newest Grid CSV path + Python-side dedupe result | files only NEW trade rows; no-op is free (exit 0, no dispatch) |

Note the asymmetry: in `--raw` **Bonsai deduces**; in `--inbox`/`--auto-grid` the
numbers are already script-verified and Bonsai must copy them verbatim. Both are
"take turns off the main model" — neither should be done by me inline.

Hard rules: no future bars (`--lock`), one write only (the named session `.md`), 3 tool
calls max, no `.duckdb`, no delete, no commit, no invented values (missing → `N/A`).
Templates in `scribe_pro_prompt.md` are byte-stable — do not reword.

**Locked query tool** (never `--to` during live coaching):
```
cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"
E:/1TradingApp/.venv/Scripts/python.exe _raccoon_query.py --date YYYY-MM-DD --from HH:MM --lock HH:MM --compact
```
UTC only. **Pause playback before a read.** Re-lock at the current playback time — never
assume a previous read's prices still hold.

---

## 4. When scribe becomes relevant

- **Prediction to record** → `--raw` (your words, locked tape).
- **Per-trade feedback / verified deduction** → short inbox → `--inbox`.
- **New Grid CSV appeared** → `--auto-grid` (or run at session start; it no-ops free).
- **Nothing to file** → do nothing. Flat is a position; a no-op costs zero turns.
- `--count N` → review banner when `N % 5 == 0` (currently count 4 → review at 5).

Findings about module/Bonsai behaviour during trading go to the session HANDOFF's
`## Trading-phase findings` as `BUG:` / `OBS:` — saved, not fixed, until a dev session.

---

## 5. One-line checklist for any new session

1. Server down? launch with the §1 `BONSAI_SERVER_CMD` override, verify with `--probe`.
2. Scribe calls? launch background + notify; never foreground.
3. New tape read? pause playback, `--lock HH:MM`, UTC, 3 guiding questions before opinion.
4. New CSV/feedback? `--auto-grid` / `--inbox` in background.
5. Something odd? log `OBS:`/`BUG:` in HANDOFF, keep trading.

*If it all goes wrong, we can always live in the walls — but the trash can is organized.* 🦝✨
