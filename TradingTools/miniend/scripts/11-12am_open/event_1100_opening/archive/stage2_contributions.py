"""Stage 2 — cross-day averages in normalized %, and per-phase contribution.

Runs on the four-direction read from `measure_four_directions.py` and answers the
question the user actually cares about: **across all days, what does each phase
contribute, and how much of the event does it account for?**

WHY % AND NOT POINTS
--------------------
Averages in points are dominated by the largest day. One 80pt session moves a
17-day mean more than the other sixteen combined. Every quantity here is
therefore a share of that session's own event range (the 10:40-11:00 high-low),
which is dimensionless and bounded.

WHY NOT PERCENTAGE-OF-PRICE
----------------------------
A flat window turns a 20pt move into 200%. The event range is a *measured*
excursion on that day, so it cannot collapse while the move persists.

CONTRIBUTION
------------
Each phase's share is expressed as a fraction of the sum of all four shares, so
the four contributions sum to 1.0 on every day and can be averaged directly.
This answers "how much of the event was each part" without any day being able to
dominate.

    python stage2_contributions.py
"""
from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import duckdb  # noqa: E402

from measure_four_directions import DB, PHASES, fetch, four_directions  # noqa: E402


def contributions(rec: dict[str, Any]) -> dict[str, Any] | None:
    """Split the total measured movement across the four phases.

    Magnitudes are unsigned shares; the direction is carried separately. A
    session where all four are ~0 has nothing to allocate, and is excluded with
    a reason rather than being forced to 25% each.
    """
    shares = {k: rec[k]["share"] for k in PHASES}
    total = sum(shares.values())
    if total <= 0:
        return None
    return {**{k: shares[k] / total for k in PHASES},
            "_total_share": total}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(HERE / "reports" / "stage2_contributions.md"))
    args = ap.parse_args()

    con = duckdb.connect(DB, read_only=True)
    days = [str(r[0]) for r in con.execute(
        """SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min
           WHERE instrument='NQ' AND EXTRACT(hour FROM bucket)=11 ORDER BY 1""").fetchall()]
    rows = []
    for d in days:
        bars = fetch(con, d)
        if not bars:
            continue
        rec = four_directions(bars)
        if rec.get("status") != "OK":
            rows.append({"date": d, "rec": rec, "contrib": None})
            continue
        rows.append({"date": d, "rec": rec, "contrib": contributions(rec)})
    con.close()

    ok = [r for r in rows if r["contrib"] is not None]
    if not ok:
        print("no usable sessions")
        return 1
    n = len(ok)

    L: list[str] = []
    add = L.append
    add("# Stage 2 — cross-day averages in normalized %")
    add("")
    add(f"**{n} of {len(rows)} sessions · NQ · all quantities are shares of the "
        f"session's own event range (10:40–11:00 high–low)**")
    add("")
    add("Raw points are never averaged. `share` is dimensionless, so a 20pt day "
        "and an 80pt day contribute on the same scale.")
    add("")

    add("## Average share per phase")
    add("")
    add("How big each phase is, on average, as a fraction of the event range.")
    add("")
    add("| Phase | median | mean | min | max | spread |")
    add("|---|---:|---:|---:|---:|---:|")
    for k in PHASES:
        v = sorted(r["rec"][k]["share"] for r in ok)
        add(f"| {k} | {statistics.median(v):.3f} | {statistics.mean(v):.3f} | "
            f"{v[0]:.3f} | {v[-1]:.3f} | {v[-1] - v[0]:.3f} |")
    add("")

    add("## Contribution to the event")
    add("")
    add("Each phase as a fraction of the four phases combined, so the four "
        "contributions sum to 1.0 on every day and can be averaged directly.")
    add("")
    add("| Phase | median contribution | mean | min | max |")
    add("|---|---:|---:|---:|---:|")
    for k in PHASES:
        v = sorted(r["contrib"][k] for r in ok)
        add(f"| {k} | {statistics.median(v):.1%} | {statistics.mean(v):.1%} | "
            f"{v[0]:.1%} | {v[-1]:.1%} |")
    add("")
    add("This is the direct answer to \"how much of the event does each stage "
        "account for\", with no single day able to distort it.")
    add("")

    add("### Contribution split by direction")
    add("")
    add("Magnitude and direction kept separate, so an UP phase and a DOWN phase "
        "of the same size are not conflated. The signed column is what to use "
        "when asking which way the event leaned.")
    add("")
    add("| Phase | days UP | mean contrib when UP | days DOWN | mean contrib when DOWN | net direction |")
    add("|---|---:|---:|---:|---:|---|")
    for k in PHASES:
        up = [r["contrib"][k] for r in ok if r["rec"][k]["direction"] == "UP"]
        dn = [r["contrib"][k] for r in ok if r["rec"][k]["direction"] == "DOWN"]
        up_s = f"{statistics.mean(up):.1%}" if up else "n/a"
        dn_s = f"{statistics.mean(dn):.1%}" if dn else "n/a"
        lean = ("DOWN" if len(dn) > len(up) else
                "UP" if len(up) > len(dn) else "even")
        add(f"| {k} | {len(up)} | {up_s} | {len(dn)} | {dn_s} | {lean} |")
    add("")

    add("## Per-day contribution, with direction")
    add("")
    add("Each cell is `DIRECTION contribution`, so the direction and the "
        "normalized magnitude are readable together without cross-referencing.")
    add("")
    add("| Date | " + " | ".join(PHASES) + " | total share |")
    add("|---|" + "---:|" * (len(PHASES) + 1))
    for r in ok:
        cells = []
        for k in PHASES:
            d = r["rec"][k]["direction"]
            arrow = "UP" if d == "UP" else "DOWN"
            cells.append(f"{arrow} {r['contrib'][k]:.0%}")
        add(f"| {r['date']} | " + " | ".join(cells) +
            f" | {r['contrib']['_total_share']:.2f} |")
    add("")
    add("Contribution is the phase's share divided by the sum of all four, so "
        "each row sums to 100%.")
    add("")

    add("## Direction-conditioned averages")
    add("")
    add("The same quantities, split by the direction each phase took. A phase "
        "that behaves differently by direction is a candidate for a rule; one "
        "that does not is a constant.")
    add("")
    for k in PHASES:
        up = [r["rec"][k]["share"] for r in ok if r["rec"][k]["direction"] == "UP"]
        dn = [r["rec"][k]["share"] for r in ok if r["rec"][k]["direction"] == "DOWN"]
        add(f"**{k}**")
        add("")
        add("| direction | days | mean share | median |")
        add("|---|---:|---:|---:|")
        if up:
            add(f"| UP | {len(up)} | {statistics.mean(up):.3f} | "
                f"{statistics.median(up):.3f} |")
        else:
            add("| UP | 0 | n/a | n/a |")
        if dn:
            add(f"| DOWN | {len(dn)} | {statistics.mean(dn):.3f} | "
                f"{statistics.median(dn):.3f} |")
        else:
            add("| DOWN | 0 | n/a | n/a |")
        add("")

    add("## Direction combinations")
    add("")
    add("| Sequence | Days | mean POST contribution |")
    add("|---|---:|---:|")
    seqs: dict[str, list] = {}
    for r in ok:
        seqs.setdefault(r["rec"]["sequence"], []).append(r)
    for s, group in sorted(seqs.items(), key=lambda kv: -len(kv[1])):
        pc = statistics.mean(g["contrib"]["POST"] for g in group)
        add(f"| {s} | {len(group)} | {pc:.1%} |")
    add(f"| **total** | **{n}** | |")
    add("")

    add("## Correlations between phases")
    add("")
    add("Pearson correlation of the phase shares, across sessions. This is where "
        "\"one stage sets up the next\" would show up as a strong negative.")
    add("")

    def pearson(a: list[float], b: list[float]) -> float | None:
        if len(a) < 3:
            return None
        ma, mb = statistics.mean(a), statistics.mean(b)
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        da = sum((x - ma) ** 2 for x in a) ** 0.5
        db = sum((y - mb) ** 2 for y in b) ** 0.5
        return num / (da * db) if da and db else None

    add("| | " + " | ".join(PHASES) + " |")
    add("|---|" + "---:|" * len(PHASES))
    for a in PHASES:
        cells = []
        for b in PHASES:
            v = pearson([r["rec"][a]["share"] for r in ok],
                        [r["rec"][b]["share"] for r in ok])
            cells.append("1.000" if a == b and v else
                         ("-" if v is None else f"{v:+.2f}"))
        add(f"| **{a}** | " + " | ".join(cells) + " |")
    add("")
    add("Read the off-diagonal values: a strong negative means the two phases "
        "compete for the same range; a strong positive means they move together.")
    add("")

    add("## Limits")
    add("")
    add(f"- n={n}. Descriptive only; the recurrence gate is 30.")
    add("- Every share is relative to the pre-11:00 range, which is itself a "
        "choice. It is stable across the available days (17.8–57.5pt) but it is "
        "a definition, not a discovery.")
    add("- PRIMING's direction never varies, so a direction-conditioned average "
        "for it is not meaningful by construction.")
    add("- No predictive claim is made anywhere in this report.")
    add("")

    out = Path(args.out)
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"written: {out}")
    print(f"sessions: {n}/{len(rows)}")
    for k in PHASES:
        v = [r["rec"][k]["share"] for r in ok]
        c = [r["contrib"][k] for r in ok]
        print(f"  {k:8} mean_share={statistics.mean(v):.3f}  "
              f"mean_contribution={statistics.mean(c):.1%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
