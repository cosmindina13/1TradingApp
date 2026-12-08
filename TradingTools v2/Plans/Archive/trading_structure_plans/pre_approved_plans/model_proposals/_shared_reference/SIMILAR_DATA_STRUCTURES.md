# Similar Data Structures — Read-One-Representative List

> **Purpose:** Models should NOT read every file in these groups. Read ONE representative, note the pattern, move on. All members share the same schema/structure.

## 1. Trading Day Reports (MD) — 5 files, 2 templates
| File | Pattern |
|---|---|
| `testing_trading-11_24/2026-11-24_NQ_EU.md` | **READ THIS ONE** — canonical EU session report |
| `testing_trading-11_24/2026-11-24_NQ_0900-1000.md` | Same structure, sub-window |
| `testing_trading-11_25/2026-11-25_NQ_EU.md` | Same structure, different day |
| `testing_trading-11_25/2026-11-25_NQ_0800-0900.md` | Same structure, sub-window |
| `testing_trading-11_25/2026-11-25_NQ_0900-1000.md` | Same structure, sub-window |

**Shared anatomy:** header block (market/mode/template) → inherited doctrines table → local events table → predictions (time/window/status/prediction/rationale/key levels/scenario/risk/outcome) → trades table → summary → lessons.

## 2. Session Templates (MD) — 3 files, all near-identical
| File | Note |
|---|---|
| `testing_trading-11_25/template_11_25_session.md` | **READ THIS ONE** |
| `testing_trading-11_25/template_NQ_EU_session.md` | Byte-identical to 08-10 copy (md5 dc7778c7) |
| `testing_trading-11_25/template_NQ_EU_patterns.md` | Byte-identical to 08-10 copy (md5 d659ac7f) |

## 3. Feedback Reports (MD) — 11 files, old-model format
| File | Note |
|---|---|
| `Feedback/2026-07-27_Session_Live.md` | **READ THIS ONE** — canonical old-model feedback |
| `Feedback/2026-07-28_NQ_Session1.md` | Same structure |
| `Feedback/2026-08-03_NQ_EU.md` | Same structure |
| `Feedback/2026-08-07_NQ_Session1.md` | Same structure |
| Remaining 7 | Same format, different dates |

**Shared anatomy:** session header → market read → trade-by-trade with entry/exit rationale → lessons/feedback → next-session notes.

## 4. NinjaTrader Grid CSVs — 12 files, 1 header schema
| Group | Count | Note |
|---|---|---|
| `Old TradingSessons/` | 6 CSV | **READ ONE** — all share 23-column header |
| `testing_trading-11_24/` | 3 CSV | Same header |
| `testing_trading-11_25/` | 6 CSV | Same header |

**Shared header:** `Trade number, Instrument, Account, Strategy, Market pos., Qty, Entry price, Exit price, Entry time, Exit time, Entry name, Exit name, Profit, Cum. net profit, Commission, Clearing Fee, Exchange Fee, IP Fee, NFA Fee, MAE, MFE, ETD, Bars`

## 5. Findings JSON — 54 files, 2 schemas
| Schema | Count | Note |
|---|---|---|
| `event_data` + `phase` pair | ~45 files (22 pairs + 1) | **READ ONE PAIR** (e.g. `2026-07-30_event_data.json` + `2026-07-30_phase.json`) |
| Variant without `note` field | ~8 files | Same structure minus one field |

**Shared anatomy (event_data):** date, has_data, baseline, abs_peak_high, abs_peak_time, phase, total_bars, event1{start/end/index/length/direction/peak/trough/volume}, event2 (nullable), note, avg/max volume, ratio.

## 6. Section Window Directories — 6 dirs, 1 internal structure
| Directory | Files (non-pyc) | Note |
|---|---|---|
| `07-09am_open/` | 74 | **READ THIS ONE** — canonical section layout |
| `09-10am_open/` | 61 | Same internal structure |
| `10-11am_open/` | 129 | Same structure, more data |
| `11-12am_open/` | 58 | Same structure |
| `12-1pm_open/` | 29 | Same structure, minimal |
| `1-230pm_open/` | 142 | Same structure, most data |

**Shared internal layout:** `run_section.py` · `section.meta.json` · `pipelines/` · `renderers/` · `render_parts/` · `chart/` · `findings/` · `tools/` · `docs/` · `tests/`

## 7. Rule Book / Reference Docs — 6 root MD files, each unique
| File | Lines | Note |
|---|---|---|
| `TradingRuleBook.md` | 1079 | **READ** — the master rules |
| `TradingRuleBook-index.md` | 169 | Index/table of contents |
| `trading-reference.md` | 183 | 65% duplicate of rulebook |
| `trade-analysis.md` | 357 | Field definitions |
| `Daily_Events_UTC.md` | 212 | Event time table + ASCII map |
| `OBV_MFI_RuleBook.md` | 80 | OBV/MFI indicator rules |

**No shortcut here** — each has unique content. But `trading-reference.md` is 65% duplicate of `TradingRuleBook.md`; read the rulebook and skim the reference only for the unique 35%.

## 8. Scripts Directory Top-Level — 1 structure, many files
| Path | Note |
|---|---|
| `scripts/shared/` (41 files) | **READ INDEX** — shared utilities |
| `scripts/shared_features/` (77 files) | Feature extractors |
| `scripts/charttools/` (76 files) | Chart rendering |
| `scripts/core/` | Core utilities |
| `scripts/query-ai-scripts/` (5 files) | AI query scripts |

**No need to read individual files** — read the directory listing and `README.md` if present.