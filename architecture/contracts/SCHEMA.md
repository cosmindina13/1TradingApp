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

## `https://1tradingapp.local/schemas/miniend.event_data_1011/1.0`

**File:** `architecture/contracts/schemas/event_data_1011.schema.json`  
**Title:** 10-11am event-length measurement, one session

Per-session output of TradingTools/miniend/scripts/10-11am_open/tools/event_length_measurer.py: the 10:00-11:00 window measured for sustained directional surges (event1 = first surge, event2 = a second surge after settling back near the baseline). Drafted from the 17 real files findings/2026-*_event_data.json; `required` is the INTERSECTION of all 17, so no field here is guessed. The one key that is not universal is `note` (7 of 17 files omit it). Null is meaningful in this shape: event1/event2 are null when the detector measured no such surge for that session. No threshold is encoded here - the tick/settle/min-surge constants live in the producer and are config, not contract.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `date` | string | **yes** | Session date (UTC, zero-padded YYYY-MM-DD). Always equals the date in the filename; the aggregate file for this family is a different shape and is not covered by this schema. |
| `has_data` | boolean | **yes** | True when the session had bars inside the measured window. Files are only written for sessions where this is true (the producer skips the rest with a stderr note), so it is true in all 17 files. |
| `status` | string | **yes** | Producer status string for the session. 'OK' in all 17 current files; other values exist in the producer for sessions it refuses to measure (INSUFFICIENT_DATA), which are never written to this family. |
| `window` | object | **yes** | The measurement window and the baseline bar, echoed from the producer's CLI parameters so the numbers stay reproducible without reading code. |
| `baseline` | number | **yes** | Baseline price in points: the close of the baseline bar. Every excursion field in this artifact is measured against it. |
| `abs_peak_high` | number | **yes** | Highest high anywhere in the window, points (absolute, not relative to the baseline). |
| `abs_peak_time` | string | **yes** | Time 'HH:MM' of abs_peak_high. Minute resolution, so it can tie the event peak_time. |
| `phase` | string | **yes** | Phase label the producer assigned to the session's volume/price profile. Observed values: BUILDING, CLEAR_1000, LATE_BUILD. Deliberately not an enum - a new session may legitimately produce a phase this 17-file sample never showed. |
| `total_bars` | integer | **yes** | Bars measured in the window (1-min bars, so 61 for a full 10:00-11:00 window including both endpoints). |
| `event1` | object | null | **yes** | The first sustained surge. null means the detector measured nothing for this session - no surge cleared the producer's thresholds (2 of 17 files). When present, every field below is always present (15 of 17 files). |
| `event2` | object | null | **yes** | A second surge after price settled back near the baseline. null means the detector measured nothing for this session - no qualifying second surge (10 of 17 files). Present in 7 of 17 files. |
| `note` | string | no | Optional free-text explanation the producer attaches when a session had no event or only one event. Omitted by 7 of the 17 files - absence means the producer wrote no note for that session, and is NOT the same as null. |
| `avg_volume` | integer | **yes** | Mean volume per bar across the window. |
| `max_volume` | integer | **yes** | Largest single-bar volume in the window. |
| `volume_ratio_peak_to_avg` | number | **yes** | max_volume / avg_volume, rounded by the producer to 2 decimals. Descriptive only - a ratio computed from this session, not a calibrated threshold. |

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

## `https://1tradingapp.local/schemas/miniend.ladder_1100/1.0`

**File:** `architecture/contracts/schemas/ladder_1100.schema.json`  
**Title:** 11-12am pivot-depth ladder, one session

Per-session ladder evidence: every bar of the 11:00-12:00 UTC window is partitioned into labelled segments (LEG_UP/LEG_DOWN/FLAT/CONFLICT) and the segments are grouped into patterns. Derived from the 17 real files; required lists are the intersection of all of them. Absent keys mean 'the detector had nothing to say for this session'; null would mean the same and is not currently emitted.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `date` | string | **yes** | Session date (UTC, zero-padded). Always equals the date in the filename. |
| `n_bars` | integer | **yes** | Bars in the measured window. 110 for every current file (11:00-12:00 at 1-min). |
| `source` | string | **yes** | Database the bars came from. An absolute machine path, so it is NOT pinned as a const — a repo move must not invalidate 17 artifacts. |
| `config` | object | **yes** | The ladder's own thresholds. Copied into the artifact so the numbers stay reproducible without reading code. |
| `day_scale` | object | **yes** | The session's own scale, used to make thresholds relative rather than absolute. |
| `coverage` | object | **yes** | Proof that the partition actually covered the window. This is a completeness block, not a status/expected/observed triple — do not add a status field to it. |
| `segments` | array | **yes** | The window partitioned into labelled segments, in time order. 1,287 items across the 17 sessions; every field present on every item. |
| `patterns` | array | **yes** | Segments grouped into patterns. 1,226 items across the 17 sessions. `unconfirmed` is absent on 72 items and `pause_bars` on 1,210 — they are optional, not nullable. |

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

