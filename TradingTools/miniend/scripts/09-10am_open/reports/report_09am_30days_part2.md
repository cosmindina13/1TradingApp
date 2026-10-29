# 09–10am All-Available-Days — Secondary Analyzers

> Companion report for the three secondary analyzers. Each has its own declared UTC window,
> so its valid denominator is independent of the four primary 09–10am detectors.

## Coverage and valid denominators

Repository module keys are shown so each section maps back to `event_data/normalized/<module>/`.

| Analyzer | Module key | Declared window UTC | Candidate dates | Complete | Missing/partial | Valid denominator |
|---|---|---|---:|---:|---:|---:|
| Sustained legs (09:00–10:00 UTC) | `event_length` | 09:00–10:00 | 0 | 0 | 0 | 0 |
| Phase classifier (08:45–10:00 UTC) | `phase` | 08:45–10:00 | 0 | 0 | 0 | 0 |
| London-open engine (08:45–09:15 UTC) | `london_open` | 08:45–09:15 | 0 | 0 | 0 | 0 |

## Sustained legs — measurement evidence

A leg qualifies at 15+ ticks from the 09:00 baseline with 3+ consecutive bars.

| Phase | Count | Rate |
|---|---:|---:|

- Detected legs: **0** across **0** sessions (n/a per session)
- Leg duration (minutes): n/a
- Peak-to-average volume ratio: n/a
- Leg direction: {}

## Phase classifier — structural evidence

Legs qualify at 20+ ticks net across 3+ same-direction bars; split only on 3 opposite bars.

Primary phase fired (first non-ignored leg class per session)

| Primary phase | Count | Rate |
|---|---:|---:|

| Leg class | Legs | Sessions holding it |
|---|---:|---:|

- Legs detected: **0**
- Leg duration (minutes): n/a
- Leg range (points): n/a
- Sessions where EARLY_LEG/LATE_LEG fired: n/a
- Note: a session may hold several legs of the same class, because the classifier buckets legs by start time rather than by window exclusivity. Class counts above are therefore leg counts, not window counts.

## London-open engine — detection evidence

Engine run at  bars.
A completed London-open event requires a post-09:00 peak PLUS a sell scan that
terminates. Peak is anchored to the 08:45–09:15 opening window; the sell scan
runs to 09:35 so a fade starting after 09:15 is not truncated.

- Sessions with a post-open peak: **0 (n/a)**
- Sessions with a sell bar AND a terminated event: **0 (n/a)**
- Sessions with a fully confirmed event (peak + terminated sell): **0 (n/a)**
- Sessions with no post-open peak: **0**

### Post-open peak timing

| Peak minute (UTC) | Sessions |
|---|---:|

### Measurement averages

- Buildup length (minutes): n/a
- Surge volume ratio vs pre-open: n/a
- First move after 09:00: {}
- Sell-bar range (ticks): n/a
- Sell-bar volume ratio vs trailing: n/a
- Sell as % of buildup: n/a
- Continuation windows per fade: n/a
- Fade end reason: {}

**Interpretation note:** a post-open peak is NOT an event. Every complete session has a highest point after 09:00, so peak detection is structural and only proves the session has data. The event signal is the confirmed fade (peak + terminating sell scan). Read the confirmation rate, not the peak count, as the frequency of the London-open surge-and-fade pattern.

## Interpretation limits

- These analyzers declare different UTC windows, so their denominators are not interchangeable.
- `EARLY_LEG` and `LATE_LEG` are start-time buckets specific to this section's leg window.
- London-open detection thresholds are event-owned and not global. The sell gate uses a trailing baseline (1.5x range AND 2.0x volume) calibrated on 17 complete sessions; it is a working calibration, not a promoted rule.
- `sell_pct_of_buildup` divides a reversal size by a buildup size. It is emitted as null when the buildup is under 14 ticks (near-zero denominator) and clamped to +/-250% above that.
- `event_ended=False` alone is ambiguous; read `end_reason` (`stopped` / `window_exhausted` / `no_sell_bar`).
- Sustained-leg thresholds are event-owned; the leg concept is the reusable part.
- Nothing in this report is a predictive claim.
