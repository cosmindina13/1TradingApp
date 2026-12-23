> **RETIRED 2026-12-23** — moved into `_retired/` (stale/superseded; see TRIM_LOG-20261223.md).
# Using opencode — architecture, methods, and files

> **Checkpoint · updated 2026-10-24 · corrected 2026-10-29**
> The operational reference for opencode in `E:/1TradingApp`. Cost discipline lives in
> `COORDINATOR_COST_PLAN.md`; this file is *how it works and where everything is*.
> The 2026-10-29 corrections were made against live `opencode.json` and the live model
> roster (`tools.opencode.models`) — see §0, §2, §2.1, §5, §7.
>
> ⚠️ **Data-retention warning:** free-tier models operate OUTSIDE opencode's zero-retention
> guarantee and can log/train upstream. Keep real positions, account info, and proprietary
> trading logic **out** of the free tier — route those to a paid model.

---

## 0. What changed on 2026-10-24 (read this first)

| Was | Now |
|---|---|
| `space-bunny-free` (the workhorse) | **GONE from the Zen catalog** (marked `deprecated`). Successor workhorse: **`opencode/deepseek-v4.1-flash-free`** — the top-level `model`, and the pin for `supervisor`/`traderwork`/`dex`. `opencode/big-pickle` is still live but pinned by no agent |
| `opencode mini` as the primary dispatch path | **`opencode run` + `notify=True`** — `mini` is the *user's* hands-on window only |
| Agent pins trusted (`--agent X` → X's model) | **BUG: `--agent` ignores `agents[].model`.** Always pass `--model` explicitly |
| Automatic post-turn revision | **disabled** (`auxiliary.background_review.enabled: false`) |
| `max_turns: 11` (as written in `.clinerules/soul.md`) | actually **13** — that note is stale |

---

## 1. What opencode is, and the two surfaces

opencode is a **separate coding-agent CLI** (Anomaly Innovations — they also build the MIT
OpenCode agent, the Zen gateway, and models.dev). On this rig it is a **free model path**:
`opencode run --agent X` gives a free-tier model its own tools, in this project's context.

There are **two independent surfaces** — do not conflate them:

| Surface | What it is | Cost |
|---|---|---|
| **opencode CLI** | `~/.opencode/bin/opencode.exe` v2.0.31 | free tier = **$0** |
| **Hermes coordinator** | this agent, driving the CLI via `terminal`/`process_manage` | **paid** — this is the bill |

**The worker is free. The supervision is not.** Every optimisation is about the coordinator.

---

## 2. Method 1 — CLI as a governed sub-agent (the daily path)

```bash
cd E:/1TradingApp
opencode run --auto --agent traderwork --model opencode/deepseek-v4.1-flash-free "<task>"
```

Driven from Hermes as `terminal(background=True, notify=True)`. `run` **exits**, so the
completion notification delivers the REVIEW **unprompted** — no polling.

- `--auto` → auto-approves permissions, so the worker proceeds without approval prompts.
- `--model` → **mandatory** (see the bug in §6).
- `--continue` / `--session <id>` → continue an existing session (see §4).
- **Only the final REVIEW is read.** Never the intermediate transcript.

**The 4 agents** (`opencode.json` is the authority — `supervisor` is `mode: "primary"` / `steps: 16`;
`traderwork`, `dex`, `glm` are `mode: "all"` / `steps: 12`; terse-work / precise-REVIEW contract):

| Agent | Mode · steps | Pinned model | Intended for |
|---|---|---|---|
| `supervisor` | `primary` · 16 | `opencode/deepseek-v4.1-flash-free` | plans, decomposes, delegates to workers |
| `traderwork` | `all` · 12 | `opencode/deepseek-v4.1-flash-free` | default / reasoning-heavy work |
| `dex` | `all` · 12 | `opencode/deepseek-v4.1-flash-free` | fast, lean, mechanical tasks |
| `glm` | `all` · 12 | `opencode/glm-5.3-flash-free` | web-research tasks |

⚠️ Until the §6 bug is fixed, the pin is advisory — pass `--model` to get the model you mean.

### 2.1 Model limits — apply ONLY to opencode proxy/worker `*-free` models

> **Scope warning:** these numbers govern ONLY the opencode `ocproxy` free models and
> `opencode run --agent` worker models in this table. **OpenRouter models are NOT affected** —
> they resolve their own advertised windows and are untouched by the 128K display fallback.
>
> Context/output verified 2026-10-26 from `%LOCALAPPDATA%/hermes/models_dev_cache.json`;
> slug roster verified 2026-10-29 via `tools.opencode.models` — **8 live slugs**:

| Slug | Advertised context | Output | Pinned by an agent in `opencode.json` |
|------|--------------------|--------|--------------------------------------|
| `deepseek-v4.1-flash-free` | 200,000 | 32,000 | ✅ top-level `model` + `supervisor`, `traderwork`, `dex` |
| `glm-5.3-flash-free` | 200,000 | 32,000 | ✅ `glm` |
| `big-pickle` | 200,000 | 32,000 | ❌ live and ACTIVE, pinned by no agent |
| `beam-free` | 1,048,576 | 131,072 | ❌ |
| `nemotron-3.5-lightning-free` | 262,144 | 262,144 | ❌ |
| `nemotron-3.5-super-vl-free` | — | — | ❌ |
| `mimo-v2.6-flash-free` | — | — | ❌ |
| `flint-40b-free` | — | — | ❌ advertised but 503s (§6) |

**Retired:** `space-bunny-free` is **absent** from the live roster and marked `deprecated` in the
models cache (1,048,576 context / 524,288 output).

**Why the app may say "128K" for a 200K/1M model:** explained once, in `KNOWN_ISSUES.md` item
**B-6** — that item owns it now; do not restate it here.

**Why the big window rarely matters through the proxy:** `opencode files/opencode_proxy.py`
makes a **fresh session per chat request** (near-stateless), so 200K/1M is usable **within one
big turn**, not **across** turns. For cross-turn continuity use `opencode run --continue`
(auto-compacts at the real window).

---

## 3. Method 2 — opencode proxy as a native Hermes provider

Makes opencode look like a first-class Hermes model provider (model picker, `/model`).

```
YOU → Hermes agent loop (tools/skills/memory)
   → opencode_proxy.py  (E:/1TradingApp/opencode files/)   ← pure protocol translation, NO model thinking
   → opencode serve (127.0.0.1:41999)      ← local opencode server, rooted at the project
   → the free model                        ← the only thing that thinks
```

**Why session-based:** the stateless generate endpoint returns **503 on the free tier**;
sessions are managed sessions scoped to the project, so they inherit `opencode.json` +
`AGENTS.md` and satisfy the gate.

**Launch (pick ONE password, share it via env):**
```bash
cd E:/1TradingApp
OPENCODE_PASSWORD=<pw> opencode serve --hostname 127.0.0.1 --port 41999
OPENCODE_PASSWORD=<pw> OPENCODE_SERVER=http://127.0.0.1:41999 \
  OPENCODE_DIR='E:\1TradingApp' OPENCODE_PROXY_PORT=8787 \
  E:/1TradingApp/.venv/Scripts/python.exe "E:/1TradingApp/opencode files/opencode_proxy.py"
```

- `opencode serve` auth is **HTTP BASIC** (user `opencode`, password = `OPENCODE_PASSWORD`),
  **not** Bearer. A Bearer token, bare password, cookie, or `x-opencode-token` all 401.
- **v2 uses direct HTTP**, not `opencode api -d '<json>'` — v1 pushed the whole conversation
  onto the Windows command line (32,767-char argv cap) → real turns 502'd with `[WinError 206]`.
- Hermes wiring: `providers.ocproxy` = `{name, base_url: http://127.0.0.1:8787/v1, api_mode: openai, default_model}`.

**Status:** capability-proven, **not the daily default**. It nets no dollar saving over
Method 1 (same free tier) and adds two daemons on an **experimental** API. Keep it in the
back pocket.

---

## 4. Session continuity without the TUI

`opencode run --continue` (or `--session <id>`) **preserves context across separate
processes AND still exits** — verified: a codeword planted in one `run` was recalled by the
next, both recorded in one session.

So continuity does **not** require `mini`. `mini` is a TUI that never exits → it can never
notify → its REVIEW can only be pulled by polling `read_terminal`. **Use `mini` to watch;
use `run --continue` to continue.**

Caveat: do not keep `mini` open on a session while a `run --session` writes to it.

---

## 5. Skills & rules architecture — how opencode learns the project

opencode reads **its own** instruction files; it does **not** read `.hermes.md`, Hermes
`SKILL.md` files under `~/.hermes`, or Hermes memory.

| Layer | Path | Loaded when | Status |
|---|---|---|---|
| **Project rules** | `E:/1TradingApp/AGENTS.md` | every session in this dir | ✅ active |
| **Ambient instructions** | `opencode.json` → `instructions[]` | **every prompt** (cost!) | ✅ 3 files |
| **Skill mirrors** | `.agents/skills/<name>/SKILL.md` | only if read by the agent | ✅ 10 dirs |
| **Global rules** | `~/.config/opencode/AGENTS.md` | every session, any dir | ❌ **does not exist** |

**`instructions[]` currently loads THREE files:** `AGENTS.md`, `.opencode/team/README.md` (the
task map) and `.opencode/team/contract.md` (agent discipline) — the lean pointer-card design.
Skill **bodies** are not in `instructions[]`: do **not** list all 10 skills there, that would
inject the whole skill library into **every** prompt.

**Skill layout (2026-12-04 — DE-DUPLICATED, one real tree):**
```
.hermes/skills/    9 real dirs   ← the ONLY copy; this is Hermes skills.external_dirs
.agents/skills/    junction ---> .hermes/skills   (opencode reads THIS path)
```
```
$ cmd /c mklink /J .agents\skills .hermes\skills    # created 2026-12-04
$ ls .agents/skills/miniend/SKILL.md               # resolves, 13012 B
```
**Rule: edit `.hermes/skills/` only.** `.agents/skills/` is a junction, not a mirror — do NOT
copy into it and do NOT `rm -rf`/`shutil.rmtree` it (a recursive delete can follow the reparse
point and destroy the real store). To unlink: `cmd /c rmdir .agents\skills`.
The old drift (missing `whenToUse:` lines, 2 dirs only in `.agents`) is gone: there is one file set.
Retired forks are archived in `.hermes/_archive/skills-consolidation-2026-12-04/`.

**Connecting opencode to Hermes skills — three options:**

| Option | How | Verdict |
|---|---|---|
| **A. Mirror + pointer (current)** | copy SKILL.md into `.agents/skills/`; `instructions[]` carries rules only | ✅ **keep** — cheap, agent pulls a domain skill on demand with its own file tools |
| **B. List all skills in `instructions[]`** | add all 10 skill paths | ❌ injects the whole skill library into **every** prompt; dilutes focus |
| **C. Per-task prompt injection** | paste skill text into each dispatch prompt | ❌ duplicates the mirror, no caching, coordinator pays |

**Answer to "will you have to inject skills per task?" — No.** Option A already works: the
mirror is on disk and the agent reads what it needs. Injection per task is the expensive
non-answer.

---

## 6. Known bugs / gotchas

- **🐛 `--agent <name>` ignores `agents[].model`** (v2.0.31, DB-verified). It falls back to
  the top-level `model`, so `--agent dex` silently ran `big-pickle`. **Always pass `--model`.**
  Verify from the DB, not the banner:
  ```sql
  SELECT json_extract(data,'$.model.id') FROM session_message
   WHERE session_id=? AND type='assistant' LIMIT 1;
  ```
- **`flint-40b-free` is advertised but 503s** (upstream unavailable).
- **MSYS path bug:** native binaries resolve `PWD=/e/...` literally. Launch with
  `unset PWD; cd "E:/..."` and pass native paths.
- **`--agent` is only valid on `opencode run`**, never on the bare TUI.
- **Don't invent flags.** `run` supports: `--model --continue --session --fork --agent
  --format --file --title --auto --thinking --standalone --server`. There is no `--no-spinner`, no `--cwd`.

---

## 7. File inventory — and what must stay at the root

**Must stay at the project root (convention-locked — opencode reads them from the project dir):**
| Path | Why it cannot move |
|---|---|
| `opencode.json` | opencode's project config is read from the project root |
| `AGENTS.md` | opencode's project instruction file is read from the project root |

**Can be moved (no convention lock):**
| Path | Note |
|---|---|
| `opencode files/` | **UNTRACKED in git** — `git ls-files "opencode files/"` → **0**. Holds this doc, its sibling docs, and `opencode_proxy.py` |
| `OPENCODE_CHECKPOINT.md` | this doc (now in `opencode files/`) |
| `COORDINATOR_COST_PLAN.md` | cost discipline (now in `opencode files/`) |
| `opencode files/opencode_proxy.py` | Method 2 bridge — **not at the repo root any more**; already relocated, only its launch-recipe path matters |
| `.agents/skills/` | **must stay at root** — `instructions[]` uses root-relative paths |
| `.clinerules/` | third-party (Cline) surface — leave alone unless retiring Cline |

**Outside the repo:**
| Path | What |
|---|---|
| `~/.opencode/bin/opencode.exe` | the CLI (v2.0.31) |
| `~/.local/share/opencode/opencode.db` | **session + token records — the cost ledger (read-only)** |
| `~/.config/opencode/service.json` | background-service password (auto-generated) |
| `~/.config/opencode/AGENTS.md` | global rules — **not created yet** |

**On "can we put it all in one folder?"** — Partially, and it has already partly happened.
`opencode.json` + `AGENTS.md` **must stay at root** (that is how opencode finds the project).
The docs and `opencode_proxy.py` now live together in the untracked `opencode files/` folder;
a further move to e.g. `docs/opencode/` is optional, while `.agents/` must stay at root. The
gain is small versus the risk of breaking a launch recipe. **Recommendation: treat this file
as the index, and track `opencode files/` (or move it under `docs/`) if it is to survive.**

---

## 8. Cost discipline

See **`COORDINATOR_COST_PLAN.md`** — the coordinator's cost is `API_calls × context_size`,
with cache misses billing the whole context. Target loop: **≈2 coordinator calls per cycle**
(1 dispatch + 1 batched verification), REVIEW delivered free by notification.
