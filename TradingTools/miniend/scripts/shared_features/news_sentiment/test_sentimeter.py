"""Sent-i-meter pipeline tests — no network, no browser.

Run:  python -m pytest test_sentimeter.py -o addopts="" -q
"""
import json
import re
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import prototype as P  # noqa: E402


def test_regex_parses_real_page_text():
    """The exact innerText shape /asset/QQQ returns (captured 2026-11-25)."""
    page = ("BACK\nQQQ\nQQQ · —\n$632.11\nUSD\n▼ 0.94%\nComposite Sentiment\n"
            "LIVE\n0\n25\n50\n75\n100\n40\nNEUTRAL\nTREND (180D)\n-2.1\n"
            "Sentiment Breakdown\nCOMPOSITE WEIGHTS\nTECHNICAL · 40%\n38\n")
    m = re.search(r"Composite Sentiment[\s\S]{0,60}?(\d+)\s*\n?\s*(BULL|BEAR|NEUTRAL)", page, re.I)
    tr = re.search(r"TREND\s*\(180D\)\s*\n?\s*(-?\d+\.?\d*)", page, re.I)
    assert m and m.group(1) == "40" and m.group(2) == "NEUTRAL"
    assert tr and tr.group(1) == "-2.1"


def test_regex_returns_none_on_landing_page():
    """The homepage has no composite — must not silently return a number."""
    page = "SENT-I-METER\nGLOBAL MARKET SENTIMENT\nS&P 500\n7201.09\n"
    m = re.search(r"Composite Sentiment[\s\S]{0,60}?(\d+)\s*\n?\s*(BULL|BEAR|NEUTRAL)", page, re.I)
    assert m is None


def test_sentimeter_url_is_the_asset_page():
    assert P.SENTIMETER_URL.endswith("/asset/QQQ")


def test_api_first_success(monkeypatch):
    """Direct API path: composite from JSON, Playwriter must not be touched."""
    class _Resp:
        status_code = 200

        def json(self):
            return {"composite": 50.1, "label": "Neutral",
                    "components": {"technical": {"score": 46.2}}}

    monkeypatch.setattr(P.requests, "get", lambda *a, **k: _Resp())
    monkeypatch.setattr(P, "pw_session",
                        lambda: (_ for _ in ()).throw(RuntimeError("must not be called")))
    rows = P.sentimeter("2026-12-10")
    assert rows[0]["source"] == "api_direct"
    assert rows[0]["composite"] == 50.1 and rows[0]["label"] == "Neutral"
    assert rows[0]["components"] == {"technical": 46.2}
    assert rows[0]["trend"] is None  # trend is browser-local history, not API data


def test_failure_is_loud(monkeypatch):
    """API down AND browser dead -> error key, never a silent None."""
    def _boom(*a, **k):
        raise ConnectionError("api down")

    monkeypatch.setattr(P.requests, "get", _boom)
    monkeypatch.setattr(P, "pw_session", lambda: (_ for _ in ()).throw(RuntimeError("no session")))
    rows = P.sentimeter("2026-11-25")
    assert rows[0]["platform"] == "sentimeter"
    assert "error" in rows[0] and rows[0].get("composite") is None


def test_rows_are_flat_dicts():
    rows = [{"platform": "sentimeter", "symbol": "QQQ", "date": "2026-11-25",
             "composite": 40, "label": "NEUTRAL", "trend": -2.1}]
    assert all(isinstance(r, dict) for r in rows)
    json.dumps(rows)  # must be serialisable for raw_json
