# S2-2 Tail — 8-Section Gap on the 2 Day Files

READ-ONLY measurement. The two day files below are archived evidence and were NOT
edited. All counts below were measured with `grep`, not transcribed from memory.

Sources:
- Canonical template: `TradingTools v2/miniend/trading_sessions/session_template.md`
- Day files:
  - `TradingTools v2/miniend/trading_sessions/2026-11-25/archive/2026-11-25_NQ_day.md`
  - `TradingTools v2/miniend/trading_sessions/2026-11-26/archive/2026-11-26_NQ_day.md`

---

## 1. Canonical 8 Section Names

From `session_template.md`, `grep '^## '` taken to the 8 numbered sections
(`grep -c '^## [0-9]\.'` returns **8**; the two unnumbered headings
`## Arithmetic check (mandatory, day close)` and `## Frozen invariants` are
excluded because they are not numbered section IDs):

| # | Canonical name |
|---|----------------|
| 1 | Header |
| 2 | Active Lessons |
| 3 | Measured Facts |
| 4 | Predictions |
| 5 | Trades |
| 6 | Trade Review |
| 7 | Signs Missed |
| 8 | Lessons |

---

## 2. Per-Day-File Headings and Semantic Mapping

Each day file has exactly **4** `## ` headings.

### 2026-11-25_NQ_day.md

| `## ` heading (line) | Maps to canonical |
|----------------------|-------------------|
| `## Measured Facts` (5) | 3 (Measured Facts) |
| `## Predictions` (8) | 4 (Predictions) |
| `## 📊 Trades` (11) | 5 (Trades) |
| `## Arithmetic` (76) | none |

### 2026-11-26_NQ_day.md

| `## ` heading (line) | Maps to canonical |
|----------------------|-------------------|
| `## Measured Facts` (5) | 3 (Measured Facts) |
| `## Predictions` (8) | 4 (Predictions) |
| `## 📊 Trades` (279) | 5 (Trades) |
| `## Arithmetic` (327) | none |

Mapping rule applied: Measured Facts → 3, Predictions → 4, Trades → 5,
Arithmetic → none. The `Arithmetic` heading has no canonical section of its own.

---

## 3. Presence Table

| canonical # | present in 11-25 | present in 11-26 |
|-------------|------------------|------------------|
| 1 Header | No | No |
| 2 Active Lessons | No | No |
| 3 Measured Facts | Yes | Yes |
| 4 Predictions | Yes | Yes |
| 5 Trades | Yes | Yes |
| 6 Trade Review | No | No |
| 7 Signs Missed | No | No |
| 8 Lessons | No | No |

Each day file carries 3 of the 8 canonical sections (3, 4, 5) plus one
non-canonical `Arithmetic` heading. Five canonical sections are absent from each
file.

---

## 4. Verdict

day files predate the 8-section freeze; re-render needs a renderer that does not exist yet (no script writes the 8-section day shape).

---

## 5. Scripts That Write a Day File

Command: `grep -rln 'NQ_day.md' TradingTools v2/scripts/`

Result: **none** (grep exited 1, no matching files). No file under
`TradingTools v2/scripts/` references `NQ_day.md`, so no script in `scripts/` writes
a day file.
