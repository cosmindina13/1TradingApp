# NQ 09:50–10:20 UTC Movement-Shape Scanner

## Short answer

This tool is a **direction-neutral movement scanner**. It reads NQ replay bars from `replaydata.duckdb`, scans the fixed `09:50–10:20 UTC` core window, and describes the path as a sequence of measurable price-action constructs. It does not predict where price will go or make a trade recommendation.

It currently runs at two resolutions:

- `1min`: the primary, calibrated resolution
- `15sec`: a finer refinement using mapped duration and range thresholds

The latest verified run scanned **17 paired sessions**. The two resolutions agreed on the primary scenario for **8/17 sessions (47.1%)**. That disagreement is useful information: it shows that the resolutions are not merely producing the same label with different formatting.

## What the scanner actually discovers

The scanner does **not** search the whole trading day for arbitrary events. It divides the fixed core window into six measurement anchors:

| Anchor | UTC window | Purpose |
|---|---:|---|
| `initial` | 09:50–09:55 | Measures the first opening movement |
| `response` | 09:55–09:56 | Measures the immediate reaction |
| `follow` | 09:56–10:07 | Measures the first follow-through period |
| `counter` | 10:06–10:10 | Measures an opposing move and possible reversal decision |
| `bridge` | 10:10–10:15 | Measures the middle/bridge period |
| `late` | 10:15–10:20 | Measures the late resolution |

The scanner fetches a wider context window, `09:45–10:25 UTC`, so that movement at the edge of the core window is not truncated. The context bars are used for comparison and boundary protection, but they are not counted as additional core phases.

Each anchor receives:

- A primary classification
- A direction, reported as secondary information
- Net movement in ticks
- Total range in ticks
- Anchor duration
- Flags for additional constructs
- Confidence
- Where possible, the exact detected start/end and detected duration of the supporting sub-span

## Features

### 1. Two-resolution comparison

The tool can run one resolution or both:

- `--resolution 1min`
- `--resolution 15sec`
- `--resolution both`

The 1-minute thresholds are derived from the available 1-minute sample. The 15-second pass maps those definitions using resolution-specific overlays. In particular, it changes the minimum bar count and large-bar thresholds so that a 15-second result is not judged by a threshold that was calibrated for a 1-minute bar.

The paired report contains:

- One report for 1-minute bars
- One report for 15-second bars
- The paired date list
- The number of matching primary scenarios
- The scenario agreement percentage

### 2. Direction-neutral shape measurement

The scanner measures movement rather than requiring the market to move in a chosen direction. For example, an upward impulse and a downward impulse can both qualify as `IMPULSE`.

The main movement measures are:

- `net_ticks`: first open to last close, converted to ticks
- `path_ticks`: sum of individual bar ranges, representing the traveled path
- `range_ticks`: highest high to lowest low
- `efficiency`: absolute net movement divided by traveled path
- `direction`: UP, DOWN, or FLAT, but not the primary classification criterion

This is useful for the user's stated preference: the scanner can describe a movement shape without forcing every result into an UP or DOWN category.

### 3. Fixed-window segmentation

The six anchors make the report auditable. The user can see what happened in each time slice rather than receiving only one opaque session label.

The clock slices are intentionally fixed. They are measurement lenses, not proof that 10:00 UTC is a natural market boundary. The scanner allows constructs to be measured within each anchor and reports exact detected sub-spans where the classification supports one.

### 4. Construct detection

The scanner recognizes the following price-action constructs:

| Construct | Meaning | How it works |
|---|---|---|
| `IMPULSE` | Sustained one-sided movement | The anchor has enough net excursion in one direction and enough efficiency, meaning the path did not waste too much movement in opposing bars. |
| `REJECTION` | A probe that fails to continue | A bar moves against the prior direction, has a meaningful opposing wick, and has a relatively small body. |
| `CONTINUATION` | Follow-through in the established direction | The movement continues in the prior direction and clears the configured net and efficiency requirements. |
| `REVERSAL` | A meaningful change of direction | An opposing move is strong enough and/or retraces enough of the prior movement to qualify as a reversal rather than a small counter-leg. |
| `CONSOLIDATION` | Bounded chop or box | The bars remain inside a limited price band with limited net progress for at least the required number of bars. |
| `ACCELERATION` | A large or unusually energetic bar/segment | A bar or detected segment clears the resolution-specific large-bar range threshold and has enough directional net movement. |
| `COUNTER_LEG` | An opposing attempt that has not proven a reversal | The market moves against the prior direction, but the evidence does not yet satisfy the reversal condition. |
| `BREAKOUT` | Exit from consolidation with follow-through | Price exits the detected band and then continues in the breakout direction with enough net movement and efficiency. |

