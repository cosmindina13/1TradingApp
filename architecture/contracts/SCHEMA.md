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

## `https://1tradingapp.local/schemas/miniend.extension_0830_0709/1.0`

**File:** `architecture/contracts/schemas/extension_0830_0709.schema.json`  
**Title:** 07-09am 08:30 event-extension clock

What happens AFTER the parent 07-09am tool's 07:50 boundary: the resolution of movements the tool saw but could not finish watching, plus the clocks (start, end, length, travel) of those moves. Drafted from TradingTools/miniend/scripts/07-09am_open/findings/event_extension_0830.json; every `required` list is the INTERSECTION of the real objects it describes (17 per_session rows), so no field is guessed and no field is optional in the current evidence. The parent tool's own verdicts are carried through unchanged - this artifact extends the clock, it does not re-judge. NULL IS MEANINGFUL here: a session with no qualifying peak has peak_utc, start_of_move, end_of_move, direction, travel_ticks and length_min all null (state NO_PEAK, 2 sessions), so those six fields must accept null; tool_sell_bar is null on the sessions where the parent tool never printed a sell bar, and extra_long / resolved_after_tool_window are booleans on every row. DIRECTIONAL HONESTY: the parent tool can only find a DOWN move (it takes the window high as the peak and scans for lower lows), so RESOLVED_UP exists here and is invisible to it - that limitation is stated in directional_honesty and must not be read as a defect in this file. No threshold is encoded here: the 25% chop band, the 3-minute resolution hold and the 10-minute extra-long cut are prose in definitions{}, not schema constraints.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `title` | string | **yes** | Producer's own title for the artifact, e.g. 'Average time for unresolved movements'. |
| `extension_window_utc` | string | **yes** | The extended observation window as UTC 'HH:MM-HH:MM' of day, e.g. '06:45-08:30'. UTC, taken literally - never converted to ET. |
| `tool_window_utc` | string | **yes** | The parent tool's own window, 'HH:MM-HH:MM' UTC, e.g. '06:45-07:50'. Its right edge is the boundary this artifact extends past. |
| `scope` | string | **yes** | Free-text statement of what this artifact covers, carried verbatim from the producer, e.g. 'What happens AFTER the parent tool's 07:50 boundary. The parent tool's own verdicts are carried through unchanged.' |
| `directional_honesty` | string | **yes** | Free-text statement of the parent tool's blind spot: it can only find a DOWN move, so RESOLVED_UP here is invisible to it. Kept verbatim as a provenance note - it documents an asymmetry, it does not invalidate the counts. |
| `sessions` | integer | **yes** | Sessions in the population (17) - the denominator for every count and every state in state_counts. |
| `definitions` | object | **yes** | The producer's own definitions of the terms its states and counts rely on, copied in verbatim so the verdicts are reproducible without reading code. The numeric cuts mentioned in the text (25% chop band, 3-minute hold, 10-minute extra-long) are producer definitions, not schema constraints. |
| `state_counts` | object | **yes** | How many of the 17 sessions ended in each terminal state; must sum to sessions. RESOLVED_DOWN and CHOPPED are the parent tool's verdicts, NO_PEAK means there was no qualifying peak to extend, RESOLVED_UP is a state the parent tool cannot produce at all (see directional_honesty). |
| `resolved_in_tool_window` | integer | **yes** | Sessions already resolved inside the parent tool's 07:50 window (8). Complement of unresolved_in_tool_window. |
| `unresolved_in_tool_window` | integer | **yes** | Sessions the parent tool left open at 07:50 (9). The population this artifact was written to explain. |
| `still_open_at_0830` | integer | **yes** | Sessions with no resolution even by 08:30, the end of the extension window (0 in the current evidence - the extension closed every open move). |
| `resolved_after_tool_window` | integer | **yes** | Sessions that resolved after 07:50, i.e. only became visible because of the extension (11). Counted per session, independent of state. |
| `extra_long_count` | integer | **yes** | Sessions whose movement took more than the extra-long cut to begin resolving (13). |
| `start_of_move_clock` | object | **yes** | Clock-of-day statistics for start_of_move across the sessions that have one (n = the non-NO_PEAK rows), as UTC 'HH:MM'. |
| `end_of_move_clock` | object | **yes** | Clock-of-day statistics for end_of_move across the sessions that have one, as UTC 'HH:MM'. Same n as start_of_move_clock - the clocks are read off the same rows. |
| `length_min` | object | **yes** | Duration statistics of the moves, in minutes, over the rows that have one. This is the quantity the artifact's title is about. |
| `travel_ticks` | object | **yes** | Size statistics of the moves, in ticks, over the rows that have one. |
| `per_session` | array | **yes** | One row per session, 17 in the current evidence, ascending by date and in the same order as the sibling spike census. A NO_PEAK row carries nulls in peak_utc, start_of_move, end_of_move, direction, travel_ticks and length_min, plus a short note - nulls there mean 'nothing to extend', not 'not measured'. |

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

