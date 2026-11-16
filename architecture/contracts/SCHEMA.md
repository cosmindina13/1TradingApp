# Artifact schemas

> **Generated** by `architecture/tools/schema_docs.py` from `architecture/contracts/schemas/`.
> Do not edit by hand. `--check` fails when this file is stale.

## `https://1tradingapp.local/schemas/miniend.event_data/1.0`

**File:** `architecture/contracts/schemas/event_data.schema.json`  
**Title:** miniend per-session evidence record (event_data)

One session's measured evidence. Every rate carries count + denominator. Times are UTC, windows half-open [start, end). Derived from the 17 real 1-230pm artifacts, not from prose.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | enum: `"miniend.event_data/1"`, `"miniend.event_data/1.0"` | **yes** | Artifact schema identifier. /1 is what current writers emit; a semver bump requires a migration in load_artifact(). |
| `result_type` | `"session_evidence"` | **yes** |  |
| `section` | `"1-230pm_open"` | **yes** | Section that owns this artifact. Change for another section's copy of the schema. |
| `session_date` | string | **yes** | Trading session date, UTC, zero-padded. |
| `instrument` | `"NQ"` | **yes** |  |
| `time_basis` | `"UTC"` | **yes** | Hard rule: never ET. A non-UTC value is an error, not a preference. |
| `generated_at_utc` | string | **yes** |  |
| `window` | object | **yes** | Measurement window. expected/observed must both be present so coverage is auditable. |
| `excluded_minutes` | array | **yes** | Minutes excluded from denominators (e.g. 14:25-14:29 settlement ramp). |
| `excluded_note` | string | **yes** | Why they were excluded. An empty exclusion is a silent denominator change. |
| `excluded_bars_measured` | integer | **yes** |  |
| `baseline` | object | **yes** |  |
| `modules` | object | **yes** |  |
| `rates` | object | **yes** | Every rate must be {count, denominator, ...}. A rate without a denominator is not publishable. |
| `phase` | object | null | **yes** |  |
| `consumption` | object | null | **yes** |  |
| `continuation_q1` | object | null | **yes** |  |
| `provenance` | object | **yes** | Same four names as the section_findings DB columns, so file and DB never drift. |
| `warnings` | array | **yes** |  |

---

## `https://1tradingapp.local/schemas/miniend.events/1.0`

**File:** `architecture/contracts/schemas/events.schema.json`  
**Title:** miniend daily events artifact (event_1200_events)

Daily event artifact: a dict keyed by session date (YYYY-MM-DD) plus a 'population' record describing which sessions were measured. The artifact carries NO schema key of its own (the owning section asserts its keys are exactly session dates), so it must be validated with an explicit artifact id: --schema miniend.events/1. Field set derived from the intersection of the real session records; no thresholds are encoded.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `population` | object | **yes** | Which sessions the artifact covers, and which were excluded before measuring. |

### Keys matching `^\d{4}-\d{2}-\d{2}$`

| Field | Type | Required | Meaning |
|---|---|---|---|
| `opening` | object | **yes** | Opening-shape read of the 12:00-13:00 window: dominant shape, first leg, and biggest bar. |
| `reversal` | object | **yes** | Reversal read: the leg into the turn, where the turn printed, and whether the level held. |
| `close` | object | **yes** | Close read: the last-30-minute leg, its recovery, and structural breaks before the close. |
| `census` | array | **yes** | Per-minute bars of the measured window, in clock order. |

---

## `https://1tradingapp.local/schemas/miniend.manifest/1.0`

**File:** `architecture/contracts/schemas/manifest.schema.json`  
**Title:** miniend evidence repository manifest

Index of a section's evidence repository: which sessions were built, when, and which module directories exist. Four keys, fixed set — a manifest that grows an extra key is a contract change, not a convenience.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | `"miniend.manifest/1"` | **yes** | Manifest schema id. Deliberately DIFFERENT from miniend.event_data/1: the per-session evidence record and this index are two shapes and must never share an id. |
| `sessions` | array | **yes** | Session dates with evidence in this repository, YYYY-MM-DD, ascending. Only sessions that were actually built — not every date in bars_1min. |
| `generated_at_utc` | string | **yes** | UTC build stamp. Changes on every rebuild by design; excluded from content-stability comparisons. |
| `modules` | array | **yes** | Module directory keys present under event_data/normalized/. Each must correspond to a real directory. |

---

## `https://1tradingapp.local/schemas/miniend.moves/1.0`

**File:** `architecture/contracts/schemas/moves.schema.json`  
**Title:** miniend major-moves artifact (event_1200_major_moves)

Major-moves artifact for the 12:00-13:00 section: a dict keyed by session date (YYYY-MM-DD) plus a 'population' record. Each session maps window selectors to a graded-window record carrying the section read, the direction summary, and the 'moves'/'conclusions' leg lists. This is a DIFFERENT shape from miniend.events (which keys each date by opening/reversal/close/census) and the two are deliberately not interchangeable. The artifact carries NO schema key of its own, so validate it with an explicit id: --schema miniend.moves/1. Required field sets are the intersection of the 17 real session records; no thresholds or count/denominator pairs are encoded here.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `population` | object | **yes** | Which sessions the artifact covers, and which dates were excluded before measuring. |

### Keys matching `^\d{4}-\d{2}-\d{2}$`

---
