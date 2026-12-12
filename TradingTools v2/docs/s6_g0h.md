# S6-G0h — Provenance Fields for 9 Skills

Date: 2026-12-09 (UTC)
Scope: `E:/1TradingApp/.hermes/skills/<name>/SKILL.md` — frontmatter only.

## Result

All 9 skills received the three provenance fields, inserted at the end of the
YAML frontmatter block (immediately before the closing `---`). No body text,
no description, no other frontmatter field was touched.

| skill | size (bytes) | description length | provenance_source added |
|---|---|---|---|
| daily-events | 11339 (was 11206) | 54 | project-store: E:/1TradingApp/.hermes/skills |
| db-data-pipeline | 9319 (was 9186) | 56 | project-store: E:/1TradingApp/.hermes/skills |
| free-worker-dispatch | 5388 (was 5269) | 52 | agents/bonsai/~/.hermes/skills |
| miniend | 13056 (was 12923) | 52 | project-store: E:/1TradingApp/.hermes/skills |
| modern-web-guidance | 8294 (was 8160) | 52 | authored 2026-12-09 for TradingTools v2 build |
| project-structure | 3870 (was 3740) | 51 | project-store: E:/1TradingApp/.hermes/skills |
| raccoon-coach | 17666 (was 17533) | 57 | project-store: E:/1TradingApp/.hermes/skills |
| run-daily | 5084 (was 4954) | 50 | project-store: E:/1TradingApp/.hermes/skills |
| session-continuity | 10905 (was 10786) | 45 | agents/bonsai/~/.hermes/skills |

## Verification

- YAML parse: 9/9 OK via `yaml.safe_load` on the frontmatter block; every file
  shows a real `provenance_source` value (no MISSING).
- Line count: each file is exactly original + 3 lines (238/163/97/247/84/96/375/
  143/233) — proof that only the three fields were added.
- Descriptions: parsed values are byte-identical to the pre-edit originals
  (54/56/52/52/52/51/57/50/45 chars — the already-verified ≤60 set).
- Body text: unchanged. The edit was a pure insertion at the closing `---`;
  everything after the frontmatter is byte-identical.
- Line endings preserved: CRLF files stayed CRLF (daily-events,
  db-data-pipeline, free-worker-dispatch, miniend, modern-web-guidance,
  raccoon-coach, session-continuity); LF files stayed LF (project-structure,
  run-daily).

## Provenance rationale (measured from content, not guessed)

- project-store: the skill carries this repo's nav metadata
  (`section:` / `contract:` / `focus_roots:` / `seed_protocol:` pointing at
  `TradingTools/...` and `architecture/contracts/SEED_PROTOCOL.md`) —
  daily-events, db-data-pipeline, miniend, raccoon-coach, project-structure,
  run-daily.
- agents/bonsai/~/.hermes/skills: the skill documents local agent machinery
  rather than this project — free-worker-dispatch (opencode CLI free-worker
  dispatch, `~/.opencode` scripts) and session-continuity (generic Hermes
  plan-before-reset workflow, no project paths).
- authored 2026-12-09 for TradingTools v2 build (fallback): modern-web-guidance
  documents an external `npx modern-web-guidance` tool; its source is not
  determinable from the skill's own content.

## What you should know

- None of the 9 files already had `provenance_source`; 0 skipped, 9 edited.
- `provenance_version: "2.0"` and `provenance_verified_utc: "2026-12-09"` were
  added verbatim as specified.
- No files were moved, renamed, or deleted; no git commands were run; no
  writes outside the skills directory and this docs file.
