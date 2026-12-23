# 🦝 Pre-London Event Quick Checklist

> **Read this first.** When something is happening, check these 3 things in 30 seconds.
> If all 3 fire → event is live. Go to the main event file for details.

---

## The 3 Components

### 1. Resistance Signal at the Peak

| Check | Threshold | What to look for |
|---|---|---|
| **Body %** | ≤ 40% of bar range | Small real body = indecision at the high |
| **Wick up** | ≥ 4 ticks above body | Price tried to go higher and got rejected |
| **Volume** | ≥ 1.3× trailing 5-min avg | conviction divergence — high vol at the top |
| **Zone** | 07:17–07:19 UTC | Look for 2+ rejection hits OR momentum bars |

**Momentum bars** (bonus signal): vol ≥ 1.3× AND range ≥ 20 ticks. These are trending bars that bookend the resistance zone — they show the move is stalling, not reversing.

**Baseline (Aug 10):** 07:18:30 — body 4%, wick 19t, vol 2.00×. Zone 07:17:15→07:18:45, 8 significant bars.

---

### 2. Average Buildup Length

| Metric | Baseline (Aug 10) | 14-Day Avg |
|---|---|---|
| **Duration** | 28 min (06:50→07:18) | **37.8 min** (median 44) |
| **Ticks gained** | +236 | ≥ 40 ticks (86% of days) |
| **Avg vol/bar** | 3,088 | < 4,000 (quiet drift) |
| **Avg range/bar** | ~30 ticks | — |

**Quick check:** If the drift started at 06:50 and it's now 07:20+, the peak should be forming. If the drift is < 40 ticks, the buildup isn't strong enough to matter.

---

### 3. Sell-Off

| Metric | Baseline (Aug 10) | Threshold |
|---|---|---|
| **Sell bar range** | 117 ticks | ≥ 1.5× buildup avg range |
| **Sell bar vol** | 2.17× buildup avg | ≥ 1.5× |
| **% of buildup erased at sell** | 55.2% | — |
| **Total % erased by trough** | 97.4% | ≥ 80% = full trap |
| **Recovery by 07:30** | ~0% | ≤ 20% = no recovery |

**Quick check:** If the sell bar erases ≥ 80% of the buildup AND there's no recovery by 07:30 → the trap is confirmed.

---

## At-a-Glance Status

```
DATE: ___________
PHASE: [ ] BUILDUP  [ ] RESISTANCE  [ ] SELL  [ ] TROUGH  [ ] RECOVERY
CONF: [ ] LOW  [ ] PARTIAL  [ ] HIGH

RESISTANCE SIGNAL: [ ] YES  [ ] NO
  body%: ___  wick: ___t  vol: ___x  zone: ___→___

BUILDUP: ___min  ___ticks  avgvol: ___  range: ___t/bar

SELL: ___ UTC  range: ___t  vol: ___x  erased: ___% of buildup

TROUGH: ___ UTC  erased: ___% total  recovery by 07:30: ___t
```

---

## When to Use This vs the Main File

| You are… | Read |
|---|---|
| Watching pre-market, something feels off | **This file** — 3 checks, 30 seconds |
| Resistance signal fired, want to know what happened next | **Event file** (e.g. `2026-08-10_NQ_EU_pre-london_patterns.md`) |
| Need the full field schema for logging a new event | **Event file** — copy the template, fill it in |
| Want to know how the scanner works | `pre_london_scanner_v4.py` |

---

*Last updated: 2026-09-06 · Scanner: pre_london_scanner_v4.py · Baseline: 2026-08-10*