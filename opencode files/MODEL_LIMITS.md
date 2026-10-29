# opencode worker model limits — `*-free` slugs

> **Scope:** applies ONLY to opencode worker / `ocproxy` `*-free` models — **NOT** OpenRouter models.
> **Source of truth:** `%LOCALAPPDATA%/hermes/models_dev_cache.json` (re-verify — the free roster rotates;
> `opencode models | grep free` is the only authority on what exists).
> Migrated from the retired `opencode_instructions.md` (2026-10-28).

## Live worker slugs (roster verified 2026-10-29)

| Slug | Context | Output | Notes |
|---|---|---|---|
| `opencode/deepseek-v4.1-flash-free` | unverified | unverified | **DEFAULT worker** (top-level + supervisor/traderwork/dex); reasoning; text+image |
| `opencode/glm-5.3-flash-free` | unverified | unverified | pinned by `glm`; web research; text+image+video |
| `opencode/big-pickle` | 200,000 | 32,000 | **ACTIVE**; pinned by no agent in `opencode.json` |
| `opencode/beam-free` | 1,048,576 | 131,072 | large window |
| `opencode/nemotron-3.5-lightning-free` | 262,144 | 262,144 | |
| `opencode/flint-40b-free` | unverified | unverified | advertised but has 503'd — verify live |
| `opencode/mimo-v2.6-flash-free` | unverified | unverified | |
| `opencode/nemotron-3.5-super-vl-free` | unverified | unverified | vision-language |

Context/output shown only where the models cache states them; `unverified` means not checked —
re-verify before relying on a number.

**Retired — a pinned retired slug stops `opencode` booting entirely:**
`opencode/space-bunny-free` (absent from the live roster; the models cache marks it `deprecated`
and still lists 1,048,576 / 524,288 — treat as archive).

**Not retired — `opencode/big-pickle` is ACTIVE.** It is not absent from the cache and never left
the roster: it is simply pinned by no agent in `opencode.json`, which is why nothing selects it.

## The "128K" display fallback

Single owner: **`KNOWN_ISSUES.md` item B-6** — root cause, scope, and the do-not-"fix"-it rule.
Short version: ocproxy carries no context metadata, so the app displays `DEFAULT_FALLBACK_CONTEXT = 128,000`.
That is a display fallback, not the model's real ceiling.

## Why a big window rarely matters through the proxy

`opencode_proxy.py` opens a **fresh session per request** (near-stateless), so a 200K/1M window is
usable **within one turn, not across turns**. For cross-turn continuity use the worker CLI path
(`run --agent <name> --model <slug> --continue`, which auto-compacts at the real window).