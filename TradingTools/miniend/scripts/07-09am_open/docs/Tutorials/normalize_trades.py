"""normalize_trades.py — turn the raw NinjaTrader Grid exports into one tidy,
editable master + per-date markdown lists.

WHY A NORMALIZER
----------------
The raw CSVs are hostile to analysis in three ways:

1. ROWS ARE NEWEST-FIRST. Trade number and "Cum. net profit" both descend.
   Any file that reads them in order sees the session backwards.
2. THE FILENAME IS THE EXPORT TIME, NOT THE SESSION DATE.
   `NinjaTrader Grid 2026-10-03 02-01 AM.csv` contains 9/16/2026 trades.
   The date must come from the Entry time column, never the filename.
3. MONEY IS ACCOUNTING-FORMATTED. Losses are `(235.16)` not `-235.16`.

This script does NOT delete or alter any source CSV. It writes to `analysis/`.

Emits:
  analysis/trades_normalized.csv    master, one row per trade, chronological
  analysis/trades_normalized.md     per-date tables + integrity checks
"""
from __future__ import annotations

import csv
import glob
import io
import os
import re
from datetime import datetime

# CSVs live in the session folder, one level ABOVE this script.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.dirname(SCRIPT_DIR)
OUT_DIR = os.path.join(SRC_DIR, "analysis")

# ---------------------------------------------------------------- money parse
def money(v: str):
    """'$189.84' -> 189.84   '($235.16)' -> -235.16   '' -> None"""
    if v is None:
        return None
    s = str(v).strip().replace("$", "").replace(",", "")
    if not s:
        return None
    neg = s.startswith("(") and s.endswith(")")
    if neg:
        s = s[1:-1]
    try:
        f = float(s)
    except ValueError:
        return None
    return -f if neg else f


