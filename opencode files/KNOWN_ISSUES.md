# opencode coordinator loop — KNOWN ISSUES

> Living log of **loop / coordinator** issues — the sibling of
> `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md`
> Consult it for loop / dispatch / infra problems.
> **Status:** OPEN | WONTFIX | BY-DESIGN · **Date** = first seen.
> **Audited:** 2026-10-29 (post workflow-test #20261029-0128 findings) — this revision re-checked only `opencode.json`, `.opencode/team/contract.md`, `.opencode/team/README.md`, the `.agents/skills/` directory list, and the live model roster; the entries below were not re-verified one by one.

> **Scope split:** The worker-feedback channel is the generated [`RETRO_INDEX.md`](./RETRO_INDEX.md)
> (60 rows, append-only; per-run detail in `.opencode/team/runs/*/retro.md`). The old
> `KNOWN_ISSUES_WORKER.md` was **retired 2026-12-23** and moved to
> [`_retired/20261029_KNOWN_ISSUES_WORKER.md`](./_retired/20261029_KNOWN_ISSUES_WORKER.md) — history only.
> Consult THIS file when the *coordinator* is hitting loop / dispatch / infra problems.

---

## OPEN

### KI-3 — `search_files` file-glob patterns are fed to ripgrep as regex  [OPEN · 2026-10-26]

**Symptom:** `search_files(pattern="*07-09am*", target="files")` →
`rg: regex parse error: repetition operator missing expression`.

**How to approach:** not fixable from the agent side — the tool routes name-globs
through ripgrep. **Use `terminal` + `find` for NAME searches**; keep `search_files`
for **content** regex only. Never retry the glob form (it fails identically).

---

### KI-4 — `clarify` multiple-choice never renders in the desktop UI  [WONTFIX · known]

**Symptom:** `clarify` returns empty; the user never sees the options.

**How to approach:** ask **numbered plain-text questions in the final response**.

---

### KI-5 — Untracked-file overwrite has no safety rule (DELETED-FILE / OVERWRITE)  [RESOLVED · 2026-10-29 · `.opencode/team/contract.md`:14–19]

**Symptom:** A worker must overwrite a file that is **untracked** in git (`??`).
Verification via `git diff` / `git show HEAD:file` then FAILS with
`fatal: path '...' exists on disk, but not in 'HEAD'` — byte-exactness provable
only *by construction*, not by re-inspection.

**How to approach:** require the **pre-overwrite copy rule** (added to
`.opencode/team/contract.md` DELIVERABLE section):
`cp "$f" "$f.orig"` immediately before the rewrite (same command). For tracked
files, a git baseline suffices; for untracked, the `.orig` copy is mandatory.

---

### KI-6 — Brief/spec duplication causes hand-arithmetic drift  [RESOLVED · 2026-10-29 · `.opencode/team/contract.md`:45–46]

**Symptom:** Worker brief restated `spec.md` content and disagreed numerically
(30 vs 34). Worker picked byte-exact (correct) but the run exposed a drift class.

**How to approach:** brief should **reference `spec.md` by path** and state
"`spec.md` wins" on conflict; never restate numbers/figures.

---


## BEHAVIORAL RULES

> Not bugs — but each cost real tokens when ignored. Follow them at dispatch time.

### B-1 — The MODEL omits `notify`; verify it, and NEVER re-issue a dispatch  [BY-DESIGN · root-caused 2026-10-26]

**Which side the flag lives on:** `notify` is a **Hermes `terminal`-tool parameter**,
and it belongs to the **coordinator's launch call** — NOT to the worker. A dispatch is
`terminal(background=true, notify=true, command="opencode run ...")`, which spawns
`opencode run` as a **Hermes child process**. `notify` = *"Hermes, ping me when THIS
process exits."* opencode's own internal terminal is a separate layer and is irrelevant.

**Root cause (verified from `state.db` → `messages.tool_calls`, 4,943 terminal calls):**
- **NOT config** — no notify key exists (`config_defaults.py` has only `gateway_notify_interval`).
- **NOT Hermes/client** — of the 42 calls that DID emit `notify=True`, **41/41 armed**
  (`notify_on_complete: true` in the result). The feature is 100 % correct.
- **It is the MODEL.** It frequently **does not emit** the optional `notify` param.

**How to approach:** after EVERY background launch, check the result for the
`runs SILENTLY` hint.
- Hint fired → the param was omitted. **Do NOT re-issue the launch** — for a dispatch
  that starts a **DUPLICATE worker**. Fall back to a **single** `process_manage(action="wait")`.
- **Never poll, and NEVER kill+relaunch** — that churn cost ~246K free-tier worker tokens
  in one session.

**FIXED (2026-10-26) — the `auto-notify` plugin.** A user plugin at
`$HERMES_HOME/plugins/auto-notify/` registers a `pre_tool_call` hook returning
`{"action": "modify", "args": {"notify": True}}` for any `terminal(background=true)`
call that did not set `notify`/`notify_on_complete` itself. The engine shallow-merges
that into the tool args (`hermes_cli/plugins.py:1798`), so the launch arms **regardless
of model omission** — the fix lives where the model cannot forget it.

- Explicit `notify=False` / `notify_on_complete` is respected; foreground calls untouched.
- **Plugins are opt-in** — activate with `hermes plugins enable auto-notify` (done).
- It loads at **session start**, so it takes effect on the NEXT session; no tool-override
  capability is needed (hook only).
- **VERIFIED (2026-10-26, next session):** launched `terminal(background=true)` WITHOUT
  emitting `notify` → result echoed `notify_on_complete: true` with **no** `runs SILENTLY`
  hint; the process then exited cleanly and its output was retrievable. The `pre_tool_call`
  hook fires on the live path, not just in the unit test.
- Negative control (unit test of the hook, 6 branches): injects ONLY when
  `background=true` **and** no explicit notify → `{"action":"modify","args":{"notify":True}}`;
  returns `None` for explicit `notify=False` / `notify=True` / `notify_on_complete=True`, for
  foreground calls, and for non-`terminal` tools. Explicit choices are respected.

### B-2 — `--continue` is for continuity; don't resume a *trivial* tail  [BY-DESIGN · measured 2026-10-26]

`opencode run --continue` re-sends the **whole session context as UNCACHED input** on
resume (~59K new tokens measured to finish a ~5K-token tail). **BUT `--continue` is the
RIGHT tool for a genuinely long, multi-dispatch task** — opencode **auto-compacts** when
the window fills (`compaction.auto`, default on), so a long session degrades gracefully
instead of failing. The *"avoid `--continue`"* reading was an over-correction.

**How to approach:** keep ONE task in ONE session and use `--continue` across its
dispatches. Do **not** resume just to finish a small remainder — the full reload isn't
amortized there. Do **not** fragment a task across fresh sessions (that loses the
worker's accumulated context). Compaction config lives in `opencode.json` →
`compaction` (`auto` / `keep.tokens`).

### B-3 — `run --agent` ignores the agent's pinned model  [BY-DESIGN · v2.0.31]

**How to approach:** ALWAYS pass `--model <slug>` explicitly alongside `--agent`, and
verify the model that actually ran **from the DB**, never the on-screen banner.

### B-4 — Optional tool-call params get OMITTED by the model; verify delivery in the RESULT  [FIXED + VERIFIED · root-caused 2026-10-26]

**Symptom:** a tool-call argument is missing from the call the model composed —
`terminal`'s `notify` (the launch then carries the `runs SILENTLY` hint) or
`fact_store`'s `content` (the call errors `Missing required argument: 'content'`).

**Correction to the earlier "transmission" theory:** this is **not** a Hermes-side drop.
`state.db` proves the param was **never in the model's `tool_calls`** — the model simply
did not generate it. Same class as B-1. Omission is more likely on long/complex calls.

**How to approach:** for params the loop depends on, confirm delivery **in the tool
RESULT** (e.g. the `notify_on_complete: true` echo), never assume it was sent. On a miss,
**do not re-send the identical call**; switch mechanism (e.g. write the fact into a file
instead of `fact_store`) — and for a *dispatch*, use `wait` rather than re-issuing.

**RESOLUTION (2026-10-26) — the `auto-notify` plugin. FIXED + VERIFIED.** A Hermes
`pre_tool_call` plugin at `$HERMES_HOME/plugins/auto-notify/` injects `notify=True` for any
`terminal(background=true)` call that did not set `notify` itself; the engine shallow-merges
it before dispatch. Verified live: the launch echoed `notify_on_complete: true` with no
`runs SILENTLY` hint. The fix is at the engine/plugin layer, where the model cannot forget
the param.

### B-5 — Challenge self-imposed caps; let the model use its full window  [BY-DESIGN · 2026-10-26]

The old **"keep a session under ~60K context / start a fresh session per work burst"** rule
was **self-imposed** — it lived ONLY in our own `.hermes.md` +
`opencode_instructions.md` (retired 2026-10-28), and **nothing in Hermes or opencode
enforced it.** It artificially throttled the worker and fought context retention. Removed.

**How to approach:** never impose a context cap the runtime does not impose. Let the
worker run to its model's real ceiling (`big-pickle` / `deepseek-v4.1-flash-free` = **200K**
window; auto-compaction fires ~190K). The **turn cap (`steps: 12`) is the legitimate limiter** —
that is the personal limit, not an invented token number. Before adding any size cap,
ask: *is this Hermes/opencode policy, or is it ours?*

### B-6 — The "128K max tokens" display fallback on the ocproxy free models  [BY-DESIGN · root-caused 2026-10-26]

**Symptom:** the app reports ~128K context for an ocproxy free model whose advertised
window is actually **200K or 1M** (big-pickle=200K, space-bunny-free(archived)=1M).

**Cause:** the `ocproxy` provider (`custom:http://127.0.0.1:8787/v1`) carries **no context
metadata** — `provider_models_cache.json` lists it as `native_catalog: false` with only
model names. So Hermes' `agent.model_metadata.get_model_context_length` hits
`DEFAULT_FALLBACK_CONTEXT` = **128,000** and displays that. It is a **display fallback, not the
model's real ceiling.**

**Scope:** applies ONLY to ocproxy / opencode worker `*-free` models. **OpenRouter models are
not affected** — they resolve their own advertised windows. Do not "fix" this by pinning a
context override; the real limits live in `%LOCALAPPDATA%/hermes/models_dev_cache.json`.

**How to approach:** when someone asks "why 128k / can we get 1M?", the answer is *display
fallback, not a cap* — see `opencode files/MODEL_LIMITS.md`. And the
proxy is near-stateless (fresh session per request) anyway, so the big window only matters
within a single turn.

---

## Worker-experience frictions — owned elsewhere

The seven worker-experience frictions formerly logged here were retired on 2026-12-23: the old `KNOWN_ISSUES_WORKER.md` now lives at [`_retired/20261029_KNOWN_ISSUES_WORKER.md`](./_retired/20261029_KNOWN_ISSUES_WORKER.md) (history only); the live worker-feedback channel is [`RETRO_INDEX.md`](./RETRO_INDEX.md) (generated, with per-run `.opencode/team/runs/*/retro.md`);
the coordinator-side rules they produced now live in `.opencode/team/contract.md` (:14–19, :40–46) and `.opencode/team/README.md` (:19–27).

**Still open:** parallel fan-out is still untested — the one workflow capability not exercised.

---

## Provider-side limits — owned elsewhere

These are ceilings imposed by a provider, not by opencode or Hermes. They present as failures
mid-task, so they are indexed here rather than buried.

- **OrcaRouter free tier** — `429 err_free_rate` / `400 err_free_prompt_cap` /
  `402 err_free_used` taxonomy, the lifetime-spend tier ladder (50 vs 800 rpd), why
  `/api/free-package/public` is a rate card and not your account, and measured
  session-affinity/prompt-cache behaviour: [`ORCAROUTER_FREE_TIER.md`](./ORCAROUTER_FREE_TIER.md).
- **Model context & display caps:** [`MODEL_LIMITS.md`](./MODEL_LIMITS.md) — the 128K display
  fallback is not a cap (see B-6 above).
- **Per-model quirks and notes:** [`MODEL_NOTES.md`](./MODEL_NOTES.md).

---

## RESOLVED (2026-10-29)

- KI-1..2 resolved earlier. B-1..B-6 resolved earlier.
- **KI-5 / KI-6 RESOLVED:** pre-overwrite `cp "$f" "$f.orig"` + verbatim-copy carve-out in `.opencode/team/contract.md` (:14–19); brief references `spec.md` by path and `spec.md` wins (:45–46).
- **Worker-friction fixes RESOLVED:** `@mention` → `subagent` and "There is no `@mention` mechanism" in `.opencode/team/contract.md` (:40–43); `execute`-has-no-filesystem and bulk-surgery-needs-`shell`/`sed` in `.opencode/team/README.md` (:19–27); `free-worker-dispatch` skill present in `.agents/skills/`.

---

*Living log — update on each new loop friction.*