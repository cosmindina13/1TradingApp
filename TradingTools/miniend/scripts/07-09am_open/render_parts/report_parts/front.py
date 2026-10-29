"""Front matter: the title block and the Contents table."""
from .common import SPIKE, EXT, SNAP

#: sections that read a snapshot. If the file is missing the section is
#: skipped and the Contents says so, rather than silently shrinking the report.
SNAPSHOT_SECTIONS = [
    ("G", "Event: the 07:16\u201307:19 spike", SPIKE),
    ("H", "Average time for unresolved movements", EXT),
]


def header(L, s, sp, ex):
    n = s["population"]["sessions"]
    L.append("# 07\u201309am All-Available-Days \u2014 Per-Session Tools")
    L.append("")
    L.append(f"- Scope: **{n}** available NQ session dates "
             f"({s['population']['dates'][0]} \u2192 "
             f"{s['population']['dates'][-1]})")
    L.append("- Time basis: UTC. Prices in points, thresholds in ticks.")
    L.append("- Source: `findings/07-09am_tools_study.json`, produced by "
             "`study_tools.py` calling each tool through its own CLI.")
    L.append("- Status: descriptive evidence, not predictive.")


def contents(L, s, sp, ex):
    L.append("## Contents")
    L.append("")
    L.append("One flat list. Sections A\u2013H answer a decision question; the "
             "reference block below them is read on demand.")
    L.append("")
    L.append("| | section | what it answers |")
    L.append("|---|---|---|")
    for letter, title, blurb in [
        ("A", "Pre-peak \u2014 the run up", "buildup and peak, all 17 sessions"),
        ("B", "Post-peak \u2014 the resolution", "sell bar, stall, consumption"),
        ("C", "When each half happens", "clock windows, both denominators"),
        ("D", "Leg structure", "how many moves, how big"),
        ("E", "Per session", "legs, medium/large, trading read"),
        ("F", "Per phase", "which trading style suits which phase"),
        ("G", "Event: the 07:16\u201307:19 spike",
         "the tag measured on its own perimeter"),
        ("H", "Average time for unresolved movements",
         "what happens after the tool stops at 07:50"),
    ]:
        L.append(f"| **{letter}** | {title} | {blurb} |")
    L.append("")
    L.append("**Reference** \u2014 read on demand:")
    L.append("")
    L.append("| | section |")
    L.append("|---|---|")
    for letter, title in [
        ("T", "Tool \u2014 what this measures"),
        ("P", "Pre-London scanner \u2014 distributions and measurements"),
        ("S", "Post-peak stall \u2014 peak to sell bar"),
        ("K", "Peak-time distribution"),
        ("I", "Interpretation limits"),
        ("M", "What each metric means"),
        ("L", "How to read `phase` and `conf`"),
    ]:
        L.append(f"| **{letter}** | {title} |")
    for letter, title, path in SNAPSHOT_SECTIONS:
        if not path.exists():
            L.append(f"| **{letter}** | ~~{title}~~ \u2014 snapshot missing |")
    L.append("")
    L.append("> **Read H first** for the headline: the tool resolves 8/17 "
             "inside its window, but **11/17 resolve after 07:50** \u2014 the "
             "scan closes before most of the moves finish.")
    L.append("")
    L.append("---")
    L.append("")
