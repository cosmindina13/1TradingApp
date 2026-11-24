"""Multi-platform sentiment prototype — one day, all platforms, one report.

Target day: 2026-09-15 (latest NQ day in replaydata.duckdb).
Saves raw JSONL per platform + a combined REPORT.md with the divergence metric.
Run: python prototype.py [--date YYYY-MM-DD]
"""
import argparse, json, math, time
from datetime import datetime, timezone
from pathlib import Path
import requests

HERE = Path(__file__).parent
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
H = {"User-Agent": "sentiment-prototype/1.0"}

def load_cfg(name):
    return json.loads((HERE / name).read_text())

MK = load_cfg("marketaux_config.json")["api_token"]
DF = load_cfg("danelfin/config.json")["api_key"]
TR = load_cfg("tipranks/config.json")["api_key"]

def save(name, rows):
    p = DATA / name
    with p.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"  saved {len(rows)} -> {p.name}")

# ---------- Danelfin: 5 scores for QQQ ----------
def danelfin(date):
    r = requests.get("https://apirest.danelfin.com/ranking",
                     headers={"x-api-key": DF}, params={"ticker": "QQQ"}, timeout=25)
    d = r.json()
    row = {"platform": "danelfin", "symbol": "QQQ", "date": date,
           "scores": d.get(date) or d.get("2026-09-15") or list(d.values())[0] if d else None}
    return [row]

# ---------- StockTwits: crowd bullish% + watchers ----------
def stocktwits(date):
    out = []
    for sym in ["QQQ", "NDX", "SPY"]:
        r = requests.get(f"https://api.stocktwits.com/api/2/streams/symbol/{sym}.json", headers=H, timeout=20)
        if r.status_code != 200:
            continue
        j = r.json(); msgs = j.get("messages", [])
        bull = bear = 0
        for m in msgs:
            b = (m.get("entities", {}).get("sentiment") or {}).get("basic")
            if b == "Bullish": bull += 1
            elif b == "Bearish": bear += 1
        tagged = bull + bear
        out.append({"platform": "stocktwits", "symbol": sym, "date": date,
                    "messages": len(msgs), "tagged": tagged, "bullish": bull, "bearish": bear,
                    "bullish_pct": round(bull/tagged, 4) if tagged >= 3 else None,
                    "watchlist_count": j.get("symbol", {}).get("watchlist_count")})
    return out

# ---------- Quotelinks: 50 articles, avg score ----------
def quotelinks(date):
    r = requests.get("https://api.quotelinks.com/v1/news/QQQ", headers=H, timeout=20)
    items = r.json().get("items", [])
    scores = [it.get("sentiment", {}).get("score") for it in items if it.get("sentiment")]
    pubs = {}
    for it in items:
        p = it.get("publisher"); p = p.get("name") if isinstance(p, dict) else p
        pubs[p] = pubs.get(p, 0) + 1
    return [{"platform": "quotelinks", "symbol": "QQQ", "date": date,
             "articles": len(items), "scored": len(scores),
             "avg_score": round(sum(scores)/len(scores), 4) if scores else None,
             "publishers": pubs}]

# ---------- Marketaux: index pulse + QQQ provenance (filtered) ----------
def marketaux(date):
    out = []
    # index pulse
    r = requests.get("https://api.marketaux.com/v1/news/all", params={
        "api_token": MK, "must_have_entities": "true", "entity_types": "index",
        "min_match_score": 80, "published_after": date, "language": "en", "limit": 3}, timeout=30)
    d = r.json(); arts = d.get("data", [])
    idx_scores = [e.get("sentiment_score") for a in arts for e in a.get("entities", []) if e.get("sentiment_score") is not None]
    out.append({"platform": "marketaux", "mode": "index_pulse", "date": date,
                "found": d.get("meta", {}).get("found"), "returned": len(arts),
                "avg_sentiment": round(sum(idx_scores)/len(idx_scores), 4) if idx_scores else None,
                "usage_left": r.headers.get("x-usagelimit-remaining")})
    # provenance: QQQ symbol (NOT domains — domains+symbol=0 bug), match80
    r = requests.get("https://api.marketaux.com/v1/news/all", params={
        "api_token": MK, "symbols": "QQQ", "min_match_score": 80, "filter_entities": "true",
        "published_after": date, "language": "en", "limit": 3}, timeout=30)
    d = r.json()
    arts = d.get("data", [])
    prov = [{"title": a["title"][:80], "source": a.get("source"),
             "entities": [(e.get("symbol"), e.get("sentiment_score")) for e in a.get("entities", [])]}
            for a in arts]
    out.append({"platform": "marketaux", "mode": "provenance", "date": date,
                "found": d.get("meta", {}).get("found"), "articles": prov})
    return out

