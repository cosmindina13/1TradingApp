"""StockTwits retry + honest-label tests. No network."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import prototype as P          # noqa: E402
import run_daily as R          # noqa: E402


class _Resp:
    def __init__(self, code, payload=None):
        self.status_code = code
        self._p = payload or {}
    def json(self):
        return self._p


def test_retry_recovers_from_transient_403(monkeypatch):
    calls = {"n": 0}
    def fake_get(url, headers=None, timeout=None):
        calls["n"] += 1
        return _Resp(403) if calls["n"] < 3 else _Resp(200, {"messages": []})
    monkeypatch.setattr(P.requests, "get", fake_get)
    monkeypatch.setattr(P.time, "sleep", lambda s: None)
    obj, err = P._st_get("QQQ")
    assert err is None and calls["n"] == 3


def test_permanent_403_reports_the_code(monkeypatch):
    monkeypatch.setattr(P.requests, "get", lambda *a, **k: _Resp(403))
    monkeypatch.setattr(P.time, "sleep", lambda s: None)
    obj, err = P._st_get("QQQ")
    assert obj is None and err == "HTTP 403"


def test_non_transient_404_does_not_retry(monkeypatch):
    calls = {"n": 0}
    def fake_get(url, headers=None, timeout=None):
        calls["n"] += 1
        return _Resp(404)
    monkeypatch.setattr(P.requests, "get", fake_get)
    monkeypatch.setattr(P.time, "sleep", lambda s: None)
    obj, err = P._st_get("QQQ")
    assert err == "HTTP 404" and calls["n"] == 1


def test_crowd_label_distinguishes_the_three_facts():
    assert "UNAVAILABLE" in R._crowd_label({"error": "HTTP 403"})
    assert "LOW_SAMPLE" in R._crowd_label({"tagged": 1})
    assert R._crowd_label({"tagged": 9, "bullish_pct": 0.6667}) == "0.6667 (9 tagged)"
    assert "UNAVAILABLE" in R._crowd_label({})


def test_report_flags_a_missing_lens():
    rows = [{"platform": "danelfin", "symbol": "QQQ", "scores": {"sentiment": 9}},
            {"platform": "stocktwits", "symbol": "QQQ", "error": "HTTP 403"},
            {"platform": "quotelinks", "symbol": "QQQ", "avg_score": 0.03, "scored": 50},
            {"platform": "tipranks", "symbol": "QQQ", "sentiment": "VeryNegative"}]
    p, derived = R.write_report("2026-11-25", rows, [("x", "OK", 1, 0.1)])
    txt = Path(p).read_text(encoding="utf-8")
    assert "UNAVAILABLE (HTTP 403)" in txt
    assert "2-lens" in txt or "MISSING" in txt
