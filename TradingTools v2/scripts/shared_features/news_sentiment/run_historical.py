"""HISTORICAL TRIGGER — only the history-capable platforms for a past date.

    python run_historical.py --date 2026-09-15
    python run_historical.py --date 2026-09-15 --no-store

Writes:
    data/historical_<date>.jsonl
    HISTORICAL_<date>.md
    news_sentiment.duckdb -> sentiment_daily

Why only 2 platforms: HISTORY_REACH.md measured that StockTwits (~2h),
Quotelinks (today-only), TipRanks (snapshot) and Sent-i-meter (browser-only)
cannot be backfilled — only Danelfin (years) and Marketaux (days) can.
Divergence here is therefore the 2-lens AI-vs-news divergence, not the full 3.

No fetch logic here: functions are imported from prototype.py.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import prototype as P          # noqa: E402
import store                   # noqa: E402

DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

# History-capable only (HISTORY_REACH.md / run_daily.HISTORY_CAPABLE).
PLATFORMS = [
    ("danelfin", P.danelfin),
    ("marketaux", P.marketaux),
]


def validate(date: str) -> str:
    try:
        d = datetime.strptime(date, "%Y-%m-%d").date()
    except ValueError:
        raise SystemExit(f"--date must be YYYY-MM-DD, got {date!r}")
    today = datetime.now(timezone.utc).date()
    if d > today:
        raise SystemExit(f"--date {date} is in the future (today {today})")
    if (today - d).days > 3650:
        print(f"  WARN: {date} is >10y back; Danelfin may not have it")
    return date


def run(date: str, write=True) -> list[dict]:
    print(f"RUN_HISTORICAL  date={date}  platforms={len(PLATFORMS)} "
          f"(history-capable only)")
    all_rows, status = [], []
    for name, fn in PLATFORMS:
        t0 = time.time()
        try:
            rows = fn(date)
            all_rows += rows
            status.append((name, "OK", len(rows), round(time.time() - t0, 1)))
        except Exception as e:
            status.append((name, f"FAILED: {str(e)[:90]}", 0, round(time.time() - t0, 1)))
        time.sleep(1)
    if write:
        out = DATA / f"historical_{date}.jsonl"
        with out.open("w", encoding="utf-8") as f:
            for r in all_rows:
                f.write(json.dumps(r, default=str) + "\n")
        n = store.upsert_rows(date, all_rows)
        print(f"  jsonl -> {out.name} ({len(all_rows)} rows)")
        print(f"  duckdb -> {store.DB_PATH.name} ({n} metric rows)")
        write_report(date, all_rows, status)
    return all_rows


def write_report(date: str, rows: list[dict], status: list[tuple]) -> Path:
    df = next((r for r in rows if r.get("platform") == "danelfin"), {})
    scores = df.get("scores") or {}
    ai = scores.get("sentiment")
    ai_n = round(ai / 10, 4) if isinstance(ai, (int, float)) else None
    news = None
    for r in rows:
        if r.get("platform") == "marketaux" and r.get("mode") == "index_pulse":
            news = r.get("avg_sentiment")
    vals = [v for v in (ai_n, news) if v is not None]
    divergence = round(max(vals) - min(vals), 4) if len(vals) >= 2 else None
    derived = []
    if divergence is not None:
        derived = [{"platform": "derived", "symbol": "QQQ", "mode": "divergence_2lens",
                    "divergence": divergence, "ai_norm": ai_n, "news": news}]
        store.upsert_rows(date, derived)
        print(f"  duckdb -> derived/divergence = {divergence}")

    L = [f"# News Sentiment — HISTORICAL {date}", "",
         f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC · "
         f"trigger=run_historical.py --date {date}", "",
         "History-capable platforms only (Danelfin years, Marketaux days). "
         "StockTwits / Quotelinks / TipRanks / Sent-i-meter are live-only and "
         "cannot be backfilled.", "",
         "## Platform status", "", "| Platform | Status | Rows | s |", "|---|---|---|---|"]
    L += [f"| {n} | {s} | {r} | {t} |" for n, s, r, t in status]
    L += ["", "## Danelfin scores", "", "| Metric | Value |", "|---|---|"]
    for k in ("aiscore", "technical", "fundamental", "sentiment", "low_risk"):
        L.append(f"| {k} | {scores.get(k)} |")
    L += ["", "## Marketaux"]
    for r in rows:
        if r.get("platform") == "marketaux":
            L.append(f"- **{r.get('mode')}**: found={r.get('found')} "
                     f"returned={r.get('returned', r.get('articles'))}"
                     + (f" avg_sentiment={r.get('avg_sentiment')}"
                        if r.get("avg_sentiment") is not None else ""))
    L += ["", "## DIVERGENCE (2-lens)", "",
          f"**Divergence = {divergence}** — Danelfin sentiment norm({ai_n}) vs "
          f"Marketaux index pulse({news}).", "",
          "Full 3-lens divergence (AI/crowd/news) is unavailable for past dates; "
          "it accumulates forward from run_daily.py.", ""]
    p = HERE / f"HISTORICAL_{date}.md"
    p.write_text("\n".join(L), encoding="utf-8")
    print(f"  report -> {p.name}  divergence={divergence}")
    return p


def main():
    ap = argparse.ArgumentParser(description="Backfill sentiment for a past date")
    ap.add_argument("--date", required=True, help="YYYY-MM-DD (past date)")
    ap.add_argument("--no-store", action="store_true")
    a = ap.parse_args()
    date = validate(a.date)
    rows = run(date, write=not a.no_store)
    print(f"DONE {len(rows)} rows for {date}")


if __name__ == "__main__":
    main()
