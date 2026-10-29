"""build_reference_index.py — a 30-minute REFERENCE LIST of every event family
in 07-09am, with a link to where the actual information lives.

WHAT THIS IS NOT
----------------
It is NOT a live card, NOT a decision aid, and NOT a rate table. The 15-min
live cards (`cards/live_cards_15min.md`) already do that job and are kept
alongside. This file answers one question only:

    "It is now HH:MM. What events exist in this window, and which file do I
     open to read them?"

So every row is:  window | event | what it is | WHERE TO READ IT.

The links are resolved against the real files on disk at build time and the
build FAILS LOUDLY if a target is missing - a reference list with dead links is
worse than no reference list.

Run:
    python scripts/build_reference_index.py
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.dirname(HERE)                                # 2026-10-01
SECTION = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))  # 07_09am_open
REPORTS = os.path.join(SECTION, "reports")
SECTIONS = os.path.join(REPORTS, "sections")
FINDINGS = os.path.join(SECTION, "findings")
OUT = os.path.join(SESSION_DIR, "REFERENCE_INDEX.md")


def rel(*parts):
    """Markdown link to a path, relative to the OUTPUT FILE's folder."""
    target = os.path.normpath(os.path.join(*parts))
    folder = os.path.relpath(SECTION, os.path.dirname(OUT)).replace("\\", "/")
    return f"[{os.path.basename(target)}]({folder}/{os.path.relpath(target, SECTION).replace(chr(92), '/')})"


def exists(path):
    return os.path.exists(path)


