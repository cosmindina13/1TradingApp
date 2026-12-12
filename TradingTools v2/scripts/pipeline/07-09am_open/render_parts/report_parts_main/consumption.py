"""Consumption: how much of a move survives."""

from .common import Ctx, tbl, PROSE


def consumption(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    # ---- global consumption summary ---------------------------------
    cs = x.s.get("consumption") or {}
    x.cons = cs          # the limits section reads this
    if cs.get("n_consumed_measured"):
        g = cs.get("grades") or {}
        def _n(name):
            return int((g.get(name) or "0/0").split("/")[0])
        nC = cs["n_consumed_measured"]
        held, part, full = _n("HELD"), _n("PARTIAL"), _n("FULL")
        L.append("## [p5] Consumption — how much of a move survives")
        L.append("")
        L.append(f"Measured on **{nC} significant legs**. Graded with the "
                 f"calibrated 11–12am rules: **HELD** &lt;50% given back · "
                 f"**PARTIAL** 50–99% · **FULL** ≥100%.")
        L.append("")
        L.append(tbl(["grade", "n", f"of {nC}", "%"],
                     [[k, v, nC, f"{v/nC*100:.1f}%"]
                      for k, v in (("HELD (survived)", held),
                                   ("PARTIAL", part),
                                   ("FULL (fully given back)", full))],
                     ["---", "---:", "---:", "---:"]))
        L.append("")
        L.append(f"**Mean consumed {cs['consumed_mean_pct']}% · median "
                 f"{cs['consumed_median_pct']}%**")
        L.append("")

        # ---- direction split: the honest answer to "which way?" -------
        bd = cs.get("by_direction") or {}
        L.append("### Split by leg direction")
        L.append("")
        L.append("A leg going **up** and a leg going **down** are different "
                 "events. If one side is consumed markedly more often than "
                 "the other, that is the only directional asymmetry this "
                 "section has produced.")
        L.append("")
        drows = []
        for d in ("UP", "DOWN"):
            x = bd.get(d) or {}
            if not x.get("n"):
                continue
            g = x["grades"]
            drows.append([d, x["n"], f"{x['consumed_median_pct']}%",
                          f"{x['consumed_mean_pct']}%",
                          (g.get("HELD") or "0/0").split("/")[0],
                          (g.get("PARTIAL") or "0/0").split("/")[0],
                          (g.get("FULL") or "0/0").split("/")[0]])
        if drows:
            L.append(tbl(["leg", "n", "median consumed", "mean consumed",
                          "HELD", "PARTIAL", "FULL"], drows,
                         ["---", "---:", "---:", "---:", "---:", "---:", "---:"]))
            L.append("")
            up_m = float(drows[0][2].rstrip("%"))
            dn_m = float(drows[1][2].rstrip("%"))
            if abs(up_m - dn_m) <= 0.1 and len(drows) == 2:
                L.append("> **Both directions share the same median. There is "
                         "no directional asymmetry in consumption** — an "
                         "up-leg and a down-leg are given back equally often. "
                         "Consumption therefore tells you *how much survives*, "
                         "**never which way to trade**.")
                L.append("")

        # ---- when does the give-back start? -------------------------
        tm = cs.get("timing") or {}
        if tm.get("n_timed"):
            L.append("### When the give-back starts")
            L.append("")
            L.append(tbl(["measure", "value", "n"],
                         [["median clock time", f"**{tm['cons_start_median_hm']}**",
                           tm["n_timed"]],
                          ["median lag from the leg's own extreme",
                           f"**{tm.get('lag_median_min')} min**", tm["n_timed"]],
                          ["mean lag from the leg's own extreme",
                           f"{tm.get('lag_mean_min')} min", tm["n_timed"]]],
                         ["---", ":---:", "---:"]))
            L.append("")
    PROSE.append(f"**The headline: the median significant 07–09am leg "
                 f"gives back {cs['consumed_median_pct']}% of its own "
                 f"range.** The mean is lower "
                 f"({cs['consumed_mean_pct']}%) because a minority of legs "
                 f"survive much better. A leg that expands and then fully "
                 f"retraces is the section's normal outcome, not an "
                 f"exception.")
    PROSE.append("")
