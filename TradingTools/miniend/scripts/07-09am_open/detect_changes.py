"""Diff the current findings snapshot against the previous one and report
only what actually changed.

WHY THIS EXISTS. When the population grows, cluster percentages move for
two very different reasons: the market changed, or the denominator changed.
Confusing those is how a threshold gets "tuned". So every comparison here
reports the population first, and a rate shift is only ever called a
finding when the underlying COUNT also moved.

Exit code 0 always: drift is information, not a failure.
"""
from __future__ import annotations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CUR = HERE / "findings" / "07-09am_scan.json"
PREV = HERE / "findings" / "07-09am_scan.prev.json"
REPORT = HERE / "reports" / "07-09am_changes.md"


def key(r):
    return r["start"]


def main() -> int:
    if not CUR.exists():
        print("no snapshot; run scan_07_09am.py first")
        return 0
    cur = json.loads(CUR.read_text(encoding="utf-8"))
    if not PREV.exists():
        PREV.write_text(json.dumps(cur, indent=2), encoding="utf-8")
        print(f"no previous snapshot — {PREV.name} seeded from current run")
        return 0
    prev = json.loads(PREV.read_text(encoding="utf-8"))

    L = ["# 07-09am — what changed since the last scan", ""]
    p, q = cur["population"], prev["population"]
    grew = p["sessions"] - q["sessions"]
    L.append(f"**population: {q['sessions']} → {p['sessions']} sessions** "
             f"({grew:+d}) · {p['first']} → {p['last']}")
    if grew:
        L.append("")
        L.append(f"⚠️ denominator changed. Every percentage below moved partly "
                 f"because **{grew:+d} session(s)** were added, not because the "
                 f"market changed. Only COUNT changes are treated as findings.")
    else:
        L.append("")
        L.append("Population unchanged — any movement below is a real re-measure.")
    L.append("")

    ct, qt = cur["totals"], prev["totals"]
    L.append("## Event totals")
    L.append("")
    L.append("| class | previous | current | change |")
    L.append("|---|---:|---:|---:|")
    for k in ("events", "spikes", "breaks", "BOTH", "VOL_ONLY", "PRICE_ONLY"):
        d = ct[k] - qt[k]
        L.append(f"| {k} | {qt[k]} | {ct[k]} | {d:+d} |")
    L.append("")

    L.append("## Clusters")
    L.append("")
    any_change = False
    for cls in ("BOTH", "VOL_ONLY", "PRICE_ONLY"):
        c = {key(r): r for r in cur["clusters"][cls]}
        o = {key(r): r for r in prev["clusters"][cls]}
        new = [k for k in c if k not in o]
        gone = [k for k in o if k not in c]
        moved = [k for k in c if k in o and c[k]["n_days"] != o[k]["n_days"]]
        L.append(f"### {cls}")
        L.append("")
        if not (new or gone or moved):
            L.append("_unchanged_")
            L.append("")
            continue
        any_change = True
        L.append("| UTC range | days before | days now | Δ | events |")
        L.append("|---|---:|---:|---:|---:|")
        for k in sorted(set(new) | set(moved)):
            a, b = o.get(k, {}).get("n_days", 0), c[k]["n_days"]
            L.append(f"| {k}–{c[k]['end']} | {a} | {b} | {b - a:+d} | {c[k]['n_events']} |")
        for k in sorted(gone):
            L.append(f"| ~~{k}–{o[k]['end']}~~ | {o[k]['n_days']} | — | "
                     f"{-o[k]['n_days']:+d} | dropped |")
        L.append("")

    if not any_change:
        L.append("**No cluster membership or day-count changed.**")
        L.append("")

    L.append("## Interpretation rules")
    L.append("")
    L.append("- A new cluster at the same range with a higher day count = the "
             "pattern is strengthening as n grows.")
    L.append("- A cluster that disappears as n grows = it was noise, or the "
             "window shifted. Either way it is no longer citable.")
    L.append("- A cluster that appears only at 2–3 days is **not** a finding yet; "
             "it is a candidate to keep collecting.")
    L.append("- Re-run the chance test before promoting any range to a rule. "
             "The current best volume minute tested at P=0.977 against random "
             "placement — indistinguishable from chance.")
    L.append("")

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    PREV.write_text(json.dumps(cur, indent=2), encoding="utf-8")
    print(f"\nwrote {REPORT}")
    print(f"previous snapshot updated -> {PREV.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
