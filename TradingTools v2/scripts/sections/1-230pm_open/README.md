# 1-230pm_open

Section entrypoint: `run_section.py` — the ONLY root entrypoint for this
section. Everything else lives in a subdirectory and is called from it.

## Window

| property | value |
|----------|-------|
| clock (UTC) | 13:00 – 14:30 |
| bars per date | 90 |
| expected payload bars | 90 |
| stage table | `STAGES` in `run_section.py` (6 keys) |

The window is half-open: `[13:00, 14:30)`. A chart axis therefore carries
90 bars; a session that returns 89 is short, not "one minute of noise".

## Layout

| path | role |
|------|------|
| `run_section.py` | entrypoint; `--check` validates the section's evidence |
| `pipelines/` | stage implementations, imported by `run_section.py` |
| `chart/` | `build_1230_chart.py` — the payload emitter |
| `chart/1230_chart_payload.json` | emitted payload, schema `miniend.chart_payload/1`, 10 keys, ~24 KB |
| `findings/` | evidence JSON written by the stages |
| `reports/` | generated output only — never an input |

## Chart payload

`chart/build_1230_chart.py` writes `chart/1230_chart_payload.json`. It is one
of the two **reference** emitters in this toolkit; the 10-11am and 11-12am
emitters were built by reading it. `SPIKE_X` comes from
`shared/spike_builder.py` — the section does not carry its own threshold.

## Running it

```bash
cd TradingTools v2/scripts
E:/1TradingApp/.venv/Scripts/python.exe 1-230pm_open/run_section.py --check
E:/1TradingApp/.venv/Scripts/python.exe 1-230pm_open/chart/build_1230_chart.py
```

## Known gaps

| gap | status |
|-----|--------|
| `docs/FEATURE_MATRIX.md` | **missing** — required by `docs/SECTION_TEMPLATE.md` §3 |
| stages | 1 declared, the fewest of the six windows; whether that is deliberate or unfinished is unrecorded |
| `findings/` | 17 files, all from the single stage |
| trailing 1.3× mask | the legacy default is recorded in `charttools/sections/registry.json` as `legacy_default_spike_x` and is **not** inherited; D15 specifies cross-day 2.0× where a cross-day baseline exists |

`tools/section_meta.py --check` reports this section as **not promoted** until
`docs/FEATURE_MATRIX.md` exists. Writing a README alone does not promote it.

## migrate stage

The `migrate` stage runs `<section>/pipelines/migrate_*_findings.py` (`1-230pm_open/pipelines/migrate_1230_findings.py`) and writes `section_findings` rows (`event_data`) for 21 dates. `--check` asserts 21 distinct `session_date`.
