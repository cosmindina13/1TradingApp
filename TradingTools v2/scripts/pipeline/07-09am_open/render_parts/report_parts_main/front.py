"""Report header and the pre-existing-tool note."""

from .common import Ctx, _prebuilt_sections, PROSE


def header(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    footer = x.footer          # shared with the limits section

    L.append("# 07–09am — persistent pattern report")
    L.append("")
    L.append(f"**Population** **{N} sessions** ({p['first']} → {p['last']}) · "
             f"{p['bars_1min']:,} one-minute bars")
    L.append("")
    # NOTE: the denominator note, the config line and the column legend are
    # EXPLANATION, not identification, so they are emitted into the p9
    # section at the bottom. Only the title and the population line stay up
    # top, because without those a reader cannot tell what the tables below
    # are even describing.

    footer.append(f"**Detected** volume ≥ {c['spike_x']}× the same minute on "
                  f"other days · spike↔structure break within "
                  f"{c['near_min']} min · significant = "
                  f"{c.get('significance', 'n/a')} · leg measured over "
                  f"{c.get('leg_bars')} bars")
    footer.append("")
    footer.append(f"Every `n/17` below means *out of {N} scanned sessions* — "
                  f"**{N} is the maximum possible**, so a row showing 14/17 "
                  f"fired on 14 of those {N} days.")
    footer.append("")
    footer.append("**Column meanings** — the numbers per row that are easy to "
                  "conflate:")
    footer.append("")
    footer.append(f"- **`n/days`** — on how many of the {N} scanned sessions did "
                  f"anything happen in this range. **This is recurrence and it "
                  f"is the number to trust.**")
    footer.append("- **`events/day`** — separate spike/break occasions per "
                  "active day. A mean, so it is not a cap: a row can exceed it.")
    footer.append("- **`consumed`** — median % of the leg's own range given "
                  "back afterwards. **Not** % of account, % of price, or % of "
                  "the whole section. `-` = could not be measured.")
    footer.append("- **`H/P/F`** — how many of those legs were **HELD** "
                  "(survived, <50% given back), **PARTIAL**, or **FULL**. "
                  "Read beside `consumed`: a median of 100% across 4 legs is "
                  "not a median of 100% across 40.")
    footer.append("- **`give-back starts`** — **the trade-timing column.** "
                  "`~HH:MM (+Nm)` = for spikes in this range, the median clock "
                  "time the give-back completed and the median minutes after "
                  "that leg's own extreme. So `~08:12 (+11m)` means spikes "
                  "here are typically fully given back around 08:12, about 11 "
                  "minutes after their own peak. `-` = measured but never "
                  "fully consumed. The median leg, not a deadline.")
    footer.append("")
    footer.append("A row reading `14/17 · 1.4/day` means: something happened on "
                  "14 of the 17 scanned days, on average 1.4 times per active "
                  "day. Those are separate spike or break *occasions* inside a "
                  "6-minute range, not composite structures.")
    footer.append("")
    # PROSE is flushed by the orchestrator, not here. Flushing in both
    # places printed the deferred explanation twice.



def prebuilt_tools(L, x):
    p, c, t, N = x.p, x.c, x.t, x.N
    # ---- the two pre-existing 07-09am tools, run and summarised -------
    L.extend(_prebuilt_sections(p))
