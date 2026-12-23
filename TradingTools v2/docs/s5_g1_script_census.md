# S5-G1 Script Census — scripts/live/query-ai

| script | .py callers | skill refs | verdict |
|---|---|---|---|
| `_raccoon_query.py` | scribe_pro.py (4 copies: scripts/live/scribe:217,258; scripts/pipeline/scribe_v1:211,252; + data/raw/sessions-11_26, testing_trading-11_26 snapshots) — invoked as subprocess | miniend:2, raccoon-coach:10, session-continuity:3 | KEEP |
| `session_startup.py` | none (tests/test_foundation.py:163 mentions it in a comment only) | miniend:2, raccoon-coach:8, session-continuity:1 | KEEP |

No .py file imports either script (`import <stem>` / `from <stem>`: 0 hits); both are used via subprocess invocation and/or documented in skills.
Total: 2 — KEEP 2, ORPHAN 0.