## `https://1tradingapp.local/schemas/miniend.opening_0700/1.0`

**File:** `architecture/contracts/schemas/opening_0700.schema.json`  
**Title:** 07-09am 07:00 opening-window shape ladder

Cross-session shape census of the 07:00 opening window (window_utc 06:55/07:15, 1-minute bars) written by scripts/07-09am_open: every valid session is classified into exactly one shape state, and the census reports counts, a shared denominator and the rate derived from them. Drafted from the single real artifact findings/07_00am_opening.json (15 valid sessions of 20 candidate dates, 35 named legs); every `required` list is the INTERSECTION of the real objects it describes, so no field here is guessed. Each `rates` value is the matching `counts` value divided by that block's `denominator` - the arithmetic is stated in the descriptions and checked by validate_artifact.py, never encoded as a JSON Schema constraint. Null does not occur anywhere in the evidence, so no field is nullable. DELIBERATELY NOT COVERED: no threshold, no state vocabulary enum and no session count is fixed here; `population.excluded` states exclusions as reasons (e.g. INCOMPLETE, NO_LEGS) rather than as zero counts, and that distinction is preserved.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `module` | any | **yes** | Producer module name, '07_00am_opening'. Identifies which scanner wrote the artifact. |
| `version` | any | **yes** | Document version of this artifact, the string '1.0'. It is NOT a schema id and must not be resolved as one; the schema id lives in the registry. |
| `generated_utc` | string | **yes** | UTC timestamp at which the artifact was generated, ISO-8601 with microseconds and a +00:00 offset. |
| `window_utc` | string | **yes** | The measured opening window as 'HH:MM/HH:MM' UTC ('06:55/07:15'), start and end joined by a slash. Not an 'HH:MM-HH:MM' pre-window form. |
| `resolution` | string | **yes** | Bar resolution the window was measured on, e.g. '1min'. A label echoed from the producer, not a duration in seconds. |
| `population` | object | **yes** | Which sessions the census covers and which candidate dates were excluded, with the reason for each exclusion spelled out instead of silently zero-filled. |
| `states` | object | **yes** | The shape-state census: the vocabulary, the per-state counts, the single shared denominator and the per-state rates derived from them. |
| `first_leg_direction` | object | **yes** | Direction of the first named leg of each session, counted per direction with its own denominator, rates and a standing caveat about how it may be used. |
| `leg_count_distribution` | object | **yes** | Summary of how many named legs a session carries. Descriptive statistics only - no histogram, no per-count tally. |
| `direction_sequences` | object | **yes** | Date-keyed map of each session's leg-direction sequence as a compact string of U/D letters (e.g. 'DUD' = down, up, down). The sequence length equals that session's named_leg_count. |
| `per_session` | object | **yes** | Date-keyed map holding the full shape decomposition of one session: its state, its named-leg count, its first-leg direction and the legs themselves. |
| `retired_states` | object | **yes** | State-name-keyed map of shape states that were considered and deliberately retired, each with the measurement that killed it. An empty object means nothing was retired; a present entry is a recorded decision, not a missing measurement. |
| `limits` | array | **yes** | The producer's own list of standing limits on what this census may be used to claim (sample size, one shape per session, descriptive-only status, direction not tradeable). Order is the producer's, not sorted. |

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