## `https://1tradingapp.local/schemas/miniend.outcomes_0910/1.0`

**File:** `architecture/contracts/schemas/outcomes_0910.schema.json`  
**Title:** 09-10am outcomes record (miniend.outcomes_0910)

The graded-outcome shape written by 09-10am_open/pipelines/outcomes.py, one file per session date at event_data/normalized/outcomes/<date>.json. Derived from the 17 real files (measured 2026-11-16): `required` is the intersection of their top-level keys. It is NOT the miniend.result envelope — it carries `schema` (self-identifying), no `contract`, and `resolution` is a resolved-move record rather than a bar size — which is why it needs its own schema instead of being forced into result_envelope.schema.json. Nullable fields: null means the detector had no measurement for that session (it is a result, not a gap); every field that is ever null in the real data admits null here.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | enum: `"miniend.outcomes_0910/1"`, `"miniend.outcomes_0910/1.0"` | **yes** | Artifact schema id. These files are the only ones in the section that identify themselves, so validate_artifact.pick_schema resolves them without a `contract` fallback. |
| `module` | `"outcomes"` | **yes** | Producing stage. Fixed: this shape exists only for the outcomes module. |
| `session_date` | string | **yes** | Trading session the outcome belongs to, UTC. Never null here, unlike the envelope: a session with no wide event still produces a record (consumption.status = NO_WIDE_EVENT). |
| `instrument` | `"NQ"` | **yes** | Instrument the outcome was graded on. |
| `time_basis` | `"UTC"` | **yes** | Hard rule: never ET. Every clock key in this file (start_time, peak_time, extreme_time, clock_utc) is read against it. |
| `consumption` | object | **yes** | How much of the 09:00-09:45 wide move survived to the 10:30 cutoff. Grade thresholds live in shared/consumption.py, deliberately not restated here. |
| `resolution` | object | **yes** | How the searched leg resolved after the 09:45-10:30 search window. Note this is NOT the envelope's `resolution`: here it is a record, there it is a bar size. |
| `giveback` | object | **yes** | What the move gave back after its extreme, measured to 10:30. |
| `coverage` | object | **yes** | Bar coverage for the 10:30 cutoff window. Only three keys here — this shape predates the envelope's missing_bars/duplicate_bars, so they are not required. |

---

## `https://1tradingapp.local/schemas/miniend.phase_1011/1.0`

**File:** `architecture/contracts/schemas/phase_1011.schema.json`  
**Title:** 10-11am phase/event detection, one session

Per-session output of the 10-11am phase detector: the 10:00-11:00 UTC window segmented into sustained-move events, each graded EVENT_1 (first/primary event), EVENT_2 (a later event) or OTHER (excluded, with a reason). Drafted from the 17 real files findings/2026-*_phase.json; `required` is the INTERSECTION of all 17, so no field here is guessed. The one detected-item key that is not universal is `reason` (1 of 49 detected items carries it). Nothing in this shape is null in the current 17 files, but `detected` may be empty and `primary_fired` false - both mean the detector measured nothing that qualified. No threshold is encoded here: the minimum-duration / minimum-range constants live in the producer and are config, not contract.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `detected` | array | **yes** | Every sustained-move event the detector kept for this session, in time order. 49 items across the 17 sessions; the array is empty when nothing qualified. |
| `summary` | array | **yes** | Compact class labels for the counted events (48 labels across the 17 sessions). Shorter than `detected` in exactly one file, where the OTHER-class item is excluded from the summary - so this is a roll-up, not a 1:1 echo. |
| `primary_fired` | boolean | **yes** | True when the primary (EVENT_1) event fired for the session. False in 1 of 17 files, which means the detector measured nothing primary that day - not that the file is missing data. |