def ts(v: str):
    """'9/23/2026 9:01:36 AM' -> datetime. Naive, UTC literal (no conversion)."""
    s = (v or "").strip()
    if not s:
        return None
    for fmt in ("%m/%d/%Y %I:%M:%S %p", "%m/%d/%Y %I:%M %p"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


# ------------------------------------------------- published-window coverage
# From the 07-09am reports (17 sessions). This is what the REPORTS knew,
# independent of what the trader did. Used to classify decision support.
# confidence: MEASURED | CANDIDATE | NONE
WINDOWS = [
    # (label, start, end, existence, direction, exit)
    ("opening shape ladder",  "06:55", "07:15", "MEASURED", "NONE",       "MEASURED"),
    ("07:00 buildup",         "07:00", "07:07", "MEASURED", "NONE",       "MEASURED"),
    ("07:02-07:05 spike",     "07:02", "07:05", "MEASURED", "NONE",       "MEASURED"),
    ("give-back completion",  "07:16", "07:32", "MEASURED", "NONE",       "MEASUREED"),
    ("07:30 volume window",   "07:25", "07:35", "MEASURED", "NONE",       "MEASUREED"),
    ("bias window 07:45+",    "07:45", "07:55", "MEASURED", "NONE",       "MEASURED"),
    ("08:00 high-volume cell","07:58", "08:04", "MEASURED", "CANDIDATE",  "MEASURED"),
    ("uncovered",             "00:00", "23:59", "NONE",       "NONE",       "NONE"),
]


def hhmm(s: str) -> int:
    h, m = s.split(":")
    return int(h) * 100 + int(m)


def window_for(t: datetime):
    """Which published window does this clock fall inside?"""
    c = t.hour * 100 + t.minute
    for label, a, b, ex, dr, exi in WINDOWS:
        if hhmm(a) <= c <= hhmm(b):
            return label, ex, dr, exi
    return "uncovered", "NONE", "NONE", "NONE"


# ------------------------------------------------------------------- extract
def load_all():
    rows = []
    files = sorted(glob.glob(os.path.join(SRC_DIR, "*.csv")))
    for path in files:
        fname = os.path.basename(path)
        text = open(path, encoding="utf-8-sig", errors="replace").read()
        rdr = list(csv.reader(io.StringIO(text)))
        if not rdr:
            continue
        hdr = [h.strip() for h in rdr[0]]
        for raw in rdr[1:]:
            if not raw or not raw[0].strip():
                continue
            d = dict(zip(hdr, raw))

            entry, exit_ = ts(d.get("Entry time")), ts(d.get("Exit time"))
            if entry is None:
                continue  # skip unparseable rather than invent

            ep, xp = money(d.get("Entry price")), money(d.get("Exit price"))
            profit = money(d.get("Profit"))
            side = (d.get("Market pos.") or "").strip()
            qty = int(float(d.get("Qty") or 1))

            # points moved, signed: + means the trade made money on its side
            pts = None
            if ep is not None and xp is not None:
                raw_pts = xp - ep
                pts = raw_pts if side == "Long" else -raw_pts

            label, ex_conf, dr_conf, exit_conf = window_for(entry)

            rows.append({
                "date": entry.strftime("%Y-%m-%d"),
                "trade_no": int(float(d.get("Trade number") or 0)),
                "entry_time": entry.strftime("%H:%M:%S"),
                "exit_time": exit_.strftime("%H:%M:%S") if exit_ else "",
                "side": side,
                "qty": qty,
                "entry_px": ep,
                "exit_px": xp,
                "points": round(pts, 2) if pts is not None else None,
                "profit_usd": profit,
                "cum_net_csv": money(d.get("Cum. net profit")),
                "mae_usd": money(d.get("MAE")),
                "mfe_usd": money(d.get("MFE")),
                "hold_sec": int((exit_ - entry).total_seconds()) if exit_ else None,
                "exit_name": (d.get("Exit name") or "").strip(),
                "window": label,
                "exist_conf": ex_conf,
                "dir_conf": dr_conf,
                "exit_conf": exit_conf,
                # A side taken where the reports publish NO direction is an
                # unsupported side. Mechanical, not a guess.
                "side_supported": "NO" if dr_conf == "NONE" else "MAYBE",
                "action": "",        # user fills
                "action_grade": "",  # user fills: good / bad
                "consequence": "",   # user fills: positive / negative
                "source_file": fname,
            })
    # chronological, oldest first
    rows.sort(key=lambda r: (r["date"], r["entry_time"]))
    return rows


def renumber(rows):
    for i, r in enumerate(rows, 1):
        r["seq"] = i
    return rows


# ---------------------------------------------------------------- integrity
def integrity(rows):
    out = []
    for d in sorted({r["date"] for r in rows}):
        day = [r for r in rows if r["date"] == d]
        s = sum(r["profit_usd"] or 0 for r in day)
        last_cum = day[-1]["cum_net_csv"]
        # CSV cum is per-session and in export order (newest first). Compare the
        # last chronological trade's cum against the day sum.
        ok = last_cum is not None and abs(last_cum - s) < 0.02
        out.append({
            "date": d, "n": len(day),
            "wins": sum(1 for r in day if (r["profit_usd"] or 0) > 0),
            "losses": sum(1 for r in day if (r["profit_usd"] or 0) < 0),
            "net": round(s, 2),
            "mae_total": round(sum(r["mae_usd"] or 0 for r in day), 2),
            "mfe_total": round(sum(r["mfe_usd"] or 0 for r in day), 2),
            "cum_check": "OK" if ok else f"MISMATCH csv={last_cum} sum={s:.2f}",
        })
    return out


def write_csv(rows, path):
    cols = ["seq", "date", "trade_no", "entry_time", "exit_time", "side", "qty",
            "entry_px", "exit_px", "points", "profit_usd", "cum_net_csv",
            "mae_usd", "mfe_usd", "hold_sec", "exit_name", "window",
            "exist_conf", "dir_conf", "exit_conf", "side_supported",
            "action", "action_grade", "consequence", "source_file"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def write_md(rows, checks, path):
    L = []
    L.append("# TRADE MASTER — normalized, chronological\n")
    L.append("Generated by `scripts/normalize_trades.py`. Source CSVs untouched.\n")
    L.append("**Times UTC literal.** `points` is signed: positive = the trade "
             "made money on the side it took. `cum_net_csv` is NT's own running "
             "total from the export, kept for cross-checking only.\n")
    L.append("\n## Column meanings\n")
    L.append("| column | meaning |\n|---|---|")
    for c, m in [
        ("side_supported", "`NO` = a side was taken where the reports publish "
                          "NO direction. `MAYBE` = direction was at best a CANDIDATE."),
        ("window", "which published 07-09am window the entry falls inside"),
        ("exist_conf / dir_conf / exit_conf", "what the REPORTS publish for that "
                                              "window: MEASURED / CANDIDATE / NONE"),
        ("mae_usd", "max adverse excursion — the pain, in dollars"),
        ("mfe_usd", "max favourable excursion — the opportunity, in dollars"),
        ("action / action_grade / consequence", "**for you to fill**"),
    ]:
        L.append(f"| `{c}` | {m} |")

    L.append("\n## Per-date integrity\n")
    L.append("| date | n | W | L | net | MAE total | MFE total | cum check |")
    L.append("|---|---|---|---|---|---|---|---|")
    for c in checks:
        L.append(f"| {c['date']} | {c['n']} | {c['wins']} | {c['losses']} | "
                 f"{c['net']:+.2f} | {c['mae_total']:.2f} | {c['mfe_total']:.2f} "
                 f"| {c['cum_check']} |")

    tot_n = sum(c["n"] for c in checks)
    tot_net = sum(c["net"] for c in checks)
    tot_w = sum(c["wins"] for c in checks)
    L.append(f"\n**TOTAL: {tot_n} trades · {tot_w}W/{tot_n-tot_w}L · "
             f"net {tot_net:+,.2f}**\n")

    for d in sorted({r["date"] for r in rows}):
        day = [r for r in rows if r["date"] == d]
        s = sum(r["profit_usd"] or 0 for r in day)
        L.append(f"\n## {d} — {len(day)} trades, net {s:+,.2f}\n")
        L.append("| # | entry | exit | side | points | profit | cum | MAE | MFE "
                 "| hold | exit name | window | dir conf | side ok | action |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for r in day:
            h = f"{r['hold_sec']//60}m{r['hold_sec']%60:02d}" if r["hold_sec"] else ""
            L.append(
                f"| {r['seq']} | {r['entry_time']} | {r['exit_time'] or '—'} "
                f"| {r['side'][:1]} | {r['points']:+.2f} | {r['profit_usd']:+,.2f} "
                f"| {r['cum_net_csv']:+,.2f} | {r['mae_usd']:.2f} | {r['mfe_usd']:.2f} "
                f"| {h} | {r['exit_name']} | {r['window']} | {r['dir_conf']} "
                f"| {r['side_supported']} | |")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = renumber(load_all())
    checks = integrity(rows)
    write_csv(rows, os.path.join(OUT_DIR, "trades_normalized.csv"))
    write_md(rows, checks, os.path.join(OUT_DIR, "trades_normalized.md"))

    print(f"trades: {len(rows)}")
    print(f"dates : {len(checks)}")
    for c in checks:
        print(f"  {c['date']}  n={c['n']:2}  {c['wins']}W/{c['losses']}L  "
              f"net {c['net']:+10,.2f}  {c['cum_check']}")
    print(f"\n  -> {OUT_DIR}")


if __name__ == "__main__":
    main()