## `https://1tradingapp.local/schemas/miniend.pre_london_0709/1.0`

**File:** `architecture/contracts/schemas/pre_london_0709.schema.json`  
**Title:** 07-09am per-session pre-London tool output

Per-session pre-London measurement written by the 07-09am detector: the upside buildup into its peak, the sell-off that follows it, and the 07:17-07:18 resistance study over 15-second bars. Drafted from TradingTools/miniend/scripts/07-09am_open/findings/pre_london_2026-08-10_run1.json and ..._run2.json, which are byte-identical duplicates of one session (2026-08-10, md5 3a3aa024e8244fa497c119083f67cb40), so one schema covers both. Every `required` list is the INTERSECTION of the real objects it describes - the three candidate/hit/momentum arrays share one item shape, and that shape's `required` is the 9 keys common to all 21 items (13 candidates + 2 hits + 6 momentum_bars), which is why the two per-array flag keys are properties but not required. Array lengths are data-dependent and deliberately unconstrained: hits and momentum_bars can legitimately be empty on a session with no resistance (see pre_london_latest.json), so no minItems is encoded anywhere. No threshold is encoded either - every ratio and percentage is the producer's measured value, not a contract rule. DELIBERATELY NOT COVERED: the wrapper shape in pre_london_latest.json (schema/source/population/tool_output) is a different envelope and has its own schema, miniend.pre_london_latest_0709/1.0.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `date` | string | **yes** | Session date (UTC, zero-padded YYYY-MM-DD). Equals the date embedded in the file's own body, not necessarily the date in the filename. |
| `bar_count_1m` | integer | **yes** | Number of 1-minute bars the detector read for the session window (66 in the 2026-08-10 file, whose window is 06:45-07:50 UTC). |
| `bar_count_15s` | integer | **yes** | Number of 15-second bars read for the same window (261 in the 2026-08-10 file). The resistance study below is computed on this finer resolution. |
| `peak_utc` | string | **yes** | Time of day the buildup peaked, 'HH:MM' UTC ('07:18' on 2026-08-10). Minute resolution on purpose - the producer rounds here; the finer bar timestamps appear in sell and resistance_07_17_18. |
| `buildup_ticks` | number | **yes** | Size of the pre-London upside buildup from its origin to the peak, in ticks (232.0 on 2026-08-10). A magnitude, so it is never negative; the buildup's direction is implied by the section, not stored. |
| `buildup_duration_min` | integer | **yes** | Length of the buildup in minutes (33 on 2026-08-10). |
| `buildup_avgvol` | number | **yes** | Mean per-bar volume across the buildup (3088.0 on 2026-08-10). The basis for peak_vol_ratio and sell_vol_ratio. |
| `buildup_avgrange` | number | **yes** | Mean per-bar high-low range across the buildup, in ticks (29.8 on 2026-08-10). |
| `peak_body_pct` | number | **yes** | Body of the peak bar as a percentage of that bar's range (14.0 on 2026-08-10). A small body at the peak is the exhaustion signal the detector reports; the grading thresholds are the producer's, not the schema's. |
| `peak_vol_ratio` | number | **yes** | Peak-bar volume divided by buildup_avgvol (1.75 on 2026-08-10). |
| `sell` | object | **yes** | The sell-off that followed the peak: the sell bar, the first scan window, and the follow-through windows scanned after it. A small stable object - the same 11 keys on every file, so it is closed here. |
| `resistance_07_17_18` | object | **yes** | The 07:17-07:18 UTC resistance study on 15-second bars: every candidate bar in the window, the rejection hits graded out of them, the momentum bars that pushed through, and the zone they jointly form. A small stable object with the same 9 keys on every file, so it is closed here. |
| `phase` | string | **yes** | Phase label the detector assigned to the session, as free text in the producer's vocabulary ('COORDINATED_SELL' on 2026-08-10). Not an enum here - the vocabulary belongs to the producer. |
| `confidence` | string | **yes** | Detector's confidence in the phase label ('HIGH' on 2026-08-10, 'PARTIAL' in pre_london_latest.json). A producer grade, not a validator result. |

