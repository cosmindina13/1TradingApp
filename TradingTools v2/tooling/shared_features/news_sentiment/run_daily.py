"""DAILY TRIGGER — all 6 platforms for TODAY (UTC), then store + report.

    python run_daily.py                 # today (UTC)
    python run_daily.py --date 2026-09-15   # explicit day (still all 6)

Writes:
    data/<platform>.jsonl                   (per platform, kept)
    data/daily_<date>.jsonl                 (combined run)
    REPORT.md                               (human summary + divergence)
    news_sentiment.duckdb -> sentiment_daily (via store.upsert_rows)

No fetch logic here: every platform function is imported from prototype.py.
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

import prototype as P          # noqa: E402  (all fetchers live here)
import store                   # noqa: E402

DATA = HERE / "data"
DATA.mkdir(exist_ok=True)

# All 6 platforms, in the locked order (STACK.md).
PLATFORMS = [
    ("danelfin", P.danelfin),
    ("stocktwits", P.stocktwits),
    ("quotelinks", P.quotelinks),
    ("marketaux", P.marketaux),
    ("tipranks", P.tipranks),
    ("sentimeter", P.sentimeter),
]
HISTORY_CAPABLE = {"danelfin", "marketaux"}


def run(date: str, write=True) -> list[dict]:
    print(f"RUN_DAILY  date={date}  platforms={len(PLATFORMS)}")
    all_rows, status = [], []
    for name, fn in PLATFORMS:
        t0 = time.time()
        try:
            rows = fn(date)
            all_rows += rows
            status.append((name, "OK", len(rows), round(time.time() - t0, 1)))
            P.save(f"{name}.jsonl", rows)          # per-platform JSONL (reuse)
        except Exception as e:
            status.append((name, f"FAILED: {str(e)[:90]}", 0, round(time.time() - t0, 1)))
        time.sleep(1)
    if write:
        combined = DATA / f"daily_{date}.jsonl"
        with combined.open("w", encoding="utf-8") as f:
            for r in all_rows:
                f.write(json.dumps(r, default=str) + "\n")
        n = store.upsert_rows(date, all_rows)
        _, derived = write_report(date, all_rows, status)
        if derived:
            store.upsert_rows(date, derived)
            print(f"  duckdb -> derived/divergence = "
                  f"{derived[0].get('divergence')}")
        print(f"  jsonl -> {combined.name} ({len(all_rows)} rows)")
        print(f"  duckdb -> {store.DB_PATH.name} ({n} metric rows)")
    return all_rows


def _get(rows, platform, symbol=None):
    for r in rows:
        if r.get("platform") == platform and (symbol is None or r.get("symbol") == symbol):
            return r
    return {}


def _crowd_label(st: dict) -> str:
    """Human label for the crowd leg. Distinguishes the three different facts
    that `None` used to collapse: blocked, too-few-tagged, and no data."""
    if st.get("error"):
        return f"UNAVAILABLE ({st['error']})"
    if not st:
        return "UNAVAILABLE (no row)"
    n = st.get("tagged")
    if n is None:
        return "UNAVAILABLE (no tagged count)"
    if n < 3:
        return f"LOW_SAMPLE ({n} tagged, <3)"
    return f"{st.get('bullish_pct')} ({n} tagged)"


def write_report(date: str, rows: list[dict], status: list[tuple]) -> Path:
    df = _get(rows, "danelfin")
    st = _get(rows, "stocktwits", "QQQ")
    ql = _get(rows, "quotelinks")
    tr = _get(rows, "tipranks")
    sm = _get(rows, "sentimeter")
    scores = df.get("scores") or {}
    ai = scores.get("sentiment")
    crowd = st.get("bullish_pct")
    news = ql.get("avg_score")
    ai_n = round(ai / 10, 4) if isinstance(ai, (int, float)) else None
    vals = [v for v in (ai_n, crowd, news) if v is not None]
    divergence = round(max(vals) - min(vals), 4) if len(vals) >= 2 else None
    all_rows = rows + [{"platform": "derived", "symbol": "QQQ", "mode": "divergence",
                        "divergence": divergence, "ai_norm": ai_n,
                        "crowd": crowd, "news": news}]

    L = [f"# News Sentiment — DAILY {date}", "",
         f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC · "
         f"trigger=run_daily.py · platforms={len(PLATFORMS)}", "",
         "## Platform status", "", "| Platform | Status | Rows | s |", "|---|---|---|---|"]
    L += [f"| {n} | {s} | {r} | {t} |" for n, s, r, t in status]
    L += ["", "## Raw metrics", "", "| Platform | Metric | Value |", "|---|---|---|",
          f"| Danelfin | aiscore / tech / fund / sent / lowrisk | "
          f"{scores.get('aiscore')} / {scores.get('technical')} / "
          f"{scores.get('fundamental')} / {scores.get('sentiment')} / "
          f"{scores.get('low_risk')} |",
          f"| StockTwits | bullish% (QQQ) | {_crowd_label(st)} |",
          f"| StockTwits | watchlist_count | {st.get('watchlist_count')} |",
          f"| Quotelinks | avg_score | {news} (n={ql.get('scored')}/{ql.get('articles')}) |",
          f"| TipRanks | sentiment / investorScore | {tr.get('sentiment')} / "
          f"{tr.get('investorScore')} |",
          f"| Sent-i-meter | composite / trend | {sm.get('composite')} "
          f"{sm.get('label')} / {sm.get('trend')} |"]
    for r in rows:
        if r.get("platform") == "marketaux":
            L.append(f"| Marketaux | {r.get('mode')} | found={r.get('found')} |")
    L += ["", "## DIVERGENCE (the edge)", "",
          f"**Divergence = {divergence}** — max−min of AI({ai_n}) / "
          f"crowd({_crowd_label(st)}) / news({news}). "
          f"High = lenses disagree = signal.", "",
          ("**Caveat:** a lens marked UNAVAILABLE or LOW_SAMPLE is MISSING from the "
           "max−min, so divergence is computed on fewer lenses than the label implies. "
           "Treat it as a 2-lens read until every leg reports a number.")
          if len(vals) < 3 else
          "All three lenses reported a number — this is a true 3-lens divergence.",
          "## Storage", "",
          f"- JSONL: `data/daily_{date}.jsonl` + per-platform `data/<platform>.jsonl`",
          f"- DuckDB: `TradingTools/data/news_sentiment.duckdb` table `sentiment_daily` (upsert per date+platform)",
          f"- History-capable platforms only: {', '.join(sorted(HISTORY_CAPABLE))} "
          f"— the other 4 are today-only and must be logged forward.", ""]
    p = HERE / "REPORT.md"
    p.write_text("\n".join(L), encoding="utf-8")
    print(f"  report -> {p.name}  divergence={divergence}")
    return p, all_rows[len(rows):]


def main():
    ap = argparse.ArgumentParser(description="Run all 6 sentiment platforms for today")
    ap.add_argument("--date", default=None, help="YYYY-MM-DD (default: today UTC)")
    ap.add_argument("--no-store", action="store_true", help="skip DuckDB write")
    a = ap.parse_args()
    date = a.date or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rows = run(date, write=not a.no_store)
    print(f"DONE {len(rows)} rows for {date}")


if __name__ == "__main__":
    main()
