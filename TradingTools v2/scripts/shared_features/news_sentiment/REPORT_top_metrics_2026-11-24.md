# News Sentiment — Top Metrics for a Blind Session (2026-11-24)

Source: `TradingTools v2/data/duckdb/news_sentiment.duckdb` → `sentiment_daily` (date 2026-11-24).
Question answered: which 5–8 metrics matter most, and are they split by **who uses them** (human vs AI).
Short answer: **the raw metrics are AI-oriented by construction; only the `derived` block is dual-use, and only `divergence` is genuinely human-first.**

## The 8 that matter (ranked by decision value, not by count)

| # | Metric | 11-24 value | Lens | Primary usefulness | Why it earns a slot |
|---|---|---|---|---|---|
| 1 | **divergence** | **0.877** | derived | **Human first** | The only number that says "lenses disagree". 0.877 on a 0–1 scale = near-total disagreement → lowest-confidence day. This is the product, not a raw input. |
| 2 | **crowd** (StockTwits bullish %) | **0.70** | derived | Human | 70% of tagged crowd bullish. A contrarian warning at 0.70, not a signal. |
| 3 | **ai_norm** (Danelfin sentiment ÷ 10) | **0.90** | derived | **AI** | 9/10 AI sentiment. Strong, but it is one model's opinion — an AI consumer treats it as a prior, a human should not act on it alone. |
| 4 | **news** (Quotelinks avg article score) | **0.023** | derived | **AI** | Essentially zero. Near-neutral news flow; only meaningful *relative* to #2 and #3 (that gap **is** the divergence). |
| 5 | **Danelfin aiscore** | 7/10 | raw | **AI** | Composite of the 5 sub-scores. Redundant with #3 for a human; useful to an AI as a single feature. |
| 6 | **StockTwits tagged** (sample size) | 8–10 | raw | **Human** (gate) | The denominator. crowd=0.70 on 8 tagged is thin — a human must see this before trusting #2. |
| 7 | **Quotelinks articles** (velocity) | 50 | raw | **AI** | Article count = attention/velocity input. A human gets "busy news day" at best. |
| 8 | **TipRanks sentiment** | VeryNegative | raw | **Contrarian (human)** | Analyst positioning at the extreme; the classic fade-the-crowd input. |

**Dropped despite being present:** `marketaux found/returned` (0 today = free-tier cap, not an outage), `publishers.*` (provenance, not a daily decision input), `sentimeter` (regex miss today — a coverage gap, not "no news"), `watchlist_count` (attention baseline, needs a Δ not a level).

## Are they divided by usefulness? — the honest taxonomy

| Layer | Metrics | Built for | Human usefulness | AI usefulness |
|---|---|---|---|---|
| **Raw** (Danelfin 5, StockTwits 4, Quotelinks 4, Marketaux 5, TipRanks 3, Sent-i-meter 4 ≈ 26/day) | the 26 | **Machines.** Free APIs, numeric, high-frequency, no narrative | Low–medium: a human can read 3–4 of them, not 26 | **High** — this is the feature vector |
| **Derived** (divergence, ai_norm, crowd, news) | 4 | **Mixed** | `divergence` + `crowd` are human-legible; `ai_norm`/`news` are intermediate | High — 0 extra calls, one row |
| **Provenance** (highlights, entities, publisher bias) | ~5 | **AI/research** | Low (needs a human to read the phrase) | Medium–high (text features) |

**Verdict on the "AI-oriented" advertising:** correct for the **raw** layer — 26 numeric metrics with no narrative are an AI feature vector, and `FINAL_METRICS.md`/`METRIC_TALLY.md` say so outright ("the product is the DIVERGENCE + PROVENANCE, not any single average"). But the **derived** layer is where a human actually sits: `divergence` is the one number a person can act on, and `crowd` is readable. So the split is not "AI vs human metrics" — it is **raw = AI, derived = human, provenance = research**, and only 2 of the 4 derived are human-first.

## The one-line takeaway for a blind day
> Divergence 0.877 with crowd 0.70 and AI 0.90 = the crowd and the model are both leaning bullish while the news tape is flat. That is a **low-conviction** day by construction, and the sample (8 tagged) is thin. Treat it as "no edge from news", not as a directional signal.

## Reproduce
```bash
cd "E:/1TradingApp"
.venv/Scripts/python.exe -c "import duckdb; c=duckdb.connect('TradingTools v2/data/duckdb/news_sentiment.duckdb',read_only=True); \
[print(r) for r in c.execute(\"SELECT platform,metric,value FROM sentiment_daily WHERE date='2026-11-24' AND platform='derived'\").fetchall()]"
```