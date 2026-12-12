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
# StockTwits publishes no rate-limit headers, so a transient 403/429 is the only
# signal. Measured 2026-11-25: 12 rapid requests all 200 -> the limit is NOT
# per-second, so no blanket sleep. Retry only on failure, with backoff.
ST_RETRIES = (2, 5, 15)  # seconds between attempts (3 retries = 4 tries max)


def _st_get(sym, timeout=20):
    """GET one symbol stream, retrying transient blocks. Returns (obj, error)."""
    last = None
    for attempt in range(len(ST_RETRIES) + 1):
        try:
            r = requests.get(f"https://api.stocktwits.com/api/2/streams/symbol/{sym}.json",
                             headers=H, timeout=timeout)
            if r.status_code == 200:
                return r.json(), None
            last = f"HTTP {r.status_code}"
            # 403/429 = transient block; anything else is a real answer, stop.
            if r.status_code not in (403, 429):
                return None, last
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:60]}"
        if attempt < len(ST_RETRIES):
            time.sleep(ST_RETRIES[attempt])
    return None, last


def stocktwits(date):
    out = []
    for sym in ["QQQ", "NDX", "SPY"]:
        j, err = _st_get(sym)
        if err is not None:
            # Loud, not silent: an empty list used to read as "no chatter".
            out.append({"platform": "stocktwits", "symbol": sym, "date": date,
                        "error": err})
            continue
        msgs = j.get("messages", [])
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

# ---------- Marketaux: FULL daily sweep (all readable articles, paged) ----------
def _ma_page(params, page):
    params = dict(params); params["page"] = page
    r = requests.get("https://api.marketaux.com/v1/news/all", params=params, timeout=30)
    return r

def _ma_full(base_params, max_pages=34):
    """Page through all articles (3/call) up to max_pages. Returns (articles, calls, found)."""
    arts = []; calls = 0; found = 0
    for pg in range(1, max_pages + 1):
        r = _ma_page(base_params, pg); calls += 1
        if r.status_code != 200:
            break
        d = r.json(); found = d.get("meta", {}).get("found", found)
        batch = d.get("data", [])
        arts.extend(batch)
        if len(batch) < 3:
            break
    return arts, calls, found

def marketaux(date):
    out = []
    # 1) FULL index sweep — all readable index news (entity_types=index + match80)
    arts, calls, found = _ma_full({
        "api_token": MK, "must_have_entities": "true", "entity_types": "index",
        "min_match_score": 80, "published_after": date, "language": "en", "limit": 3})
    idx_scores = [e.get("sentiment_score") for a in arts for e in a.get("entities", []) if e.get("sentiment_score") is not None]
    out.append({"platform": "marketaux", "mode": "index_pulse", "date": date,
                "found": found, "returned": len(arts), "calls": calls,
                "avg_sentiment": round(sum(idx_scores)/len(idx_scores), 4) if idx_scores else None})
    # 2) FULL QQQ provenance — all readable QQQ articles
    arts, calls2, found2 = _ma_full({
        "api_token": MK, "symbols": "QQQ", "min_match_score": 80, "filter_entities": "true",
        "published_after": date, "language": "en", "limit": 3})
    prov = [{"title": a["title"][:80], "source": a.get("source"),
             "entities": [(e.get("symbol"), e.get("sentiment_score")) for e in a.get("entities", [])]}
            for a in arts]
    out.append({"platform": "marketaux", "mode": "provenance", "date": date,
                "found": found2, "returned": len(arts), "calls": calls2, "articles": prov})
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
SENTIMETER_URL = "https://sent-i-meter.com/asset/QQQ"
PW = "C:/Users/cosmin/AppData/Roaming/npm/playwriter.cmd"


def pw_session():
    """Return a live playwriter session id, creating one if none exists.

    The old code hard-coded `-s 3` and never navigated, so it silently
    returned None whenever session 3 was absent or parked on the wrong page.
    """
    import re
    import subprocess

    def run(args, t=60):
        return subprocess.run(["npx", "playwriter", *args], capture_output=True,
                              text=True, timeout=t, shell=True)

    out = run(["session", "list"])
    m = re.search(r"Session\s+(\d+)\s+created|^\s*(\d+)\s", out.stdout, re.M)
    ids = re.findall(r"Session\s+(\d+)", out.stdout) or re.findall(r"^\s*(\d+)\s+\S", out.stdout, re.M)
    if ids:
        return ids[-1]
    # none -> create one against Chrome (Brave has no signed-in profile)
    new = run(["session", "new", "--browser", "install:Chrome:1uglrip4sv587"], t=120)
    m2 = re.search(r"Session\s+(\d+)\s+created", new.stdout)
    if m2:
        return m2.group(1)
    raise RuntimeError("could not create a playwriter session")


def sentimeter(date):
    # Direct API first (found 2026-12-10 by inspecting the site's JS bundle
    # main.*.js: Co.get("/sentiment/asset/"+symbol) on base
    # https://sent-i-meter.com/api). Proven live:
    # GET /api/sentiment/asset/QQQ -> 200 {composite,label,components,quote,headlines}
    # The page's 180D trend is client-side localStorage history (gmsm_trend_v1),
    # not server data; our DuckDB daily log is the trend source. The Playwriter
    # scrape below remains as fallback only.
    try:
        r = requests.get("https://sent-i-meter.com/api/sentiment/asset/QQQ",
                         headers={"User-Agent": "sentiment-daily/1.0",
                                  "Accept": "application/json"}, timeout=30)
        if r.status_code == 200:
            d = r.json()
            if d.get("composite") is not None:
                comps = {k: v.get("score") for k, v in (d.get("components") or {}).items()
                         if isinstance(v, dict)}
                return [{"platform": "sentimeter", "symbol": "QQQ", "date": date,
                         "composite": d.get("composite"), "label": d.get("label"),
                         "trend": None, "components": comps, "source": "api_direct"}]
    except Exception:
        pass
    import subprocess
    js = ("const p=state.page;"
          f"await p.goto({json.dumps(SENTIMETER_URL)},{{waitUntil:'domcontentloaded',timeout:45000}});"
          "await p.waitForTimeout(5000);"
          "const r=await p.evaluate(()=>{const t=document.body.innerText;"
          "const m=t.match(/Composite Sentiment[\\s\\S]{0,60}?(\\d+)\\s*\\n?\\s*(BULL|BEAR|NEUTRAL)/i);"
          "const tr=t.match(/TREND\\s*\\(180D\\)\\s*\\n?\\s*(-?\\d+\\.?\\d*)/i);"
          "return {composite:m?+m[1]:null,label:m?m[2]:null,trend:tr?+tr[1]:null};});"
          "console.log(JSON.stringify(r));")
    try:
        sid = pw_session()
        out = subprocess.run([PW, "-s", sid, "-e", js], capture_output=True, text=True,
                             timeout=90, shell=True)
        import re
        m = re.search(r'\{.*\}', out.stdout)
        d = json.loads(m.group(0)) if m else {}
        if d.get("composite") is None:
            d["error"] = "regex did not match page text"
        return [{"platform": "sentimeter", "symbol": "QQQ", "date": date, **d}]
    except Exception as e:
        return [{"platform": "sentimeter", "symbol": "QQQ", "date": date, "error": str(e)[:120]}]
