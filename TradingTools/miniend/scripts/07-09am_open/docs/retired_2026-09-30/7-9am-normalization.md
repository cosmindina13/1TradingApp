> ⚠️ **HISTORICAL — SUPERSEDED 2026-09-30. NOT PRODUCTION.**
> Everything below documents tooling that was **retired**, not the section's
> current pipeline. The scripts it names no longer exist, and its commands
> **will not run**. Do not follow it. For the live pipeline read
> `../README.md`; for the live tool inventory read `../INVENTORY.md`.
> Kept only as the record of *why* the early-London module was retired.

# 7–9am Normalization Record

**Contract:** `miniend.result/1.0`  
**Adapter:** `07-09am_open/early_london_adapter.py`  
**Source:** `07-09am_open/findings/early_london_all.json`

## Purpose

Normalize descriptive 7–9am scanner results without rewriting source findings. The adapter creates a separate normalized artifact and retains source-specific fields under `legacy`.

## Mapping

| Source field | Normalized location | Rule |
|---|---|---|
| `date` | `session_date` | Preserve YYYY-MM-DD UTC session date |
| `status` | `coverage.status` fallback | Core window coverage is preferred |
| `resolution` | `resolution` | Preserve explicit source resolution |
| `windows.*.net_points` | `measurements.*.net_points` | Points retained; no tick conversion |
| `windows.*.range_points` | `measurements.*.range_points` | Points retained |
| `windows.*.path_points` | `measurements.*.path_points` | Points retained |
| `windows.*.efficiency` | `measurements.*.efficiency` | Numeric ratio retained |
| `windows.*.volume_total` | `measurements.*.volume_total` | Numeric volume retained |
| `windows.*.volume_average` | `measurements.*.volume_average` | Numeric volume retained |
| `windows.*.baseline_volume_ratio` | `measurements.*.baseline_volume_ratio` | Numeric ratio retained |
| `features` | `features` | Descriptive evidence only |
| `labels` | `labels` | Descriptive labels only |
| `warnings` | `warnings` | Structured source warnings retained |
| Source module/database | `source` | Adapter provenance |

## Aggregate mapping

The aggregate source contains a `sessions` list. The adapter maps each session through the same session normalizer and stores the normalized session envelopes under:

```text
comparisons.sessions
```

The aggregate envelope itself uses:

```text
result_type = aggregate
aggregation_period = all_available
session_date = null
coverage.status = NOT_APPLICABLE
```

## Compatibility rules

- Source JSON is read-only.
- The adapter writes a separate output file.
- Frozen scanner files and source findings are not renamed in place.
- Original schema identity is retained under `legacy`.
- `generated_at_utc = null` means the source did not provide a verified generation timestamp; the adapter does not invent one.
- Event labels remain descriptive and do not imply prediction or trading instructions.

## Verification

Focused adapter tests prove:

- a session result validates against `contract_validator.py`;
- an aggregate result validates;
- the real `early_london_all_normalized.json` validates;
- source session dates are preserved in aggregate output.

Regenerate and validate with:

```bash
E:/1TradingApp/.venv/Scripts/python.exe 07-09am_open/early_london_adapter.py 07-09am_open/findings/early_london_all.json --output 07-09am_open/findings/early_london_all_normalized.json
E:/1TradingApp/.venv/Scripts/python.exe contract_validator.py 07-09am_open/findings/early_london_all_normalized.json
```

## Known limitation

The adapter normalizes existing output; it does not yet consume `market_features_30m` directly. Future event analyzers should query the 30-minute feature layer for global volume evidence and raw bars only where exact event anchors or microstructure require them.
