# DOCS INDEX — TradingTools v2/miniend documentation map
Status: CURRENT (expanded 2026-12-12, BUILD_LOG 44). This folder is the permanent home for
v2 miniend operation docs, rules and how-tos. Every doc carries a Status line
(CURRENT / DRAFT / ARCHIVED + date + BUILD_LOG ref). Superseded material goes to `archive/`.

## The structure (same shape everywhere, so navigation is muscle memory)
```
miniend/docs/
  INDEX.md            <- you are here: the map (areas + tasks + status)
  operations/         <- verbs: how to RUN things (one command, verify, checklist)
  rules/              <- law: how things must be formatted / who owns what
    editing/          <- per-script editing rules + responsibility matrix
  areas/              <- places: one doc per miniend area, IDENTICAL template
  archive/            <- superseded docs only (nothing current lives here)
```
Every area doc uses the same headings in the same order:
**Purpose · Contents · Inputs · Outputs · Scripts responsible · Rules · Verify**.
Find the heading, find the fact — in any area.

## Areas (places in miniend/)
| Area | Doc | What it is | Status |
|---|---|---|---|
| `raw/` | [areas/raw.md](areas/raw.md) | incoming CSVs/notes, fills raw, backlog | CURRENT |
| `processed/` | [areas/processed.md](areas/processed.md) | tracer snapshots, TEST db copies, reconciliation, journal/findings (future) | CURRENT |
| `trading_sessions/` | [areas/trading_sessions.md](areas/trading_sessions.md) | session renders, sections/, archive/ day doc, frozen template | CURRENT |
| `reports/` | [areas/reports.md](areas/reports.md) | day-file prototypes (legacy start template) | DRAFT/LEGACY |
| `rules/` (data) | [areas/rules-data.md](areas/rules-data.md) | rule texts that live with sessions (analysis/, reports/) — not docs | DRAFT (empty) |
| `docs/` | this INDEX | documentation itself | CURRENT |

> Naming collision, settled: `miniend/rules/` holds DATA rules used by sessions;
> `docs/rules/` holds DOCUMENTATION about rules. Different folders, different jobs.

## Operations (how-to)
| Doc | Use it when |
|---|---|
| [operations/upload-session.md](operations/upload-session.md) | Uploading a session to the DB (TEST or LIVE+stamp), verifying live census |
| [operations/pipeline.md](operations/pipeline.md) | Running stages one by one (`--through`), where each stage's output lands |
| [operations/scribe.md](operations/scribe.md) | Producing fragments (Bonsai scribe_pro in v2: official home, commands, caveats) |

## Rules (law)
| Doc | Authority |
|---|---|
| [rules/README.md](rules/README.md) | Which rules live where (this folder's guide) |
| [rules/editing/INDEX.md](rules/editing/INDEX.md) | Which script adds/edits what + per-script config knobs (matrix + 15 docs; permanent home since BUILD_LOG 43 — v1 Plans copies are a frozen snapshot) |
| Report-format law (RPT-4) | [rules/report-format.md](rules/report-format.md) (canonical home since BUILD_LOG 52 split) |
| Lesson sheet (34-col row + facet key + EOD row) | [rules/lesson-template.md](rules/lesson-template.md) |
| End-of-day block (trader's verbatim review) | [rules/lesson-template.md](rules/lesson-template.md) §1b / §1b.1 (in the lesson file; `end-of-day-template.md` is a moved-stub) |
| **Rules → Lessons → Report operator guide** | [rules/RULES-LESSONS-OPERATOR.md](rules/RULES-LESSONS-OPERATOR.md) (templates, scripts, Bonsai slot, upload) |
| Step 9 storage plan | `TradingTools v2/docs/preserved/STEP9_SESSION_STORAGE_PLAN.md` (built; live rules in rules/editing/) |
| Build history | `TradingTools v2/docs/preserved/BUILD_LOG.md` (archived at 2026-12-12 split; final entry 52) |
| Remaining features | `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/NEXT_FEATURES_PLAN.md` (single remaining-work plan) |

## Find by task
| Want to… | Go to |
|---|---|
| upload a session / go live | [operations/upload-session.md](operations/upload-session.md) |
| run one pipeline stage | [operations/pipeline.md](operations/pipeline.md) |
| change what a script adds/edits | [rules/editing/INDEX.md](rules/editing/INDEX.md) -> script doc |
| find where a file/output belongs | [areas/](areas/raw.md) (start with the matching area doc) |
| check the frozen day-template sections | [areas/trading_sessions.md](areas/trading_sessions.md) |
| see build history / why a rule exists | BUILD_LOG (path above; latest entries 39–44) |

## Archive policy
Superseded docs move to `archive/` with their Status flipped to ARCHIVED and a successor link.
Nothing in `archive/` is current. (`trading_sessions/<date>/archive/` is a DATA archive —
the flattened day doc lives there; it is not this docs archive.)

- `section_findings` rule: every section: 21 distinct session_date (09-10am 24), no NULL derived_at_utc; asserted by each `run_section.py --check`.