---

## `https://1tradingapp.local/schemas/miniend.pre_london_latest_0709/1.0`

**File:** `architecture/contracts/schemas/pre_london_latest_0709.schema.json`  
**Title:** 07-09am pre-London wrapper (source + population + embedded tool output)

The 07-09am runner's `latest` wrapper: provenance about which tool ran and over which sessions, plus the per-session pre-London measurement embedded verbatim under tool_output. Drafted from TradingTools/miniend/scripts/07-09am_open/findings/pre_london_latest.json (the only instance, 2026-09-15). Every `required` list here is the intersection of the real objects it describes. tool_output is the SAME measurement shape as miniend.pre_london_0709/1.0, but it is a different envelope: it adds `coverage` (a data-completeness block the run files do not carry), and its resistance zone is nullable because that session detected no zone - so this file gets its own subschema rather than a $ref across files. tool_output itself is open (additionalProperties true) because the nested blocks evolve with the producer; its 15 real keys are required, and its nested blocks are closed and explicitly typed. No threshold is encoded: every ratio, percentage and count is the producer's measured value, and array lengths are deliberately unconstrained (hits and momentum_bars are EMPTY in this file and must stay valid).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | string | **yes** | Self-declared schema id of the embedded payload, as written by the producer: 'miniend.pre_london/1.0'. That id has no registered validator prefix, which is why the 07-09am contract pins this filename to a schema id instead of trusting the self-declaration. |
| `generated_utc` | string | **yes** | When this wrapper was written, ISO-8601 UTC with offset and fractional seconds ('2026-10-10T17:47:22.080649+00:00'). Ties the wrapper to a run, not to the session it describes - the two dates here differ by a month on purpose (the wrapper was regenerated over an older session). |
| `source` | object | **yes** | The executed producer and how it exited. A small stable object (3 keys), so it is closed. This is the audit trail that says which script produced tool_output. |
| `payload_is_json` | boolean | **yes** | True when the tool's stdout was parseable JSON and therefore embedded under tool_output. True on this file; false would mean tool_output is absent or a raw string, which is why no `required` of tool_output's inner keys is stated at this level. |
| `population` | object | **yes** | Which sessions the embedded measurement covers. A small stable object (5 keys), so it is closed. Describes the run's scope, so a single-session wrapper and a multi-session sweep both fit. |
| `tool_output` | object | **yes** | The embedded per-session measurement, verbatim from the tool. Same 14 measurement keys as the run files of miniend.pre_london_0709/1.0 plus a `coverage` block, and all 15 are required here. Open at this level on purpose: the nested blocks are the producer's and grow over time, while each block below that the contract depends on is typed and closed. |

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

## `https://1tradingapp.local/schemas/miniend.scan_0709/1.0`

**File:** `architecture/contracts/schemas/scan_0709.schema.json`  
**Title:** 07-09am section scan (volume, SMC, consumption)

