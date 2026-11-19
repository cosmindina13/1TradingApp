# window_registry — 07-09am

Population: the six section windows tiled 07:00-14:30 UTC, half-open.

## A · Windows — the 6-section catalog

| section | nominal window | bar_count | bars_per_date | chart |
|---|---|---|---|---|
| `07-09am_open` | 07:00-09:00 | 120 | 120 | legacy_plotly |
| `09-10am_open` | 09:00-10:00 | 60 | 60 | legacy_plotly |
| `10-11am_open` | 10:00-11:00 | 60 | 60 | payload_emitter |
| `11-12am_open` | 11:00-12:00 | 60 | 60 | payload_emitter |
| `12-1pm_open` | 12:00-13:00 | 60 | 60 | payload_emitter |
| `1-230pm_open` | 13:00-14:30 | 90 | 90 | payload_emitter |

```sql
CREATE OR REPLACE VIEW window_registry AS
SELECT * FROM (VALUES
    ('07-09am_open', 420, 540, 120, true),
    ('09-10am_open', 540, 600, 60, true),
    ('10-11am_open', 600, 660, 60, true),
    ('11-12am_open', 660, 720, 60, true),
    ('12-1pm_open', 720, 780, 60, true),
    ('1-230pm_open', 780, 870, 90, true)
) AS t(window_id, start_min_utc, end_min_utc, bar_count, half_open);
```

## B · This section's buffered window

registry says 07:00-09:00 (nominal); PLAN §8.1 applies ±15 min so this section measures **06:45-09:15** (150 min).

| item | value |
|---|---|
| nominal window | 07:00-09:00 |
| buffer | ±15 min |
| buffered window | 06:45-09:15 |
| expected bars | 150 |

## C · Data quality — `--check`

| check | exit | message |
|---|---|---|
| `python -m shared.window_registry --check` | 0 | WINDOW_REGISTRY OK — 6 windows, 07:00-14:30 contiguous, 450 minutes total |

> The registry value is the *nominal* window; the 06:45/09:15 buffer is applied at render time and is not stored there, so a reader comparing the two is comparing nominal vs measured, not a contradiction.
