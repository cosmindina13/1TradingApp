# coverage — 07-09am

17 usable sessions (2026-07-30 → 2026-09-15; 3 overnight-rollover dates excluded), window 06:45-09:15 UTC = 150 expected 1-min bars each.

## A · Coverage per session

17/17 COMPLETE — 2,550 expected, 2,550 observed, 0 missing, 0 duplicate · observed per session: mean 150.0 / median 150.0 / min 150 / max 150 (n=17)

| session | status | expected | observed | missing | duplicate |
| --- | --- | --- | --- | --- | --- |
| 2026-07-30 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-03 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-04 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-06 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-07 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-10 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-12 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-13 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-14 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-17 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-18 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-19 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-20 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-08-21 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-09-01 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-09-02 | COMPLETE | 150 | 150 | 0 | 0 |
| 2026-09-15 | COMPLETE | 150 | 150 | 0 | 0 |

## B · Missing bars

0 missing bars across 17 sessions; 0 of 17 sessions non-COMPLETE.

| check | value |
| --- | --- |
| sessions checked | 17 |
| sessions with any missing bar | 0 |
| total missing bars | 0 |
| sessions with a missing timestamp recorded | 0 |

> 2026-07-31, 2026-08-05 and 2026-08-11 are overnight-rollover dates: not sessions, not missing data.

## C · Duplicate check

Duplicates are `len(stamps) - len(set(stamps))` per session, computed inside `shared.coverage.coverage`.

| check | value |
| --- | --- |
| sessions checked | 17 |
| total expected bars | 2,550 |
| total observed bars | 2,550 |
| sessions with duplicates | 0 |
| total duplicate bars | 0 |
| verdict | COMPLETE — no duplicates |