Whole-section scan of the 07:00-09:00 UTC window written by scripts/07-09am_open: it merges the volume spikes and the SMC breaks into linkage clusters, grades how much of each significant move was consumed, and records the trailing-volume episodes that frame the section. Drafted from the single real artifact findings/07-09am_scan.json (17 sessions, 355 events, 26 cluster items, 163 trailing episodes). Every `required` list is the INTERSECTION of the real objects it describes, computed from that evidence, so no field here is guessed. `clusters` holds three array families - BOTH (20 items), VOL_ONLY (5 items) and PRICE_ONLY (1 item) - that all share ONE item subschema: its `required` is the 16-key intersection across all 26 items, while `by_direction` and `timing` appear in `properties` only because the PRICE_ONLY item (and one VOL_ONLY item) does not carry them. Null is meaningful in exactly one place: a cluster's consumed_mean_pct/consumed_median_pct is null when nothing was measured to consume. DELIBERATELY NOT COVERED: no threshold is encoded - `floor`, `spike_x`, `near_min`, `leg_bars`, `tolerance` and `min_days` are echoed producer parameters, not contract rules; and the grade vocabulary is not asserted complete, because the same artifact shows grade maps with one, two, three or zero keys.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `population` | object | **yes** | The session population the scan was run over. |
| `config` | object | **yes** | The scanner's own parameters, copied in so the numbers stay reproducible without reading code. Values are echoed, never asserted as thresholds by this schema. |
| `totals` | object | **yes** | Section-wide event tallies. `events` is every scanned event; the three family counters partition the linked ones and are not expected to sum to `events`. |
| `consumption` | object | **yes** | How much of each significant move was consumed, section-wide: counts, percentages, the grade tallies and the timing of consumption. |
| `length` | object | **yes** | Length summary of the significant moves, in points. |
| `clusters` | object | **yes** | The linkage clusters, split by family: BOTH (volume spike and structure break, 20 items), VOL_ONLY (volume only, 5 items) and PRICE_ONLY (structure only, 1 item). All three families validate against the single shared item subschema; the family, not the schema, is what marks an item as price-only or volume-only. |
| `trailing_episodes` | object | **yes** | Trailing-volume episodes: the detector's configuration and the episodes themselves, each an unbroken run of bars whose volume stayed above the baseline multiple. |

---

## `https://1tradingapp.local/schemas/miniend.spike_event_0709/1.0`

**File:** `architecture/contracts/schemas/spike_event_0709.schema.json`  
**Title:** 07-09am 07:16 spike event census

Cross-session census of the 07:16-07:19 UTC spike event over the 17-session 07-09am population: a gate (small body, high volume, long upper wick) is applied to every bar in the 12-bar window and the hits are counted per session. Drafted from TradingTools/miniend/scripts/07-09am_open/findings/0716_spike_event.json; every `required` list is the INTERSECTION of the real objects it describes (17 per_session rows, 11 tagged), so no field is guessed and no field is optional in the current evidence. Scope is the EVENT PERIMETER ONLY - market direction, continuation, fade and aftermath are deliberately not measured here. The event-level detail keys on a per_session row (event_body_pct, event_length_s, event_vol_ratio, event_range_ticks, event_wick_ticks, first_hit, last_hit) exist only on the 11 tagged sessions, so they are allowed but not required. No threshold is encoded here: definition.body_pct_max / vol_ratio_min / wick_min_ticks are the detector's own gate constants echoed into the artifact so the counts stay reproducible, not contract rules.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `event` | string | **yes** | Human label of the event being censused, e.g. '07:16-07:19 spike event'. Names the same window as window_utc. |
| `window_utc` | string | **yes** | The censused window as UTC 'HH:MM:SS-HH:MM:SS' of day, e.g. '07:16:00-07:19:00'. Times are UTC, taken literally. |
| `window_bars` | integer | **yes** | Number of 1-minute bars in the censused window (12 in the current evidence), i.e. the per-session denominator of the scan. |
| `scope` | string | **yes** | Free-text statement of what this artifact does and does not measure, carried verbatim from the producer so the perimeter is never inferred. Currently: EVENT PERIMETER ONLY. |
| `sessions_scanned` | integer | **yes** | Sessions the detector ran over (17) - the denominator for sessions_tagged and sessions_with_no_tag. |
| `sessions_tagged` | integer | **yes** | Sessions with at least one bar passing the gate (11). Must not exceed sessions_scanned. |
| `sessions_with_no_tag` | integer | **yes** | Sessions scanned with zero hits (6). sessions_tagged + sessions_with_no_tag = sessions_scanned. |
| `definition` | object | **yes** | The detector's gate, copied into the artifact so the counts are reproducible without reading code. These are the producer's thresholds ECHOED for reference - they are deliberately typed as plain numbers, not const/minimum rules, because moving a threshold must not invalidate historical evidence. |
| `hit_counts` | object | **yes** | Distribution of per-session hit counts across the tagged sessions (n = sessions_tagged). Describes how many qualifying bars a tagged session produced, not a price quantity. |
| `event_length_seconds` | object | **yes** | Duration statistics of the tagged event runs, in seconds. A run can be zero seconds long when a single bar qualifies. |
| `event_wick_ticks` | object | **yes** | Upper-wick size statistics of the tagged event bars, in ticks. Wick size cannot be negative. |
| `event_range_ticks` | object | **yes** | Bar-range statistics of the tagged event bars, in ticks, for contrast with the wick measure. |
| `per_session` | array | **yes** | One row per scanned session, 17 in the current evidence (the 17 intraday dates of the replay population; overnight-rollover days have no session to scan). Rows are in ascending date order. The event-level detail keys appear only on tagged rows - an untagged row has hits = 0 and no event statistics, by construction, not by omission. |