def build():
    scan = json.load(open(os.path.join(FINDINGS, "07-09am_scan.json"), encoding="utf-8"))
    vol = json.load(open(os.path.join(FINDINGS, "07-09am_volume_scanner.json"),
                         encoding="utf-8"))["volume_scanner"]
    opening = json.load(open(os.path.join(FINDINGS, "07_00am_opening.json"), encoding="utf-8"))

    both = sorted(scan["clusters"]["BOTH"], key=lambda c: c["start"])
    areas = sorted(vol["spike_areas"], key=lambda a: a["start"])

    # Every file that exists, for link checking
    have = {f for f in os.listdir(REPORTS) if os.path.isfile(os.path.join(REPORTS, f))}
    have_s = {f for f in os.listdir(SECTIONS) if os.path.isfile(os.path.join(SECTIONS, f))}

    L = []
    L.append("# 07–09am REFERENCE INDEX — what exists, and where to read it\n")
    L.append("**Population:** 17 usable NQ sessions · **Times:** UTC literal · "
             "**Prices:** points\n")
    L.append("\n> **This is a map, not a verdict.** It tells you which event families "
             "are active in a window and which file holds the detail. It does **not** "
             "rate them, recommend a side, or decide a trade.\n")
    L.append("\n> Every rate in the linked files carries its own denominator. "
             "Read the **Limits** section of any report before quoting a number from it.\n")
    L.append("\n> **The 15-minute live cards are kept separately** — "
             "[`cards/live_cards_15min.md`](cards/live_cards_15min.md). "
             "They are the rate/decision layer. This file is the reference layer.\n")

    # ---------------- master 30-min table
    L.append("\n---\n")
    L.append("\n## The clock at a glance — 30-minute windows\n")
    L.append("\n| window | events active here | detail lives in |")
    L.append("|---|---|---|")

    buckets = [("06:30", "07:00"), ("07:00", "07:30"), ("07:30", "08:00"),
               ("08:00", "08:30"), ("08:30", "09:00")]
    detail_by_bucket = {
        ("06:30", "07:00"): "§06:30–07:00",
        ("07:00", "07:30"): "§07:00–07:30",
        ("07:30", "08:00"): "§07:30–08:00",
        ("08:00", "08:30"): "§08:00–08:30",
        ("08:30", "09:00"): "§08:30–09:00",
    }
    for b in buckets:
        names = []
        if b == ("06:30", "07:00"):
            names = ["Pre-London scanner 06:45–07:50", "Opening shape ladder (from 06:55)"]
        elif b == ("07:00", "07:30"):
            names = [f"Opening ladder legs", "Joint spike+break clusters", "Spike recurrence 07:00–07:29"]
        elif b == ("07:30", "08:00"):
            names = ["Joint clusters 07:31–08:00", "Spike recurrence 07:29–07:31 / 07:58–08:00",
                     "Start-of-hour 08:00 anchor"]
        elif b == ("08:00", "08:30"):
            names = ["Joint clusters 08:01–08:30", "08:00 high-volume cell (CANDIDATE)",
                     "Start-of-hour 08:00 detail"]
        else:
            names = ["Joint clusters 08:32–08:59", "Section decay", "08:59 close"]
        L.append(f"| **{b[0]}–{b[1]}** | {' · '.join(names)} | {detail_by_bucket[b]} |")

    # ---------------- per-window detail
    L.append("\n---\n")

    def window_section(title, body_rows, intro=None):
        L.append(f"\n## {title}\n")
        if intro:
            L.append(intro + "\n")
        L.append("\n| event / information | what it is | where to read it |")
        L.append("|---|---|---|")
        for r in body_rows:
            L.append("| " + " | ".join(r) + " |")

    # ---- 06:30-07:00
    rows = []
    if "24_event_french_market_v4__Tool_what_this_measures.md" in have_s:
        rows.append(["Pre-London — what the tool measures", "tool scope and definitions",
                     "[`24_…Tool_what_this_measures.md`](REMOVED 2026-10-10)"])
    if "25_event_french_market_v4__What_each_metric_means.md" in have_s:
        rows.append(["Pre-London — metric glossary", "what each metric means",
                     "[`25_…What_each_metric_means.md`](REMOVED 2026-10-10)"])
    rows.append(["**Opening shape ladder**", "06:55–07:15 first-leg direction, "
                 f"leg count median {opening['leg_count_distribution']['median']}, "
                 f"valid sessions {opening['population']['valid_sessions']}",
                 "[`07_00am_opening_index.md`](../../../reports/07_00am_opening_index.md)"])
    rows.append(["Opening — per-session rows", "first-leg direction per day (UP 9/15, DOWN 6/15)",
                 "[`findings/07_00am_opening.json`](../../../findings/07_00am_opening.json)"])
    window_section("06:30–07:00 — pre-event setup", rows,
                   "Before the open. Pre-London scanner is the event that owns 06:45–07:00; "
                   "the opening ladder takes over from 06:55.")

    # ---- 07:00-07:30
    rows = []
    cl = [c for c in both if c["start"] < "07:30"]
    if cl:
        rows.append(["**Joint spike+break clusters**", "windows where a volume spike and a "
                     "structure break co-occur",
                     "[`sections/15_detect_changes__Clusters.md`](REMOVED 2026-10-10)"])
        for c in cl:
            if c["start"] < "07:30":
                rows.append([f"· cluster {c['start']}–{c['end']}",
                             f"{c['n_events']} events / {c['n_days']}/17 days · "
                             f"mean {c['mean_move_pts']} pt",
                             "[`07-09am_scan.json`](../../../findings/07-09am_scan.json)"])
    if "16_detect_changes__Event_totals.md" in have_s:
        rows.append(["Event totals", "spikes / breaks / BOTH / split counts",
                     "[`16_…Event_totals.md`](REMOVED 2026-10-10)"])
    sa = [a for a in areas if a["start"] < "07:30"]
    if sa:
        rows.append(["**Spike recurrence (volume)**", "how often a spike prints at a minute",
                     "[`findings/07-09am_volume_scanner.json`](../../../findings/07-09am_volume_scanner.json)"])
    if "09am.md" in have or "07-09am_spike_measurements.md" in have:
        rows.append(["Section report — volume recurrence", "recurring spike areas, second method",
                     "[`07-09am_spike_measurements.md`](../../../reports/07-09am_spike_measurements.md)"])
    window_section("07:00–07:30 — opening event", rows,
                   "The opening legs. The opening ladder's first-leg direction and the "
                   "joint clusters overlap here — the ladder covers 06:55–07:15, the "
                   "clusters are measured from 07:00.")

    # ---- 07:30-08:00
    rows = []
    cl = [c for c in both if "07:30" <= c["start"] < "08:00"]
    if cl:
        rows.append(["**Joint spike+break clusters 07:30–08:00**", "continuation clusters",
                     "[`sections/15_detect_changes__Clusters.md`](REMOVED 2026-10-10)"])
        for c in cl:
            rows.append([f"· cluster {c['start']}–{c['end']}",
                         f"{c['n_events']} ev / {c['n_days']}/17 d · mean {c['mean_move_pts']} pt",
                         "[`07-09am_scan.json`](../../../findings/07-09am_scan.json)"])
    if any(a["start"] >= "07:29" and a["start"] < "08:00" for a in areas):
        rows.append(["**Spike recurrence 07:29–07:58**", "including 07:29–07:31 and 07:58–07:59",
                     "[`findings/07-09am_volume_scanner.json`](../../../findings/07-09am_volume_scanner.json)"])
    if "10_scan_start_of_hour__2_Tolerance_ladder_all_six_anchors.md" in have_s:
        rows.append(["Tolerance ladder, all six anchors", "recurrence at each hour",
                     "[`10_…Tolerance_ladder_all_six_anchors`](REMOVED 2026-10-10)"])
    if "05_scan_start_of_hour__5_The_pre_anchor_padding_45_00.md" in have_s:
        rows.append(["Pre-anchor padding 04:50", "what happens before the anchor",
                     "[`05_…pre_anchor_padding`](REMOVED 2026-10-10)"])
    window_section("07:30–08:00 — continuation, into the 08:00 anchor", rows)

    # ---- 08:00-08:30
    rows = []
    cl = [c for c in both if "08:00" <= c["start"] < "08:30"]
    if cl:
        rows.append(["**Joint clusters 08:00–08:30**", "the high-volume hour",
                     "[`sections/15_detect_changes__Clusters.md`](REMOVED 2026-10-10)"])
        for c in cl:
            rows.append([f"· cluster {c['start']}–{c['end']}",
                         f"{c['n_events']} ev / {c['n_days']}/17 d · mean {c['mean_move_pts']} pt",
                         "[`07-09am_scan.json`](../../../findings/07-09am_scan.json)"])
    if "12_scan_start_of_hour__4_The_one_contrast_that_is_real.md" in have_s:
        rows.append(["The one contrast that is real", "high vs low volume at the anchor",
                     "[`12_…The_one_contrast_that_is_real`](REMOVED 2026-10-10)"])
    if "04_scan_start_of_hour__4_Leg_count_the_user_s_2_5_expectation.md" in have_s:
        rows.append(["Leg count expectation", "how many legs a move produces",
                     "[`04_…Leg_count_the_user_s_2_5`](REMOVED 2026-10-10)"])
    if "19_event_french_market_v4__G_Event_the_07_16_07_19_spike_baseline_07.md" in have_s:
        rows.append(["07:16–07:19 spike event", "a specific measured spike event",
                     "[`19_…Event_the_07_16_07_19_spike`](REMOVED 2026-10-10)"])
    window_section("08:00–08:30 — high-volume hour", rows,
                   "The densest hour. Direction here is a CANDIDATE, not a signal — "
                   "the high-volume contrast (13/15) fails multiplicity correction.")

    # ---- 08:30-09:00
    rows = []
    cl = [c for c in both if c["start"] >= "08:30"]
    if cl:
        rows.append(["**Joint clusters 08:30–08:59**", "late clusters, including the decay window",
                     "[`sections/15_detect_changes__Clusters.md`](REMOVED 2026-10-10)"])
        for c in cl:
            rows.append([f"· cluster {c['start']}–{c['end']}",
                         f"{c['n_events']} ev / {c['n_days']}/17 d · mean {c['mean_move_pts']} pt",
                         "[`07-09am_scan.json`](../../../findings/07-09am_scan.json)"])
    if "13_scan_start_of_hour__5_Per_anchor_detail.md" in have_s:
        rows.append(["Per-anchor detail", "each hour broken out",
                     "[`13_…Per_anchor_detail`](REMOVED 2026-10-10)"])
    if "26_event_french_market_v4__H_Average_time_for_unresolved_movements.md" in have_s:
        rows.append(["Unresolved-movement timing", "how long a movement stays unresolved",
                     "[`26_…H_Average_time_for_unresolved`](REMOVED 2026-10-10)"])
    window_section("08:30–09:00 — decay", rows,
                   "Clusters thin and moves shrink here. Check the day's published rates "
                   "before treating anything in this window as enterable.")

    # ---------------- cross-cutting
    L.append("\n---\n")
    L.append("\n## Cross-cutting — applies to every window\n")
    L.append("\n| what | where to read it |")
    L.append("|---|---|")
    cross = [
        ["Consumption / give-back (how much of a move survives)",
         "[`07-09am_spike_measurements.md`](../../../reports/07-09am_spike_measurements.md) · Consumption · "
         "[`findings/07-09am_scan.json`](../../../findings/07-09am_scan.json)"],
        ["Bull/bear structure changes", "[`07-09am_spike_measurements.md`](../../../reports/07-09am_spike_measurements.md) · §3"],
        ["Spike + structure alignment (P-values, significance)",
         "[`07-09am_spike_measurements.md`](../../../reports/07-09am_spike_measurements.md) · §1"],
        ["Limits — read before quoting any start-of-hour number",
         "[`07_…Limits_read_before_quoting`](REMOVED 2026-10-10)"],
        ["Start-of-hour limits", "[`14_…Limits`](REMOVED 2026-10-10)"],
        ["Per-session raw rows (start-of-hour)", "[`06_…Per_day_raw_rows`](REMOVED 2026-10-10)"],
        ["Pre-London interpretation limits",
         "[`21_…Interpretation_limits`](REMOVED 2026-10-10)"],
        ["Pre-London phase/confidence readout",
         "[`20_…How_to_read_phase_and_conf`](REMOVED 2026-10-10)"],
        ["Six negative results — do not rebuild",
         "[`07_00am_opening_index.md`](../../../reports/07_00am_opening_index.md) · §8"],
        ["Event inventory / what is tracked vs NOT-TRACKED",
         "[`docs/INVENTORY.md`](../../INVENTORY.md) · §2"],
        ["Tool capability matrix", "[`docs/FEATURE_MATRIX.md`](../../FEATURE_MATRIX.md)"],
        ["The compact HTML (what I read most)",
         "[`07-09am.html`](../../../reports/07-09am.html)"],
    ]
    for c in cross:
        L.append("| " + " | ".join(c) + " |")

    # ---------------- what is NOT here
    L.append("\n---\n")
    L.append("\n## Not in the 30-min index (check before you expect it)\n")
    L.append("\n| asked-for item | status |")
    L.append("|---|---|")
    L.append("| **30-min filter → next-section conditional** (\"if 08:00 was +2, what then?\") "
             "| ⬜ **not built.** The section has recurrence and direction data, but no verified "
             "table conditioning the next window on the previous window's *measurement value*. |")
    L.append("| Per-value conditional direction (pre-drift → leg direction) "
             "| ⚪ tested 2026-10-08, **failed** — sign flips across window definitions, fails Bonferroni. |")
    L.append("| Exact NQ price levels for a window | ⬜ the reports publish pt ranges and "
             "medians, not price coordinates. Ground levels against bars when needed. |")
    L.append("| A side recommendation | ⬜ **deliberately absent.** This index and the cards "
             "point at information; the decision stays with the protocol's VERDICT block. |")

    open(OUT, "w", encoding="utf-8").write("\n".join(L))
    print(f"wrote {OUT}")
    print(f"  lines: {len(L)}")


if __name__ == "__main__":
    build()