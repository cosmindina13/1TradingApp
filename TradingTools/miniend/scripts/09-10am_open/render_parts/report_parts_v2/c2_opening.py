"""Chapter 2 — 09:00 Opening (three resolutions of one event).

Absorbs: p1 §09:00–09:10 opening (shape + resistance/flow), p1 §15-second
normalized surge, p2 §London-open engine.
"""
from __future__ import annotations

import json
from collections import Counter

from .common import numeric_summary, pct, stats


def render(ctx) -> list[str]:
    complete = ctx["complete"]
    records = ctx["records"]
    opening = complete["0900_0910"]

    lines = ["", "## 2. 09:00 Opening", ""]
    lines += ["### 2a. 09:00–09:10 shape", "", "| Pattern | Count | Rate |", "|---|---:|---:|"]
    patterns = Counter(r.get("labels", {}).get("pattern", "UNKNOWN") for r in opening)
    for label, count in patterns.most_common():
        lines.append(f"| `{label}` | {count} | {pct(count, len(opening))} |")

    fh_dirs = Counter(r.get("measurements", {}).get("fh_dir", "UNKNOWN") for r in opening)
    lines += ["", "| First-half direction | Count | Rate |", "|---|---:|---:|"]
    for label, count in fh_dirs.most_common():
        lines.append(f"| `{label}` | {count} | {pct(count, len(opening))} |")

    ratios = [r.get("measurements", {}).get("vol_ratio") for r in opening]
    ratios = [float(x) for x in ratios if isinstance(x, (int, float))]
    lines += ["", f"- SH/FH volume ratio: {json.dumps(numeric_summary(ratios))}",
              "- Interpretation: the stored FH/SH split is descriptive; resistance/flow identity is not promoted to a universal signal."]

    resistance_times = Counter(r.get("features", {}).get("resistance", {}).get("time")
                               for r in opening if r.get("features", {}).get("resistance"))
    flow_times = Counter(r.get("features", {}).get("flow", {}).get("time")
                         for r in opening if r.get("features", {}).get("flow"))
    lines += ["", "### 2b. Resistance and flow timing", "",
              "| Evidence | Time | Count | Rate among complete opening records |",
              "|---|---|---:|---:|"]
    for label, counter in (("Resistance", resistance_times), ("Flow", flow_times)):
        for time, count in sorted(counter.items(), key=lambda kv: str(kv[0])):
            lines.append(f"| {label} | `{time}` | {count} | {pct(count, len(opening))} |")

    # 15-second normalized surge
    norm15 = complete["normalized_15s"]
    all_norm15 = records["normalized_15s"]
    windows = all_norm15[0].get("windows", {}) if all_norm15 else {}
    key = next(iter(windows), None)
    statuses = Counter(r.get("labels", {}).get(f"{key}_status", "MISSING") for r in all_norm15) if key else Counter()
    broke = [r for r in norm15 if (r.get("measurements", {}).get(key) or {}).get("broke_below_baseline")]
    within = [r for r in norm15
              if (r.get("measurements", {}).get(key) or {}).get("drop_pct_of_event") is not None and r not in broke]
    drops = [float(r["measurements"][key]["drop_pct_of_event"]) for r in within
             if r.get("measurements", {}).get(key, {}).get("drop_pct_of_event") is not None]
    ranges = [float(r["measurements"][key]["event_range_ticks"]) for r in norm15
              if r.get("measurements", {}).get(key, {}).get("event_range_ticks") is not None]
    peak_times = [r.get("features", {}).get(key) for r in norm15 if key]

    lines += ["", "### 2c. 15-second normalized surge (08:58–09:15 UTC)", "",
              "Baseline 0% = 08:58 close, peak = 100%. Produced by the reusable normalizer on `bars_15sec`.", "",
              "| Status | Sessions |", "|---|---:|"]
    for label, count in statuses.most_common():
        lines.append(f"| `{label}` | {count} |")
    lines += ["", f"- Event range (ticks): {json.dumps(numeric_summary(ranges))}",
              f"- Sessions that broke below the 08:58 baseline: **{len(broke)}/{len(norm15)}**",
              f"- Within-range drop only: {json.dumps(numeric_summary(drops))}",
              f"- Peak minute distribution: `{dict(Counter(t[:5] for t in peak_times if t))}`",
              "- Note: a drop above 100% of the event range means price moved back past the baseline, so "
              "the within-range average deliberately excludes those sessions."]

    # London-open engine
    london = complete["london_open"]
    with_peak = [r for r in london if r.get("labels", {}).get("london_open_peak_detected")]
    sell_ended = [r for r in london if r.get("labels", {}).get("sell_event_ended")]
    confirmed = [r for r in london if r.get("labels", {}).get("event_confirmed")]
    no_peak = [r for r in london if (r.get("measurements") or {}).get("error")]
    peak_times_l = Counter((r.get("measurements") or {}).get("peak_ts", "??")[:5] for r in with_peak)
    sell_times = Counter(str((r.get("measurements", {}).get("sell") or {}).get("bar_utc", ""))[11:16]
                         for r in sell_ended)
    resolutions = sorted({r.get("resolution", "unknown") for r in london})
    expected_bars = london[0].get("coverage", {}).get("expected_bars") if london else None

    lines += ["", "### 2d. London-open engine (08:45–09:15 UTC)", "",
              f"Engine run at {', '.join(resolutions)} bars"
              + (f" ({expected_bars} bars per session)." if expected_bars else "."),
              "A completed London-open event requires a post-09:00 peak PLUS a sell scan that",
              "terminates. Peak is anchored to the 08:45–09:15 opening window; the sell scan",
              "runs to 09:35 so a fade starting after 09:15 is not truncated.", "",
              f"- Sessions with a post-open peak: **{len(with_peak)} ({pct(len(with_peak), len(london))})**",
              f"- Sessions with a sell bar AND a terminated event: **{len(sell_ended)} ({pct(len(sell_ended), len(london))})**",
              f"- Sessions with a fully confirmed event (peak + terminated sell): **{len(confirmed)} ({pct(len(confirmed), len(london))})**",
              f"- Sessions with no post-open peak: **{len(no_peak)}**",
              "", "| Peak minute (UTC) | Sessions |", "|---|---:|"]
    for minute, count in sorted(peak_times_l.items()):
        lines.append(f"| `{minute}` | {count} |")
    if sell_times:
        lines += ["", "| Sell bar (UTC) | Sessions |", "|---|---:|"]
        for minute, count in sorted(sell_times.items()):
            lines.append(f"| `{minute}` | {count} |")

    buildup = [float(r["measurements"]["buildup_min"]) for r in london
               if isinstance((r.get("measurements") or {}).get("buildup_min"), (int, float))]
    surges = [float(r["measurements"]["surge"]["vol_ratio"]) for r in london
              if isinstance(((r.get("measurements") or {}).get("surge") or {}).get("vol_ratio"), (int, float))]
    first_moves = Counter((r.get("measurements") or {}).get("first_move", "UNKNOWN") for r in london)
    sell_recs = [(r.get("measurements") or {}).get("sell") or {} for r in sell_ended]
    sell_range = [float(s["sell_range_ticks"]) for s in sell_recs if isinstance(s.get("sell_range_ticks"), (int, float))]
    sell_volr = [float(s["sell_vol_ratio"]) for s in sell_recs if isinstance(s.get("sell_vol_ratio"), (int, float))]
    sell_pct = [float(s["sell_pct_of_buildup"]) for s in sell_recs if isinstance(s.get("sell_pct_of_buildup"), (int, float))]
    sell_pct_suppressed = sum(1 for s in sell_recs if s.get("sell_pct_of_buildup") is None)
    end_reasons = Counter(s.get("end_reason", "legacy") for s in
                          [(r.get("measurements") or {}).get("sell") or {} for r in london])
    nwin = [len(s.get("scan_windows") or []) for s in sell_recs]

    lines += ["", "**Measurement averages**", "",
              f"- Buildup length (minutes): {stats(buildup)}",
              f"- Surge volume ratio vs pre-open: {stats(surges)}",
              f"- First move after 09:00: {dict(first_moves)}",
              f"- Sell-bar range (ticks): {stats(sell_range)}",
              f"- Sell-bar volume ratio vs trailing: {stats(sell_volr)}",
              f"- Sell as % of buildup: {stats(sell_pct)}"
              + (f" (suppressed as below-noise on {sell_pct_suppressed} session(s))" if sell_pct_suppressed else ""),
              f"- Continuation windows per fade: {stats([float(n) for n in nwin])}",
              f"- Fade end reason: {dict(end_reasons)}",
              "",
              "**Interpretation note:** a post-open peak is NOT an event. Every complete session has a highest "
              "point after 09:00, so peak detection is structural and only proves the session has data. The event "
              "signal is the confirmed fade (peak + terminating sell scan). Read the confirmation rate, not the "
              "peak count, as the frequency of the London-open surge-and-fade pattern."]
    return lines