The scanner can attach more than one flag to an anchor. For example, an anchor may contain both a large bar and a rejection bar. The primary label is chosen from a priority order, while the flags preserve the additional evidence.

### 5. Session-level scenario labels

After the six anchors are classified, the scanner combines them into a session-level scenario:

| Scenario | Meaning | How it works |
|---|---|---|
| `STRONG_CONTINUATION` | Initial impulse followed by clean continuation | The initial anchor is an impulse, the follow anchor continues it, and no meaningful counter-move interrupts the path. This candidate exists in the classifier but did not occur in the latest 17-session sample. |
| `CONTINUATION_WITH_COUNTER` | Trend continues after a failed counter-move | The initial move is strong, the market tries to move against it, but the original direction resumes before a successful reversal occurs. |
| `COUNTER_REVERSAL` | The opposing move succeeds | The counter-move is strong enough and/or retraces enough of the initial move to qualify as a reversal. |
| `ACCELERATION_THEN_CONSOLIDATION` | A burst is followed by a bounded pause | The session contains acceleration and later bridge/late consolidation. |
| `LATE_BREAKOUT` | A late move breaks out of the prior band | The bridge anchor contains consolidation and the late anchor breaks out with follow-through. This candidate exists in the classifier but did not occur in the latest sample. |
| `CHOPPY_NO_CLEAR_LEG` | No clear directional leg dominates | The initial period is not a clear impulse/reversal and several later anchors remain flat, consolidated, or mixed. |
| `MIXED` | The evidence does not fit a cleaner scenario | This is the fallback when no more specific candidate applies. |

The latest run produced five of these scenario labels. The two other possible candidates were present in the code but had zero sessions in that sample.

### 6. Confidence and evidence preservation

Each anchor receives a confidence level:

- `HIGH`: a clear construct label with no more than two additional flags
- `PARTIAL`: a label exists, but the evidence is mixed or has multiple flags
- `NONE`: no usable data

The JSON keeps the evidence needed to audit the label. The compact report keeps the important classification fields; `--include-details` adds the full anchor objects and raw bars.

### 7. Coverage validation

The scanner checks that a session has the expected number of bars and that timestamps are contiguous and unique. Incomplete or malformed sessions are excluded and listed with a reason.

For the latest run:

- 1-minute: 17 valid sessions, 3 excluded
- 15-second: 17 valid sessions, 3 excluded
- Paired dates: 17

This prevents an incomplete day from being silently treated as a normal no-signal day.

### 8. JSON and Markdown reports

The scanner can write:

- Compact JSON for machine processing
- Full-detail JSON with raw bars and full anchor objects
- Markdown for human reading

Recommended commands:

```text
python event_0950_1020_shape_scanner.py --all-dates --resolution both --json --markdown
python event_0950_1020_shape_scanner.py --date 2026-08-10 --resolution both --json --markdown
python event_0950_1020_shape_scanner.py --date 2026-08-10 --resolution both --json --markdown --include-details
```

The compact JSON is the better live-read format. Markdown is useful as an archive and summary.

## Does it report length and location?

### Length: yes, with an important distinction

For every anchor it reports:

- `anchor_duration_bars`
- `anchor_duration_min`

For several construct types it also reports the actual detected supporting span:

- `detected_start_utc`
- `detected_end_utc`
- `duration_bars`
- `duration_min`

The distinction matters. A five-minute anchor can contain a three-bar consolidation. The tool reports both the five-minute search window and the three-bar detected consolidation, rather than pretending the whole anchor was one event.

For labels that do not have a specific detected sub-span, the detected duration is `null`; the anchor duration is still reported.

### Location: yes, at UTC timestamp level

The full/detail output includes:

- Anchor start and end timestamps
- Detected start and end timestamps where available
- Raw bar timestamps when `--include-details` is used
- High/low/open/close values for the raw bars

The compact report intentionally omits the raw bars to keep the artifact smaller, but it retains the detected timestamps and duration fields.

## Does it report how much above average volume an item is?

### Not at item level yet

The scanner currently calculates volume at the **window level**, not for each individual detected construct:

