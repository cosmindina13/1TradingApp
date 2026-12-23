---
name: v2-session-continuity
description: "TradingApp v2 session handoff: TOOL-ISSUES, clean-section audit."
whenToUse: Load when a TradingTools v2 working session needs to hand off to the next session (PLAN/STATUS files, TOOL-ISSUES pre-flight) or is being closed with the `clean-section` audit.
trigger_keywords:
  - "session continuity"
  - "resume session"
  - "session reset"
  - "handoff"
  - "clean-section"
  - "wrap check"
  - "close audit"
  - "close_audit"
  - "STATUS.md"
  - "PLAN.md"
  - "NEXT_SESSION"
  - "session handoff"
section: v2-session-continuity
contract: .hermes/skills/v2-session-continuity/SKILL.md
focus_roots:
  - TradingTools v2/scripts/tools
  - TradingTools v2/scripts/live/query-ai
  - TradingTools v2/scripts/sections
seed_hints:
  - TradingTools v2/scripts/tools/close_audit.py
  - TradingTools v2/scripts/live/query-ai/TOOL-ISSUES.md
  - TradingTools v2/miniend/docs/INDEX.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills/session-continuity (split 2026-12-20)"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-session-continuity — the TradingApp-v2 half of session continuity

The **generic** PLAN.md/STATUS.md resume workflow now lives in the global store:
`software-development/session-continuity` (load that for the two-file system and the
subagent-orientation pattern). This skill owns ONLY what is TradingTools-v2-specific.

The v1 original is preserved at `.hermes/skills/.v1-reference/` — read only if you need
the pre-v2 paths.

## Pre-flight: TOOL-ISSUES.md

Before fighting a tool for more than 2 attempts, read
`TradingTools v2/scripts/live/query-ai/TOOL-ISSUES.md`. The golden rule: never re-send
the same broken call a third time (the runtime warns with `repeated_exact_failure_warning`).

## Where session state lives (v2)

| What | Path |
|---|---|
| Previous session handoff | `TradingTools v2/Plans/Approved plan (not started)/how to finish this project/HANDOFF-<date>.md` |
| Remaining-work plan | `.../how to finish this project/PLAN_REMAINING-2026-12-20.md` |
| Build ledger (append-only) | `.../how to finish this project/PLAN_AUDIT_LEDGER.md` |
| Loop board | `python "TradingTools v2/_loop/loop_state.py" --list` |
| Miniend docs home | `TradingTools v2/miniend/docs/INDEX.md` |
| Open issues | `TradingTools v2/OPEN_ISSUES.md` |

## Closing the session: `clean-section` (8-layer audit)

When the session ends, say **`clean-section`** (or "wrap check"). Run the mechanical half
first — do not hand-roll it:

```bash
python "TradingTools v2/scripts/tools/close_audit.py" --gates --delta
```

It runs layers 1 gates, 2 docs, 4 connections, 5 parity, 6 uncommitted, 7 tests
deterministically and names layer 8. Flags: `--gates`, `--delta`, `--layer N`, `--json`.
Exit 2 = a layer FAILED; it never claims "done" — it names the layer.

The **judgement** layers stay with you: 3 (metadata — regenerate `section.meta.json` from
disk, never hand-edit), "is this number plausible", "is this duplication correct".

Report as a table: layer | state | evidence. Never answer "done" without naming the layer
that proves it.

## Protocol: manual first, automate second (user-set 2026-11-25)

`close_audit.py` is GLOBAL — no `--section` argument; it enumerates every section. So:

1. **Manual pass first** — walk all 8 layers by hand for the ONE section being closed.
2. **Fix what it finds** until the section is genuinely up to date.
3. **Only then encode it** — add a section-scoped check before automating it.

Never automate a check the manual pass has not already proved green. A global tool PASS
is not evidence that a specific section matches the template.

## A green `--check` is not proof of correctness

`run_section.py --check` compares mtimes and exits 2 on drift — it proves a report is
NEWER than its evidence, not that its numbers or paths are real. Name the layer that
proves a claim (bytes / DOM / pixels) — never say "verified" without naming it.
