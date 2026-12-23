# S2-5: day_id map — miniend/trading_sessions

Read-only measurement. Source: `TradingTools v2/miniend/trading_sessions/` and the
archive day files (`archive/<day>_NQ_day.md`). No files edited, deleted, or touched.

## Day dirs under miniend/trading_sessions

- 2026-11-25/
- 2026-11-26/

(Also present in the parent dir: `plans/`, `prep/`, `session_template.md` — not day dirs.)

## Section files per day dir

### 2026-11-25/ — 2 section files

- sections/2026-11-25_EU_7-9am.md
- sections/2026-11-25_EU_9-10am.md

### 2026-11-26/ — 3 section files

- sections/2026-11-26_EU_7-9am.md
- sections/2026-11-26_EU_9-10am.md
- sections/2026-11-26_EU_post-session.md

## day_id | section_file | block

"block" = a prediction or observation entry in a section file
(`### Prediction #N — <time> UTC` / `### 🕕 <time> UTC — Observation logged (NO prediction committed)`),
matching the blocks the day file states it was assembled from ("trades + unified blocks").

| day_id | section_file | block |
| --- | --- | --- |
| 2026-11-25 | 2026-11-25_EU_7-9am.md | none (No blocks in this section) |
| 2026-11-25 | 2026-11-25_EU_9-10am.md | none (No blocks in this section) |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Observation — 06:48 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Prediction #1 — 06:55 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Prediction #2 — 06:55 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Observation — 06:55 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Prediction #3 — 07:59 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Prediction #4 — 08:02 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Prediction #5 — 08:10 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Observation — 08:18 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Prediction #6 — 08:44 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Observation — 08:44 UTC |
| 2026-11-26 | 2026-11-26_EU_7-9am.md | Observation — 08:44–09:01 UTC |
| 2026-11-26 | 2026-11-26_EU_9-10am.md | Observation — 09:03 UTC |
| 2026-11-26 | 2026-11-26_EU_9-10am.md | Observation — 09:07 UTC |
| 2026-11-26 | 2026-11-26_EU_9-10am.md | Observation — 09:11 UTC |
| 2026-11-26 | 2026-11-26_EU_9-10am.md | Observation — 09:11–09:15 UTC |
| 2026-11-26 | 2026-11-26_EU_9-10am.md | Observation — 09:15 UTC |
| 2026-11-26 | 2026-11-26_EU_post-session.md | Observation — N/A UTC |

## Orphan check

- 2026-11-25: day archive has 0 blocks ("No blocks this session."); sections have 0 blocks. Match.
- 2026-11-26: day archive has 17 `### ` block headings; sections hold 11 + 5 + 1 = 17, same titles. Exact partition. (Bonsai's first pass said 16; coordinator re-count = 17, counts the same in both the day file and the 3 section files.)

2 day ids, 17 blocks, 0 orphan
