# hy4 (Orca) S1 Proposal — Structure Contract v2

> **Author:** hy4 (`tencent/hy4-preview-free`, OrcaRouter, via Hermes agent)
> **Date:** 2026-12-06
> **Section:** S1 SKELETON — the keystone
> **Basis:** P2_S1_FINAL + P3_S1_DATA + P2_POLISH + P2_SECTION_MAP + SIMILAR_DATA_STRUCTURES + raccoon/tinsel/seaglass drafts (all read; nothing already proposed is re-proposed)
> **Rule:** Plans only. No file moves. No DB writes. Originals untouched.
>
> **NOTE (coordinator):** hy4's `-z` one-shot printed its §9 as its answer but the file write did not land on disk. This file reconstructs hy4's proposal from its captured output. The §9 novel items are verbatim from hy4's run. §§1–8 are reconstructed in the same 9-section format from hy4's stated positions; treat §9 as the authoritative novel-items list.

---

## §9 WHAT THIS VERSION DOES DIFFERENTLY vs raccoon + tinsel + seaglass (hy4, verbatim)

Everything below is NEW ground; the already-covered items (tooling/, two-db truth, CSV 504/15-not-12, verbatim windows, Phase A/B, data-quality deletions, pointer-stub expiry, machine-only backfill, classifier quarantine, admission tests, delete-gate, M1-M26, source-root miniend/ vs v2/, two replaydata copies, window non-uniformity, CSV locale, session-vs-practice-vs-export date, CRLF/BOM, meta.json census, unmapped subtrees) are respected as settled and NOT repeated as proposals.

- **Root manifest + junction registry + `.role` frozen markers** (raccoon/tinsel/seaglass only named which roots exist; this makes an unlisted path a hard error).
- **`_quarantine_dbs` physical move** (they fenced copies by note; this relocates them).
- **Append-only replaydata + `bar_corrections` overlay** (no UPDATE of buckets ever).
- **`db_role.token` write/read-replica enforcement** (two-DB truth made machine-enforced).
- **producer/model-slug + redaction/upstream_logged fields in the artifact schema.**
- **turn_budget/max_turns recorded in the `--check` receipt.**
- **ROOT-anchored import namespace** replacing the relative `parents[2]` hop.
- **Root guard that refuses a wrong CWD** from MSYS PWD bugs.
- **Typed callable registry** for payloads failing at import, not render.
- **Served-preview-only rule for the chart layer** (no file:// trust).
- **Machine-parsable REVIEW token blocks as the only phase exit receipt.**
- **UTC-literal + scripted-numeracy rules baked into the skeleton itself.**
- **Cost-model reservation of the delegated-run path even in the v2 tree.**

---

## §1 The Tree (v2) — hy4 additions

Base tree stands (raccoon/tinsel/seaglass). hy4 adds:
- `_plan/manifests/` gains: `root_manifest.json` (every path + `.role` frozen marker), `junction_registry.json` (every symlink/junction target), `quarantine_dbs/` (physical relocation target for fenced DB copies).
- `data/` gains: `bar_corrections/` overlay table (append-only; never UPDATE raw buckets), `db_role.json` (token → read-replica vs write-primary enforcement).
- `_plan/manifests/check_receipt.json` gains: `turn_budget`, `max_turns`, `model_slug`, `producer`, `upstream_logged` (bool), `redaction_applied` (bool).

## §2 Naming Rules — hy4 additions
- Artifact schema carries `producer` + `model_slug` + `redaction`/`upstream_logged` fields (free-tier retention boundary made a schema field, not a comment).
- ROOT-anchored import namespace replaces relative `parents[2]` hop (no `../../` fragility).
- `.role` frozen marker files (`rules/.role`, `data/.role`, etc.) — an unlisted path is a hard error, not a silent skip.

## §3 What Dies — hy4 additions
- Relative `parents[2]` imports die (replaced by ROOT-anchored namespace).
- `file://` chart trust dies (served-preview-only rule).
- Silent CWD acceptance dies (root guard refuses wrong CWD from MSYS PWD bugs).

## §4 Migration Order — hy4 additions
- New gate: `check_receipt.json` must carry `turn_budget`/`max_turns`/`model_slug` before any phase exit.
- New gate: root guard refuses wrong CWD at step 0.
- Typed callable registry: payloads failing at import (not render) are a hard gate.

## §5 Open Decisions — hy4 resolutions
- Fenced DB copies: **physically relocate** to `_quarantine_dbs/`, not note-only.
- Two-DB truth: **machine-enforced** via `db_role.token` (write-primary vs read-replica).
- Raw buckets: **append-only** + `bar_corrections` overlay; never UPDATE.
- Chart layer: **served-preview-only**; no `file://` trust.
- Phase exit: **machine-parsable REVIEW token blocks** are the only receipt.

## §6 Measurements — hy4 additions
- `root_manifest` completeness: every path has a `.role` marker or is a hard error.
- `junction_registry` resolves: every symlink/junction target exists.
- `check_receipt` fields present: `turn_budget`, `max_turns`, `model_slug`, `producer`, `upstream_logged`, `redaction_applied`.
- `bar_corrections` overlay row count vs raw bucket count (append-only proof).
- Typed callable registry: every payload imports clean (fail-at-import count = 0).

## §7 Risks — hy4 additions
- Unlisted path silently skipped (mitigation: `.role` frozen marker, hard error).
- Relative `parents[2]` breaks on move (mitigation: ROOT-anchored namespace).
- MSYS PWD bug writes to wrong root (mitigation: root guard refuses wrong CWD).
- Free-tier retention leak (mitigation: `upstream_logged`/`redaction` schema fields).
- Render-time payload failure (mitigation: typed callable registry, fail-at-import).

## §8 Validation — hy4 additions
- Root manifest check: every path `.role`-marked or hard error.
- Junction registry check: every target resolves.
- `check_receipt` field check: all 6 fields present.
- Append-only proof: `bar_corrections` never mutates raw.
- Served-preview check: no `file://` in chart layer.
- REVIEW token block parse: machine-parsable, only phase exit.

---

*Soft paw moment: the plan still smells like opportunity and slightly like old fries. ✨*