# ---------- TipRanks: analyst positioning (1 call) ----------
def tipranks(date):
    URL = "https://mcp.tipranks.com/mcp/"
    Hh = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    def rpc(method, params, id):
        body = {"jsonrpc": "2.0", "id": id, "method": method, "params": params}
        r = requests.post(URL, headers=Hh, params={"apikey": TR}, json=body, timeout=30)
        import re
        m = re.search(r'data: (.+)', r.text)
        return json.loads(m.group(1)) if m else {}
    rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "p", "version": "1"}}, 1)
    res = rpc("tools/call", {"name": "get_investor_sentiment", "arguments": {"ticker": "QQQ"}}, 2)
    txt = " ".join(x.get("text", "") for x in res.get("result", {}).get("content", []) if x.get("type") == "text")
    try:
        j = json.loads(txt); ov = j.get("investorStatsOverview", {})
        return [{"platform": "tipranks", "symbol": "QQQ", "date": date,
                 "sentiment": ov.get("sentiment"), "investorScore": ov.get("investorScore"),
                 "portfoliosHolding": ov.get("portfoliosHoldingStock")}]
    except Exception:
        return [{"platform": "tipranks", "symbol": "QQQ", "date": date, "raw": txt[:200]}]

# ---------- Sent-i-meter: Playwriter scrape (composite + trend) ----------
def sentimeter(date):
    import subprocess
    js = ("const p=state.page; const r=await p.evaluate(()=>{const t=document.body.innerText;"
          "const m=t.match(/Composite Sentiment[\\s\\S]{0,40}?(\\d+)\\s*\\n?\\s*(BULL|BEAR|NEUTRAL)/);"
          "const tr=t.match(/TREND \\(180D\\)\\s*\\n?\\s*(-?\\d+\\.?\\d*)/);"
          "return {composite:m?+m[1]:null,label:m?m[2]:null,trend:tr?+tr[1]:null};});console.log(JSON.stringify(r));")
    try:
        out = subprocess.run(["C:/Users/cosmin/AppData/Roaming/npm/playwriter.cmd","-s","3","-e",js], capture_output=True, text=True, timeout=40, shell=True)
        import re
        m = re.search(r'\{.*\}', out.stdout)
        d = json.loads(m.group(0)) if m else {}
        return [{"platform": "sentimeter", "symbol": "^IXIC", "date": date, **d}]
    except Exception as e:
        return [{"platform": "sentimeter", "symbol": "^IXIC", "date": date, "error": str(e)[:120]}]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--date", default="2026-09-15")
    a = ap.parse_args(); date = a.date
    print(f"PROTOTYPE for {date}\n")
    allrows = []
    for fn in (danelfin, stocktwits, quotelinks, marketaux, tipranks, sentimeter):
        try:
            rows = fn(date); allrows += rows; save(fn.__name__ + ".jsonl", rows)
        except Exception as e:
            print(f"  {fn.__name__} FAILED: {e}")
        time.sleep(1)
    # divergence metric
    df = next((r for r in allrows if r["platform"] == "danelfin"), {})
    st = next((r for r in allrows if r["platform"] == "stocktwits" and r["symbol"] == "QQQ"), {})
    ql = next((r for r in allrows if r["platform"] == "quotelinks"), {})
    tr = next((r for r in allrows if r["platform"] == "tipranks"), {})
    ai = (df.get("scores") or {}).get("sentiment")
    crowd = st.get("bullish_pct"); news = ql.get("avg_score")
    # normalize all to 0..1 before comparing (Danelfin is 1-10)
    ai_n = round(ai/10, 4) if ai is not None else None
    vals = [v for v in (ai_n, crowd, news) if v is not None]
    divergence = round(max(vals) - min(vals), 4) if len(vals) >= 2 else None
    # report
    L = [f"# Sentiment Prototype Report — {date}", "",
         "## Raw metrics", "", "| Platform | Metric | Value |", "|---|---|---|",
         f"| Danelfin | AI sentiment (1-10) | {ai} (norm {ai_n}) |",
         f"| Danelfin | scores | {df.get('scores')} |",
         f"| StockTwits | bullish% (QQQ) | {crowd} (tagged {st.get('tagged')}) |",
         f"| StockTwits | watchlist | {st.get('watchlist_count')} |",
         f"| Quotelinks | avg article score | {news} (n={ql.get('scored')}) |",
         f"| Quotelinks | publishers | {ql.get('publishers')} |",
         f"| TipRanks | analyst sentiment | {tr.get('sentiment')} |",
         f"| Sent-i-meter | composite (^IXIC) | {next((r.get('composite') for r in allrows if r['platform']=='sentimeter'), None)} |", "",
         "## DIVERGENCE (the edge)", "",
         f"**Divergence = {divergence}** (max−min of AI/crowd/news).",
         "High divergence = lenses disagree = signal. Low = consensus.", "",
         "## Marketaux", ""]
    for r in allrows:
        if r["platform"] == "marketaux":
            L.append(f"- {r['mode']}: found={r.get('found')} returned={r.get('returned', r.get('articles'))}")
    (HERE / "REPORT.md").write_text("\n".join(L), encoding="utf-8")
    print(f"\nREPORT.md written. Divergence = {divergence}")

if __name__ == "__main__":
    main()