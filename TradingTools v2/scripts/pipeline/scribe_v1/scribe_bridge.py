#!/usr/bin/env python3
"""Scribe bridge: hand Hermes deductions to the local Bonsai 27B note clerk.

Flow: Hermes writes a small handoff JSON (deduction + user words + template).
Script sends it to Bonsai with a STABLE system preamble (prefix cache),
receives document-formatted Markdown, and files it into the correct section.
Review cadence: every N handoffs (default 5) prints a REVIEW banner.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

URL = "http://127.0.0.1:8080/v1/chat/completions"
MODEL = "bonsai-2.5-27b"
FINGERPRINT = "b12178"
FOOTER_RE = re.compile(r"^\*(?:Session staged|Session closed|Session in progress|Session DONE)")

# STABLE PREFIX — do not reword once approved. Changing these bytes throws away the KV cache.
SCRIBE_SYSTEM = """You are the SCRIBE for the 1TradingApp NQ practice sessions. You file notes, you do not trade.

HARD RULES (obey exactly):
1. Return ONLY the Markdown block to file. No preamble, no "here is", no code fence around the answer, no questions, no suggestions, no new market analysis.
2. Copy the `template` string from the handoff JSON EXACTLY. Fill only its {{PLACEHOLDER}} slots with values from the JSON. NEVER rename, omit or blank a template field whose value is supplied. Write "N/A" ONLY for a field that is genuinely absent.
   - observation -> "### 🕕 <time> UTC — Observation logged (NO prediction committed)" with Window / Lock / Source / User's read / Locked read / Interpretation.
   - prediction -> "### Prediction #<N> — <time> UTC (<window>)" with Status / Prediction / Entry rationale / Key levels / Scenario / Outcome.
   - trade -> one table row with exactly 6 cells: # | Dir | Entry → Exit | Time | Exit | P&L. No header row.
   - lesson -> "## 📦 Lessons — <date>" then one bullet per item.
3. Copy all numbers, times, prices and rule IDs VERBATIM from the JSON. NEVER recompute, estimate, round or invent.
4. Keep the user's words quoted verbatim as "user's read"; keep deductions as "locked read" with UTC lock and source.
5. Tag interpretations: [supported] / [disproven-by-data] / [subjective-unproven]. Never erase a subjective read; tag it.
6. Format: blank line between sections; GitHub pipes; prices with commas; UTC only; no emoji except 🕕 in the observation header.
7. If a required trade field is missing output exactly: BLOCKED: <missing field> and nothing else.
8. Do not write to disk. Do not run tools. Return Markdown only.
--- END SHARED PREAMBLE ---"""


def probe() -> bool:
    req = urllib.request.Request(
        URL,
        data=json.dumps({
            "model": MODEL,
            "messages": [{"role": "user", "content": "say OK"}],
            "max_tokens": 8, "temperature": 0.2,
        }).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        body = json.load(r)
    ok = body.get("choices", [{}])[0].get("message", {}).get("content", "").strip() == "OK"
    fp = body.get("system_fingerprint", "")
    print(f"probe: ok={ok} fingerprint={fp} ({'correct fork' if fp.startswith(FINGERPRINT) else 'WRONG BINARY'})")
    return ok and fp.startswith(FINGERPRINT)


def scribe(handoff: dict) -> tuple[str, int]:
    """Send handoff to Bonsai; return (Markdown block, cached prompt tokens)."""
    user = json.dumps(handoff, ensure_ascii=False, indent=1)
    req = urllib.request.Request(
        URL,
        data=json.dumps({
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SCRIBE_SYSTEM},
                {"role": "user", "content": user},
            ],
            "max_tokens": 1600, "temperature": 0.2,
            "chat_template_kwargs": {"enable_thinking": False},
        }).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        body = json.load(r)
    fp = body.get("system_fingerprint", "")
    if not fp.startswith(FINGERPRINT):
        raise RuntimeError(f"wrong server binary: {fp}")
    content = body.get("choices", [{}])[0].get("message", {}).get("content", "")
    if not content.strip():
        raise RuntimeError("empty answer (silent length cap) — retry with higher budget")
    if content.strip().startswith("BLOCKED:"):
        raise RuntimeError(content.strip())
    usage = body.get("usage", {})
    cached = usage.get("prompt_tokens_details", {}).get("cached_tokens", 0)
    print(f"receipt: {usage.get('completion_tokens', '?')} out tokens, {cached} cached prompt tokens")
    return content.strip(), cached


def file_block(session: Path, block: str, kind: str) -> str:
    """Insert block into the correct section; keep footer last. Returns placement name."""
    text = session.read_text(encoding="utf-8") if session.exists() else "# Session log\n"
    if not text.endswith("\n"):
        text += "\n"
    lines = text.splitlines(keepends=True)
    footer_i = next((i for i, l in enumerate(lines) if FOOTER_RE.match(l)), len(lines))
    head, foot = lines[:footer_i], lines[footer_i:]

    placed = None
    if kind == "trade":
        sec = next((i for i, l in enumerate(head) if l.strip() == "## 📊 Trades"), None)
        if sec is not None:
            j = sec + 1
            while j < len(head) and (not head[j].strip() or head[j].startswith("*No trades")
                                     or head[j].startswith("|")):
                j += 1
            head = head[:j] + [block + "\n"] + head[j:]
            placed = "Trades table"
    elif kind == "prediction":
        sec = next((i for i, l in enumerate(head) if l.strip() == "## 🎯 Predictions"), None)
        if sec is not None:
            j = sec + 1
            while j < len(head) and (not head[j].strip() or head[j].startswith("*None yet")):
                j += 1
            head = head[:j] + [block + "\n\n"] + head[j:]
            placed = "Predictions"
    if placed is None:
        head = [l for l in head if l.strip()] + [block, ""]
        placed = "before footer"

    session.write_text("".join(head).rstrip("\n") + "\n\n" + "".join(foot).lstrip("\n"), encoding="utf-8")
    print(f"filed {len(block)} chars into [{placed}] -> {session}")
    return placed


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--handoff")
    p.add_argument("--session")
    p.add_argument("--probe", action="store_true")
    p.add_argument("--review-every", type=int, default=5)
    p.add_argument("--count", type=int, default=1)
    a = p.parse_args()
    if a.probe:
        return 0 if probe() else 1
    if not a.handoff or not a.session:
        p.error("--handoff and --session are required")
    handoff = json.loads(Path(a.handoff).read_text(encoding="utf-8"))
    for k in ("date", "kind", "deduction", "template"):
        if k not in handoff:
            p.error(f"handoff missing key: {k}")
    if handoff["kind"] not in ("observation", "prediction", "trade", "lesson"):
        p.error(f"unknown kind: {handoff['kind']}")
    block, _ = scribe(handoff)
    file_block(Path(a.session), block, handoff["kind"])
    if a.count % a.review_every == 0:
        print(f"🔍 REVIEW DUE — handoff #{a.count} (every {a.review_every})")
    else:
        print(f"filed #{a.count} — next human review at #{((a.count // a.review_every) + 1) * a.review_every}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
