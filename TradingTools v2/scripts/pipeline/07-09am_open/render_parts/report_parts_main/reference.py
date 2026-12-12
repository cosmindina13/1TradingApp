"""Reader caveats and the how-to-read block."""

from .common import Ctx, _reorder, PROSE


def limits(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    # cs/nC are the consumption aggregate produced by the consumption
    # section. The old build() shared them through one scope; here the
    # orchestrator publishes them so either section can read them.
    cs = x.cons
    nC = cs.get("n_consumed_measured", 0)
    L.append("## [p8] 6. What this does and does not say")
    L.append("")
    L.append("- **Repeated patterns only.** A range seen on fewer than "
             f"{c['min_days']} distinct days is dropped entirely.")
    L.append("- **Recurrence is the denominator that matters** — `n/days`, "
             "not the event count.")
    L.append(f"- **Every 'min' of {c['tolerance']+1} in a range is the "
             f"clustering tolerance, not a market fact.** Complete-linkage "
             f"bounds a cluster's spread to {c['tolerance']} minutes, so a "
             f"cluster can never read wider than {c['tolerance']+1}. A width "
             f"column that is all {c['tolerance']+1} means the events were "
             f"wider than the tolerance and got split — not that the market "
             f"has {c['tolerance']+1}-minute events.")
    L.append("- **Ranges tile the whole section fairly evenly.** That is what "
             "a near-uniform distribution looks like once the round-hour "
             "artifacts are removed, and it matches the chance test: the best "
             "single volume minute was indistinguishable from random "
             "placement (P=0.977). **Read these as recurring, not as hot spots.**")
    L.append("- **Direction is not established.** `up-first` swings from well "
             "under half to well over half between neighbouring ranges on "
             "11–21 events each. That is noise. Do not trade direction off it.")
    L.append("- **Round hours are suspect** (07:00, 08:00, 09:00) — data "
             "boundary artifacts, see `docs/INVENTORY.md` §3.4.")
    L.append(f"- **Consumption is now measured** on {nC if cs.get('n_consumed_measured') else 0} "
             "significant legs, anchored to each leg's own origin extreme. "
             "**Consumption says nothing about DIRECTION** — it does not tell "
             "you which way to trade, only how much of a move survives.")
    L.append("- **Retention varies by time of day.** Early ranges (~96% "
             "consumed) differ materially from 08:32–08:37 (~66%). That is a "
             "descriptive difference at n=17, not a tradeable edge yet.")
    L.append("")



def how_to_read(L, x):
    """The reader-caveat section. It owns NO output tail.

    The original build() closed with the deferred footer, then PROSE, then the
    source line. That closure now lives in render_report.build() so the order is
    visible in one place instead of being split between a section and the
    orchestrator.
    """
    L.append("## [p9] How to read this report")
    L.append("")