---

## `https://1tradingapp.local/schemas/miniend.result/1.0`

**File:** `architecture/contracts/schemas/result_envelope.schema.json`  
**Title:** miniend.result envelope (per-session normalized result)

The common result envelope written by a section's normalizer: one file per module per session date at <section>/event_data/normalized/<module>/<date>.json or <section>/event_data/normalized_15s/<date>.json. Derived from the 140 real envelope files under 09-10am_open/event_data/normalized/*/ that carry contract='miniend.result/1.0' (measured 2026-11-16), never from prose; `required` is exactly the intersection of their top-level keys — and still exactly the intersection after widening to the 225 envelope files the section map now reaches (adding the 68 in 1-230pm_open/event_data/normalized/*/ and the 37 in both normalized_15s/ trees changed no required key). They carry no `schema` key, so validate_artifact.pick_schema falls back to `contract` to select this schema. ONE envelope, TWO subtypes: `event_measurement` (208 files) and `normalized_measurement` (37 files, the 15-second normalizer's output, which also omits excluded_minutes/excluded_note). A second schema id was rejected because these files declare no id of their own — they would all still auto-detect as miniend.result/1.0 through `contract`, so a second id could only be selected by pinning filenames, and it would duplicate 20 required keys to express a two-value enum. NOT covered here: the 17 files in 09-10am normalized/outcomes/ (they declare miniend.outcomes_0910/1 -> outcomes_0910.schema.json) and the 2 findings/*.json files in that section, whose shapes are different and unadopted.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `contract` | `"miniend.result/1.0"` | **yes** | Envelope contract id. Also the auto-detection fallback: validate_artifact.pick_schema probes `schema`, then `schema_version`, then this key, because these files carry no `schema` key. |
| `result_type` | enum: `"event_measurement"`, `"normalized_measurement"` | **yes** | What the file is: a measured event result for one module over one session, not a cross-session aggregate study. Two subtypes share the envelope: event_measurement (208 files, an event detector's result) and normalized_measurement (37 files, the shared price normalizer's output at 15sec resolution, which also omits excluded_minutes/excluded_note). An aggregate would need a second id, not a third value here. |
| `module` | string | **yes** | Producing module. Observed: event_0900_0910_patterns, event_0915_1000_patterns, event_0919_drop_scanner, event_box_pattern_scanner, event_london_opening, legs. Deliberately not an enum: a new module is a new value, not a schema change. |
| `module_version` | string | **yes** | Version of the mapping that produced the file. All 140 today carry 'legacy-source/1' (an adapter over a frozen scanner); a producer rewritten natively should bump this rather than keep claiming legacy. |
| `generated_at_utc` | string | **yes** | When the artifact was written, ISO-8601 UTC ending in Z. |
| `instrument` | `"NQ"` | **yes** | Instrument the measurements belong to. A second instrument needs its own envelope decision, not a silent value. |
| `time_basis` | `"UTC"` | **yes** | Hard rule: never ET. A non-UTC value is an error, not a preference — every downstream join and window edge assumes UTC. |
| `session_date` | string | null | **yes** | Trading session the measurements belong to. Null in 9 of 140 files: when the scanner returned no usable result the producer keeps the file and writes null instead of dropping it, so the hole stays visible rather than vanishing (see coverage.status = MISSING and the MISSING_RESULT warning). |
| `resolution` | string | **yes** | Bar size the module measured on. Observed: 1min (120 files) and 15sec (20 files). Free-form bar size on purpose; RESULT_CONTRACT.md allows any explicit value. |
| `aggregation_period` | enum: `"1d"`, `"3d"`, `"7d"`, `"all_available"` | **yes** | Study period the file aggregates over. Only '1d' is observed today; the other three are the RESULT_CONTRACT.md vocabulary, listed so a later multi-session adapter does not need a schema edit. Independent of `resolution`: 15-second bars are not a 15-day period. |
| `coverage` | object | **yes** | Bar coverage for the module's window. Every file carries it, including the ones with no result, so coverage is auditable without opening the scanner. Closed object: a new coverage field is a schema change, not a stray key. |
| `windows` | object | **yes** | Named measurement windows, half-open UTC [start, end). Empty {} in all 140 files today: the windows currently live in the module code, not the artifact. Left an open object so a producer that starts publishing them needs no schema change. |
| `events` | array | **yes** | Detected events, empty in 84 of 140 files. The 56 non-empty ones carry module-specific fields (a BOX_FLAG event has drop_start/drop_end/body_start/box_height_pt, another module differs), so items stay unconstrained rather than pretending one event shape fits all modules. |
| `measurements` | object | **yes** | The numbers: points, ticks, volumes, ratios. Distances are points; a `_ticks` field exists only where tick evidence is kept deliberately. Empty in 29 files (the ones with no result). |
| `features` | object | **yes** | Derived indicators built from measurements (e.g. a resistance block with time/range_ticks/net_ticks/volume). Empty in 106 files. |
| `labels` | object | **yes** | Interpretations of the measurements (e.g. pattern = V_SHAPE). A label must be traceable to features or measurements; unknown values are null or UNKNOWN, never silently inferred. |
| `comparisons` | object | **yes** | Relationships to other sessions, windows or resolutions. Empty in all 140 files today; a rate here must carry count + denominator. |
| `excluded_minutes` | array | no | Minutes of the session deliberately excluded from the measurement (observed: [865, 869] = 14:25-14:29, the settlement ramp, in all 68 files that carry it). Optional because the normalized_measurement subtype does not emit it — absence is not the same as an empty list. |
| `excluded_note` | string | no | Why those minutes were excluded, in words (e.g. '14:25-14:29 settlement ramp: 1.81x body volume, an artifact of the close'). Optional for the same reason as excluded_minutes. |
| `warnings` | array | **yes** | Why a value is missing or suspect. An empty array means nothing was flagged; 21 of 140 files carry at least one. |
| `source` | object | **yes** | Provenance of the numbers: observed keys module (the .py file), database (absolute source path) and source_schema. Present in all 140 files. |
| `legacy` | object | **yes** | The original source record, preserved verbatim by the adapter so a lossless re-derivation is possible when a mapping is doubtful. |

---

## `https://1tradingapp.local/schemas/miniend.start_of_hour_1011/1.0`

**File:** `architecture/contracts/schemas/start_of_hour_1011.schema.json`  
**Title:** 10-11am start-of-hour event ladder, one session

Per-session start-of-hour ladder: the same 10:00 UTC anchor event is measured three times, at anchor tolerances 0, 2 and 4 minutes, and each rung reports the event, the pre-window padding, the first-bar coin-flip statistics and the aftermath. Drafted from the 17 real files findings/start_of_hour_2026-*.json; every `required` list is the INTERSECTION of the real objects it describes (17 files x 3 rungs = 51 results), so no field here is guessed and no field is optional in the current evidence. Null is meaningful in exactly one place: aftermath.consumed_at_time is null when the event was never consumed. DELIBERATELY NOT COVERED: findings/start_of_hour_all.json is a different aggregate shape (anchor, anchor_minute, generated_utc, ladder_minutes, population, schema_version, sessions, summary, window) and must not be validated against this schema. No threshold is encoded here - the rung constants are config values echoed into cfg, not contract rules.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `date` | string | **yes** | Session date (UTC, zero-padded YYYY-MM-DD). Always equals the date in the filename. |
| `anchor` | string | **yes** | Anchor time of day the ladder is built around, 'HH:MM' UTC. '10:00' in all 17 files; the anchor_minute in cfg is the same value in minute-of-day form. |
| `has_data` | boolean | **yes** | True when the session had bars covering the anchor window. True in all 17 files (the producer writes a session file only when it has data). |
| `status` | string | **yes** | Top-level producer status for the session, e.g. 'OK'. Distinct from the per-rung result.status and from cfg.status (which is a calibration marker). |
| `cfg` | object | **yes** | The detector's own parameters, copied into the artifact so the numbers stay reproducible without reading code. Identical key set at the top level and inside every ladder result; the values differ per rung (search_window and anchor_tolerance_minutes move together with the rung). |
| `ladder` | array | **yes** | One entry per anchor tolerance, in ascending order and always three long in the current evidence (tolerances 0, 2, 4). An empty or shorter ladder means the producer swept fewer rungs, not that evidence is missing. |

---
