# Leg / Segment Measurement Schema — v1

**Status:** ACTIVE · **Enforced from 2026-11-18** · **Owner:** `shared/`
**Scope:** every tool that segments bars into legs/runs/segments and returns a list of dicts.

---

## Why this exists

Four leg engines grew independently (`zigzag`, `structure.detect_legs`,
`smc_events.build_legs`, `pivot_separation`). Each invented its own field names
for the same measurements — `pts` vs `net_pts`, `bars` vs `duration_min`, no
ticks at all in one engine. A caller that switched engines had to know which
vocabulary to expect. This schema is the **one field set** every engine returns,
so any consumer works against any engine.

**Rule:** if you emit a leg/segment dict, it MUST carry the **core fields**
below. Engine-specific extras are allowed **only** under the `extra` namespace
(engine name → dict), never as top-level keys.

---

## Core fields (every leg dict, every engine)

| Field | Type | Unit | Meaning |
|---|---|---|---|
| `start_idx` | int | bar index | index of the first bar in the leg |
| `end_idx` | int | bar index | index of the last bar in the leg |
| `start_time` | datetime | UTC | bucket of the first bar |
| `end_time` | datetime | UTC | bucket of the last bar |
| `start_hm` | str | `HH:MM` | `start_time` formatted, never localized |
| `end_hm` | str | `HH:MM` | `end_time` formatted |
| `direction` | str | `UP`/`DOWN` | sign of the move |
| `start_price` | float | points | open/extreme at `start_idx` |
| `end_price` | float | points | close/extreme at `end_idx` |
| `net_pts` | float | points | `abs(end_price - start_price)` — **canonical name** |
| `net_ticks` | float | ticks | `round(net_pts / TICK, 1)` |
| `range_pts` | float | points | `max(high) - min(low)` across the leg's bars |
| `range_ticks` | float | ticks | `round(range_pts / TICK, 1)` |
| `bars` | int | bars | `end_idx - start_idx + 1` |
| `duration_min` | int | minutes | `(end_time - start_time)` in minutes (fallback: `bars`) |

### Naming rules (the part that was inconsistent)
- **`net_pts`** is the ONLY name for displacement. `pts`, `net_pts`, `move_pts` are aliases that must NOT appear in a leg dict. (Legacy `pts` in `smc_events` → rename to `net_pts`; `move_pts` in consumption/spike_builder is a different object — an *event*, not a leg — and keeps its name.)
- **Both points AND ticks** always present. No engine emits points without ticks or vice versa.
- **`duration_min`** always present (wall-clock), even when `bars` is the primary measure. A caller can pick; neither is "the" duration.
- **`range_pts`/`range_ticks`** always present. `pct_of_window_range` (smc-only) moves to `extra`.

---

## Engine-specific extras (allowed, namespaced)

Engines keep their unique fields under `extra[<engine>]` so the core stays clean:

```python
{
    **core_fields,
    "extra": {
        "smc_events":  {"pct_of_window_range": 39.6, "structure": "BOX", "named": True},
        "structure":   {"qualifies": True, "zone": "EARLY_LEG"},
        "zigzag":      {"zone": "OTHER", "pause": False, "retrace_pts": 3.5},
    },
}
```

**Nothing outside `extra` may be engine-specific.** If two engines both compute
a field, it belongs in core (e.g. `net_ticks` is core because both need it).

---

## Migration (engines → core)

| Engine | Today | Change to conform |
|---|---|---|
| `smc_events.build_legs` | `pts`, no ticks, no `duration_min`, no `range_pts` | rename `pts`→`net_pts`, add `net_ticks`/`duration_min`/`range_pts`/`range_ticks`; move `pct_of_window_range` to `extra` |
| `structure.detect_legs` | `net_pts`/`net_ticks`/`range_pts`/`range_ticks`/`qualifies`/`duration_min` — **already conforms** | move `qualifies` to `extra["structure"]` |
| `event_zigzag.detect_zigzag` | `net_pts`/`net_ticks`/`range_pts`/`range_ticks`/`duration_min`/`zone`/`retrace_pts`/`pause` — **already conforms** | move `zone`/`retrace_pts`/`pause` to `extra["zigzag"]` |
| `pivot_separation` | **RETIRED** | — |

---

## Enforcement

1. **`shared/tests/test_leg_schema.py`** — asserts every engine's output carries
   the 15 core fields with the right types. New engines must pass it.
2. **CI / `run_section.py --check`** — the schema test runs with the suite; a
   leg dict missing a core field fails the build.
3. **Doc** — this file is the contract. `shared/` owns it; sections import from it.

---

## What this does NOT standardize (deliberate)

- **The algorithm** (pivots vs runs vs zigzag) — that's the whole point of
  having separate engines; they answer different questions (see the leg-engine
  audit: 0% boundary overlap between smc_events and structure).
- **Thresholds** (`LegConfig`, `ZigzagConfig`, `box_pct`) — caller-owned per
  `SECTION_BLUEPRINT.md`. This schema is the OUTPUT shape, not the config.
- **Event dicts** (consumption `move_pts`, spike_builder `move_pts`) — different
  object (an event, not a leg), different schema. Not covered here.