---

## `https://1tradingapp.local/schemas/miniend.start_of_hour_0709/1.0`

**File:** `architecture/contracts/schemas/start_of_hour_0709.schema.json`  
**Title:** 07-09am start-of-hour measurement — one or all anchors

One start-of-hour record set written by scripts/07-09am_open/pipelines/scan_start_of_hour.py via shared/start_of_hour.py + shared/anchors.py. Two files share this id: start_of_hour.json (2 anchors, 34 records) and start_of_hour_all.json (6 anchors, 102 records) — same shape, different anchor count. Every rate carries count + denominator. Times UTC, windows half-open. The `schema` field in the artifact is the legacy `miniend.start_of_hour/1.0`; the registry id is the 0709 prefix (contracts.toml pins each filename).

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | string | **yes** | Legacy artifact schema string. Always 'miniend.start_of_hour/1.0'; the registry id (miniend.start_of_hour_0709/1) lives in the contracts registry, not in the file. |
| `built_at_utc` | string | **yes** | ISO-8601 UTC build timestamp. |
| `instrument` | string | **yes** | Instrument. Always 'NQ'. |
| `bar_source` | string | **yes** | Source bar table. Always 'bars_1min'. |
| `resolution` | string | **yes** | Bar resolution. Always '1min'. |
| `anchors` | array | **yes** | Anchors measured, as HH:MM strings. 2 for start_of_hour.json (07:00, 08:00), 6 for start_of_hour_all.json (07:00..12:00). |
| `tolerance_ladder` | array | **yes** | The anchor_tolerance_minutes rungs published (0, 2, 4). Defined once in shared/anchors.py TOLERANCE_LADDER. |
| `population` | object | **yes** | Population descriptor: query string, excluded rollover sessions, and the usable session list. The denominator for every rate. |
| `store_bars` | boolean | **yes** | Whether raw bars are stored inside each record (true) or omitted (false). |
| `records` | array | **yes** | One record per (date, anchor). Carries the full ladder + measurement + per-leg detail. |
| `summary` | object | **yes** | Per-anchor aggregate: complete count, tolerance-ladder rates, leg-count distribution, mean event / wipe. Keyed by anchor HH:MM. |
| `outlier_flags` | array | **yes** | Flagged outlier sessions (not removed, not counted as missing). |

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

## `https://1tradingapp.local/schemas/miniend.tools_study_0709/1.0`

