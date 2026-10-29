# opencode worker known issues — subagent-facing workflow frictions

> Living log of **worker-experience / subagent workflow** issues surfaced by the
> opencode worker-team workflow tests (2026-10-26 → 2026-10-29).
> Audience: **subagents (workers) and the briefings that spawn them**.
> Loop / coordinator-side issues live in
> [`KNOWN_ISSUES.md`](./KNOWN_ISSUES.md) — consult that when the *coordinator*
> is hitting loop problems. Consult this file when a *worker* is hitting
> briefing / deliverable / tool friction.

---

## Worker-experience frictions (from workflow test 2026-10-29)

### W-1 — Untracked-file overwrite has no safety rule [RESOLVED · contract.md:14–19]

**Symptom:** Overwriting a file that is **untracked** in git (`??`). Verification via
`git diff` / `git show HEAD:` fails with
`fatal: path '...' exists on disk, but not in 'HEAD'`.
Byte-exactness provable only *by construction*, not by re-inspection.

**How to approach:** require pre-overwrite copy (`cp "$f" "$f.orig"`) for untracked
targets; tracked files use git baseline.

### W-2 — Brief / `spec.md` duplication and drift [RESOLVED · contract.md:45–46]

**Symptom:** Brief restated `spec.md` and disagreed (30 vs 34). Numbers retyped,
not referenced.

**How to approach:** brief references `spec.md` by path; states "`spec.md` wins" on
conflict; never restate figures.

### W-3 — Delegation mechanism is not "mention" [RESOLVED · contract.md:40–43]

**Symptom:** `contract.md` originally said "delegate by @mention"; delivery actually
happens via `subagent` tool with `agent: "<name>"`. A coordinator typing `@name`
dispatches nothing.

**How to approach:** always spawn via `subagent` with explicit agent name.

### W-4 — Write-early conflicts with verbatim-copy deliverables [RESOLVED · contract.md:14–19]

**Symptom:** `contract.md` DELIVERABLE says "WRITE it EARLY, then enrich"; for a
byte-exact copy task, early partial write = actively harmful.

**How to approach:** verbatim-copy → write full content directly; write-early does not apply.

### W-5 — `execute` (Code Mode) has no filesystem tool [RESOLVED · README.md:19–27]

**Symptom:** `execute` catalog holds only `opencode.*` MCP/session tools — no fs tool.

**How to approach:** all file work via `read` / `write` / `edit` / `shell`.

### W-6 — Bulk line-range surgery needs `shell` + `sed`, not `edit` [RESOLVED · README.md:19–27]

**Symptom:** `edit` with huge `oldString` fails on one typographic mismatch.

**How to approach:** bulk surgery → `shell` + `sed`; single-cell → `edit`.

### W-7 — Was missing `free-worker-dispatch` skill / labeling was wrong [RESOLVED · .agents/skills/free-worker-dispatch/SKILL.md exists; AGENTS.md:83–85 makes it coordinator-scoped]

**Symptom:** `AGENTS.md` referenced a skill that didn't exist; now created
(`free-worker-dispatch`) and coordinator-scoped.

### W-8 — Acceptance numbers must be generated, not hand-summed

**Symptom:** Brief said 30 lines; truth was 34 (generated from source ranges).

**How to approach:** generate acceptance counts via `awk 'NR>=a&&NR<=b' | grep -c '^|'`.

---

## Worker tool / edit guidance

Pointer only — see `.opencode/team/README.md:19–27` (bulk surgery via `shell` + `sed`, `execute` has no filesystem tool, pre-overwrite `cp`). Not restated here.

## Worker skill surface

- Workers load skills from their available set; `raccoon-coach` is user-facing and skipped.
- `free-worker-dispatch` **exists** — `.agents/skills/free-worker-dispatch/SKILL.md` — but is
  **coordinator-scoped** per `AGENTS.md:83–85` ("workers should NOT load it"). A worker needing
  team-loop context consults [`KNOWN_ISSUES.md`](./KNOWN_ISSUES.md) instead.

## Worker REVIEW discipline (recap)

- Final message: `DONE:` / `PARTIAL:` / `BLOCKED:` + `WORK` / `FILES` / `VERIFIED` / `UNCERTAIN` / `NEXT`.
- Long-form worker opinion → file (deliverable), chat carries only REVIEW.