- Average bar volume before the core window: `09:45–09:50`
- Average bar volume during the core: `09:50–10:20`
- Average bar volume after the core: `09:20–10:25`
- Core volume divided by pre-core average volume
- Post-core volume divided by pre-core average volume

The latest aggregate results were:

- Average core/pre-core ratio: `1.13`
- Average post-core/pre-core ratio: `1.14`
- Maximum core/pre-core ratio: `2.56`
- Maximum post-core/pre-core ratio: `4.16`

Those are aggregate statistics across sessions. They do **not** mean that every detected impulse, rejection, or consolidation was 1.13× or 2.56× its local average volume.

The current output does not yet provide, for each detected item:

- Item start and end
- Item total volume
- Item average bar volume
- Item volume divided by a trailing local baseline
- Item volume percentile
- Item volume z-score or spike score

The thresholds object contains `volume_spike_ratio: 1.3`, but the current classifier does not use that value to label individual constructs. That is a real gap if the user wants volume-strength ranking for each discovered item.

## What the current report can and cannot answer

### It can answer

- What shape the fixed 09:50–10:20 window contained
- Which construct appeared in each anchor
- How long the anchor and detected supporting span were
- Where the detected span occurred in UTC
- Whether the movement was UP, DOWN, or FLAT
- How 1-minute and 15-second classifications compared
- Whether the session had enough complete bar coverage
- Aggregate volume differences between pre-core, core, and post-core periods

### It cannot currently answer

- Whether an item was above its own local average volume
- Whether volume confirmed a specific impulse, rejection, or breakout
- A predictive probability that the next move will continue or reverse
- A trade entry, stop, target, or risk recommendation
- Arbitrary event discovery anywhere outside the fixed core window
- A full-day event inventory from one run

Those are feature additions or a separate predictive/volume module, not things that should be inferred from the current labels.

## How hard is it to adapt to another part of the trading day?

### Another similar 30-minute window

This is the easiest case. The same six-anchor logic can probably be reused after changing:

1. The SQL fetch bounds
2. The core/context window constants
3. The six anchor start/end times
4. The window references in documentation and CLI descriptions

However, this current script is not fully parameterized. The database path, output directory, instrument, resolution tables, and default output naming are hard-coded. A new window is therefore a controlled copy/adaptation, not a one-flag switch.

For a single new window, adapting or copying this version is probably easier than rebuilding from scratch, provided the new window has the same kind of six-part shape question.

### A different kind of event

If the new event is not a six-anchor movement path—for example, a single resistance tag, a liquidity sweep, a volume spike, or a multi-stage opening event—this script should not be forced into that role. A new scanner or a more general specification-driven engine would be cleaner.

### The entire trading day

A full-day scan is better handled by a new parameterized engine or a wrapper that runs multiple time-window modules. This version has fixed anchors and a scenario grammar designed for 09:50–10:20 UTC. Extending it to the whole day would eventually require a larger redesign:

- Parameterized windows
- Parameterized anchors
- Resolution-specific threshold configuration
- A common event schema
- Per-event volume baselines
- A common output/reporting contract

### Recommendation

Do **not** rebuild the current version yet. It is the first verified v1 and has useful tested behavior. Preserve it, document it, and later build a parameterized v2 that reuses the database-loading, validity-checking, aggregation, and reporting ideas. That avoids losing the current work while making future windows genuinely reusable.

## Current verified baseline

The latest run completed successfully with:

- 17 paired sessions
- 17 valid 1-minute sessions
- 17 valid 15-second sessions
- 3 excluded sessions per resolution
- 47.1% primary scenario agreement
- 7 focused scanner tests passing
- Full repository test suite passing

Generated artifacts:

- `findings/shape_0950_1020_both_all.json`
- `findings/shape_0950_1020_both_all.md`
- `findings/shape_0950_1020_both_2026-08-10.json`
- `findings/shape_0950_1020_both_2026-08-10.md`

## Bottom line

This is a useful first **shape-measurement and comparison tool**, not yet a general event-discovery or trade-decision engine. It gives strong length/location detail for its fixed anchors, but its current volume output is aggregate window-level context rather than per-item volume strength. For another similar time window, adapt/copy this version. For arbitrary events or the full trading day, build a parameterized v2 rather than stretching this v1 beyond its contract.

*The raccoon has documented the shiny scanner without stealing its thresholds, raw bars, or future decisions. The report is a map of what the tool currently does—not a promise that every future window will behave the same way.*