**File:** `architecture/contracts/schemas/tools_study_0709.schema.json`  
**Title:** 07-09am tools study (pre-London + volume scanner aggregates)

Cross-session aggregate over the 17 NQ sessions of the 07-09am population: the result of running the two detector tools (event_french_market_v4.py over the pre-London 06:45-07:50 UTC window, and volume_filter_scanner.py over 07:00-09:00 against a 06:00-07:00 baseline) and folding their per-session output into one study. Two tools, two halves: tools.pre_london carries the resistance/buildup/sell study plus a date-keyed per_session map for every session; tools.volume_scanner carries the recurrence aggregates that survived the scanner's minimum-recurrence gate. Every `required` list here is the INTERSECTION of the real objects it describes (17 per_session entries; 22 spike_areas; 10 minute_leaders), computed from the artifact, not guessed. Null is meaningful in exactly the places it occurs: per_session.peak_utc, sell_*, event_ended, total_drop_ticks, sell_low and sell_vol_ratio are null on the 9 sessions whose sell phase was suppressed or never measured - null means the producer measured nothing there, NOT that the field is missing. DELIBERATELY NOT COVERED: minute-bucket keys of peak_utc_distribution are data-dependent (only buckets where a peak landed are written), so that map is validated by pattern rather than by a `required` list; the same reasoning applies to the date keys of per_session. No threshold is encoded here - the scanner's ratio and recurrence constants are config echoes, not contract rules.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `population` | object | **yes** | Which sessions the study is computed over. Every aggregate in tools is stated against this population, so the counts below are the denominators for all rates in the file. |
| `tools` | object | **yes** | One entry per detector tool that fed the study. Two tools today; a third tool would be a shape change, so foreign keys are rejected here. |

---

## `https://1tradingapp.local/schemas/miniend.volume_scanner_0709/1.0`

**File:** `architecture/contracts/schemas/volume_scanner_0709.schema.json`  
**Title:** 07-09am volume scanner evidence

Frozen evidence from volume_filter_scanner.py: which minutes of the 07:00-09:00 UTC target window spike against BOTH a trailing local baseline and the 06:00-07:00 prior-hour baseline, and which of those minutes repeat across sessions. The tool was deleted on 2026-09-30, so this file is the only surviving source - it can never be re-generated and the `_note` field says so. Every `required` list is the INTERSECTION of the real objects it describes (22 spike_areas, 10 minute_leaders), computed from the artifact rather than guessed; no field is optional in the current evidence and no null occurs anywhere in the artifact, so no field is nullable here. Note carefully: volume_scanner.schema_version is an artifact-local INTEGER (the producer's own output-format counter), NOT a schema id - it is deliberately not a `const` string and must not be confused with this schema's $id; artifacts still self-declare their miniend.* id elsewhere. No threshold is encoded here: windows, ratios and the recurrence gate are config echoes recorded for reproducibility, and the ratios are compared against them by the evidence, not by this schema.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `_note` | string | **yes** | Author commentary, written by hand when the artifact was frozen. Explains that the producing tool was deleted and this snapshot is the only remaining source, so the file must not be regenerated or edited. Underscore-prefixed to mark it as commentary, not measurement. |
| `_tool` | string | **yes** | Author commentary naming the producing tool, including its '(deleted)' marker (e.g. 'volume_filter_scanner.py (deleted)'). Provenance that cannot be recovered from the tree any more. |
| `_params` | object | **yes** | The command-line parameters the scan was launched with, recorded so the run stays reproducible on paper. Free-form window strings here; the canonical window form is volume_scanner.windows. |
| `population` | object | **yes** | Which sessions the scan was pointed at, before any completeness filtering. volume_scanner.sample says how many of these turned out usable. |
| `volume_scanner` | object | **yes** | The scan's own report: provenance, windows, config, sample, the hour-level comparison, the gated spike areas, the per-minute leaderboard and the producer's reading of all of it. |

---
