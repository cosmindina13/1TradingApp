"""Visual form of ONE table: "1. Where both happen - spike AND structure break".

Reads that table straight out of reports/07-09am_spike_measurements.md, which is the single source
of truth. Nothing is recomputed and nothing is invented: every plotted value is a
cell parsed from the report, so this chart can never drift from what the report
publishes. Sections 2/3/3b/4/5 are deliberately ignored.

Each of the 20 documented clusters gets:
  panel 1  its band on a real UTC axis, height = recurrence, spanning its window
  panel 2  n/days, the column the report says to trust
  panel 3  consumed %, with the H/P/F grade mix as the numerator
  panel 4  give-back start clock + lag from the leg's own extreme
"""
import re
from pathlib import Path


HERE = Path(__file__).parent.parent   # scripts live in chart/
REPORT = HERE / "reports" / "07-09am_spike_measurements.md"

WANTED = "1. Where both happen"
N_SESSIONS = 17          # report header: "Population 17 sessions"


def hm(m: str) -> int:
    h, mm = m.split(":")
    return int(h) * 60 + int(mm)


def hhmm(total: int) -> str:
    return f"{total // 60:02d}:{total % 60:02d}"


def parse_section1(md: str) -> list[dict]:
    """The rows of section 1 only. Returns [] if the table is absent."""
    out, inside = [], False
    for line in md.splitlines():
        h = re.match(r"^##\s+(.+)$", line)
        if h:
            inside = h.group(1).strip().startswith(WANTED)
            continue
        if not inside or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 9:
            continue
        if cells[0].lower() == "utc range" or set("".join(cells)) <= set("-: "):
            continue

        rng = re.match(r"^(\d\d:\d\d)\s*[\u2013\u2014-]\s*(\d\d:\d\d)$", cells[0])
        nd = re.match(r"^(\d+)/(\d+)$", cells[1])
        if not (rng and nd):
            continue
        cons = cells[4]
        gb = cells[6]
        gm = re.match(r"^~(\d\d:\d\d)\s*\(\+(\d+)m\)$", gb)
        hpf = [int(v) for v in re.findall(r"\d+", cells[5])] if cells[5] != "-" else None

        out.append({
            "start": rng.group(1), "end": rng.group(2),
            "x0": hm(rng.group(1)), "x1": hm(rng.group(2)),
            "nd_num": int(nd.group(1)), "nd_den": int(nd.group(2)),
            "nd": cells[1],
            "per_day": float(cells[2]) if re.match(r"^\d", cells[2]) else None,
            "up_first": cells[3],
            "consumed": cons,
            "cons_pct": float(cons[:-1]) if cons.endswith("%") else None,
            "hpf": hpf,
            "gb_hm": gm.group(1) if gm else None,
            "gb_min": int(gm.group(2)) if gm else None,
            "mean": float(cells[7]) if re.match(r"^\d", cells[7]) else None,
            "max": float(cells[8]) if re.match(r"^\d", cells[8]) else None,
        })
    return out
