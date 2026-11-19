# Section documentation template — ONE structure for every section

**This file is the standard.** Every time-window section under
`TradingTools/miniend/scripts/` must present its documentation in this shape
and under these names. The template exists because four sections grew four
different layouts, and a reader who learns one had to re-learn the next.

## The three required documents

**Rule changed 2026-11-19 — consolidate at root, not per section.**

Most sections are thin windows over `shared/` tools that already live at the root.
Requiring every section to re-document the same 20 modules produced six divergent
copies of the same inventory, and the section copies drifted out of date while the
root stayed current. Consolidation is now the rule:

| # | Document | Lives at | Required? |
|---|---|---|---|
| 1 | **Section index** (`docs/REPORT_INDEX.md`) | the section | **yes** |
| 2 | **Root inventory** (`docs/INVENTORY.md`) | `scripts/docs/` | **yes** (once, at root) |
| 3 | **Root feature matrix** (`docs/FEATURE_MATRIX.md`) | `scripts/docs/` | **yes** (once, at root) |
| 4 | `README.md` — how do I run it? | the section | **yes** |

A section needs **exactly one doc of its own**: `docs/REPORT_INDEX.md`, which
carries what is section-specific — every report and its producer, the findings
tier, the freshness gaps, and any verified facts that must not be re-derived.
Everything about *shared* tooling belongs at root, because that is where the
tooling is.

**Do not re-create `docs/INVENTORY.md` or `docs/FEATURE_MATRIX.md` inside a
section.** If a section discovers a fact worth keeping, put it in that section's
`REPORT_INDEX.md`; if it is about a shared tool, put it in the root files.

Optional, only when the section has them:

| File | Answers |
|---|---|
| `STATUS.md` | one-line state of each workstream |
| `PLAN.md` | work in progress |
| `KNOWN_ISSUES.md` | known defects, stated not hidden |
| `docs/SECTION_HANDOFF.md` | what a new maintainer must not break |

Migration status (2026-11-19): `07-09am_open` migrated first — its
`INVENTORY.md` §3 verified facts and `FEATURE_MATRIX.md` §3 baseline decision
were moved into its `REPORT_INDEX.md` §6 before deletion. The other five
sections still carry the old layout and migrate when they are next restructured;
they are not wrong, just un-migrated.

---

## 1. `docs/EVENT_INVENTORY.md` — required sections in order

```markdown
# <HH:MM–HH:MM> Event Inventory

**Status:** Section inventory — read this before asking "are we tracking that?"
**Scope:** every event identifier measured in the <section> section
**Time basis:** UTC · Instrument NQ · <resolution>

> **Live-session crib sheet.** <one paragraph: what this file is for>

---

## How to read this

| Column | Meaning |
|---|---|
| **Identifier** | The stable name. Use it in conversation. |
| **Owner** | The file that computes it. One owner per identifier. |
| **Window** | The clock range, UTC. |
| **Definition** | What must be true for it to fire. |
| **Measurements** | What it reports. |
| **Live?** | `yes` · `built, superseded` · `retired` |
| **Calibration** | `ladder` = swept · `none` = no ladder yet |

**A zero is a result.** No identifier is loosened to make something fire.

---

## 1. <Event group>            <- one table per event family
## 2. <Event group>
## N. NOT TRACKED — say this out loud, do not fill the gap
## Verified findings (do not re-derive, do not misquote)
## What to say when the user points at the live chart
## Related
```

The **NOT TRACKED** table is mandatory. Its columns:

| Not tracked | Why | What to say |
|---|---|---|

---

## 2. `docs/FEATURE_MATRIX.md` — required sections in order

```markdown
# <Section> FEATURE MATRIX — what exists, what to borrow

**Purpose:** so nobody reinvents a wheel. **All times UTC.** Half-open [lo, hi).

## 0. How to use this file
## 1. Capability matrix            <- #, capability, status, location, reuse, note
## 2. The borrow list              <- step, report, ingredients, status
## 3. Verified decisions           <- e.g. baseline choice, with the evidence
## 4. Borrowed-filter semantics — the traps
## Shared vs section-locked        <- what MUST NOT move into shared/
## Related
```

**Reuse column** must use exactly one of:

| Value | Meaning |
|---|---|
| ⭐ **SHARED** | import it; never copy it |
| 🔒 **section** | belongs to this section; re-parameterise deliberately |

The **traps** table is the highest-value part and must record any semantics
that have already caused a wrong answer, with the rule that prevents it.

---

## 3. `README.md` — required sections in order

```markdown
# <Section> — <one-line purpose>

## How to run                    <- the ONE command, plus flags table
## Outputs                        <- authority first, generated second
## Inventory                      <- pointer to docs/EVENT_INVENTORY.md
## Feature matrix                 <- pointer to docs/FEATURE_MATRIX.md
## Section-specific tools         <- and why they are NOT in shared/
## Storage contract
## Hard boundaries
```

### The storage contract sentence, required verbatim in every section

> Normalized per-session JSON is the **authority**. Markdown is generated
> output and must never be hand-edited.

---

## 4. The single-command rule

Every section exposes exactly one entry point:

```text
<section>/run_section.py
```

with these flags, identical everywhere:

| Flag | Effect |
|---|---|
| *(none)* | full rebuild + reports + consistency check |
| `--date YYYY-MM-DD` | one session |
| `--reports-only` | re-render from existing evidence |
| `--check` | verify only, writes nothing, **exits 2 on drift** |

A section with several subfolder runners wires them behind this one command.
It does not ask a live user to know which subfolder owns which question.

---

## 5. Cross-section rules

1. **Population comes from `shared/population.py`.** Never a date literal.
   Canonical: **17 usable sessions**; rollover dates excluded.
2. **Clock-free algorithms live in `shared/`.** Window parameters, fixed
   windows, thresholds and labels stay in the owning section.
3. **Every rate ships numerator AND denominator.** A zero is a result.
4. **A generated report is never the authority.** The JSON is.
5. **A retired tool keeps its file**, is marked SUPERSEDED, and warns on
   stderr. Deletion is a separate decision.
6. **A tool that cannot be rebuilt is not evidence.** `--check` must fail on
   a stale artifact, and the staleness check must have been *observed*
   failing.
