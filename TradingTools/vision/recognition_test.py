"""recognition_test.py — Targeted vision pattern-recognition test.

A focused alternative to screenshot_and_audit.py. Instead of a free-form
audit, this script gives the model a TARGET LIST of values and asks:

  - Which of these values do you see on the chart, and where?
  - Are any of them inside a colored box (black/yellow/red/green)?
  - What color is the text of the "14.00" label?
  - What do you think these numbers represent (entries, targets, prices, etc.)?

Useful for: validating the model's ability to localise small text in
specific chart regions, and for testing whether the model can match
candidate values against actual on-screen numbers without inventing
matches.

Output: E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading
sessons/live vision/<SESSION_DATE>/<HHMMSS>_recognition_*.{png,json}

Usage:
  venv python vision/recognition_test.py --session-date 2026-08-10
                                         [--target-list "29907.25 29891.25 ..."]
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from io import BytesIO

import win32gui
from PIL import ImageGrab, Image

sys.path.insert(0, os.path.dirname(__file__))
from capture_nt import find_nt_window, bring_to_front  # noqa: E402


LLM_URL = os.environ.get("LLAMA_URL", "http://127.0.0.1:18080/v1/chat/completions")

# Default candidate list — user's test values for 2026-08-10 session.
# Edit --target-list to override on the command line.
DEFAULT_TARGETS = [
    "29907.25", "29891.25", "29877.25", "29872.25", "29847.25", "29940.00",
    "163", "46.85", "2.76", "-8", "-10.76", "22368", "41.08", "10.00", "14.00",
]


def build_prompt(session_date: str, targets: list[str]) -> str:
    target_block = "\n".join(f"  - {t}" for t in targets)
    return f"""You see a single screenshot of a financial trading chart. Image is provided at full native resolution.

TASK: PURE TEXT LOCALIZATION. For each value in the list below, find it (or report it's not there) and report WHERE you found it. Do NOT interpret what the values mean. Do NOT guess the chart layout. Do NOT infer relationships between values.

VALUES TO LOCATE (treat each independently — find each one or report not found):
{target_block}

For EACH value, return ONE JSON object with EXACTLY these fields:

  "value":     the candidate string (echoed back)
  "found":     true OR false (was this exact text rendered somewhere in the image?)
  "where":     short spatial location string, e.g. "right edge vertical strip",
               "left price axis", "top toolbar", "bottom time axis",
               "inside candle area (upper)", "inside candle area (lower)",
               "indicator pane (specify which)", "near a label or annotation"
  "approx_x":  integer, your best estimate of the horizontal pixel coordinate
               where the text STARTS, counted from the LEFT edge of the image
               (0 = leftmost pixel). Use 0 if not found.
  "approx_y":  integer, vertical pixel coordinate of the text BASELINE,
               counted from the TOP edge (0 = topmost pixel). Use 0 if not found.
  "color":     the rendered text color: "white" | "yellow" | "red" | "green" |
               "blue" | "pink" | "black" | "gray" | "other"
  "bg_color":  the background color BEHIND the text, e.g. "white" | "black" |
               "yellow" | "red" | "green" | "transparent" | "other"
  "confidence": "high" (clearly readable) | "medium" (visible but small/blurry) |
                "low" (could be a match, uncertain) | "guess" (no real evidence)

CRITICAL RULES — read carefully:
- Look at the ACTUAL pixels. If the text is not actually rendered, return found=false.
  Do not pattern-match your training data or invent matches.
- "approx_x" and "approx_y" are NOT required to be perfect — give your best
  pixel-level guess. If you cannot localize, set both to 0.
- Image native resolution: ~2172 wide x ~1163 tall. Use that as your coordinate frame.
- For each value, look for an EXACT text match first (including the decimal
  point and trailing zeros). "29907.25" must match "29907.25" exactly —
  do not report it as found if you only see "29907.2" or "907.25".
- If a value appears MULTIPLE times in the image, report the most prominent
  one (largest text or most central position).
- Report all 15 values even if found=false. Do not skip any.

Return STRICT JSON: a top-level array of 15 objects, one per value, in the
same order as the list above. No prose, no markdown, no commentary."""


def call_llm(png_path: str, prompt: str, max_tokens: int = 4000) -> dict:
    with open(png_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode("ascii")
    body = {
        "model": "qwen2.5-vl-7b",
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {
                    "url": f"data:image/png;base64,{img_b64}"
                }},
            ],
        }],
        "max_tokens": max_tokens,
        "temperature": 0.0,
    }
    req = urllib.request.Request(
        LLM_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as r:
        resp = json.loads(r.read().decode("utf-8"))
    elapsed = time.time() - t0
    text = resp["choices"][0]["message"]["content"]
    usage = resp.get("usage", {})
    return {"text": text, "elapsed_s": elapsed, "usage": usage}


def parse_json_strict(text: str) -> tuple[dict | None, str | None]:
    """Return (parsed_dict_or_None, error_message_or_None)."""
    # Strip code fences if present
    s = text.strip()
    if s.startswith("```"):
        first_nl = s.find("\n")
        if first_nl != -1:
            s = s[first_nl + 1 :]
        if s.endswith("```"):
            s = s[:-3]
        s = s.strip()
    try:
        return json.loads(s), None
    except Exception as e:
        # Try to find first { ... last } and parse that
        i, j = s.find("{"), s.rfind("}")
        if i != -1 and j != -1 and j > i:
            try:
                return json.loads(s[i : j + 1]), None
            except Exception as e2:
                return None, f"json.loads failed: {e}; slice: {e2}"
        return None, f"json.loads failed: {e}; no braces found"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session-date", required=True,
                    help="UTC session date YYYY-MM-DD")
    ap.add_argument("--out", default=None,
                    help="output directory (default: live vision/<date>/)")
    ap.add_argument("--no-bring-to-front", action="store_true",
                    help="skip bringing the NT window to front")
    ap.add_argument("--db-anchor", action="store_true",
                    help="after the vision read, cross-check the rightmost bar's "
                         "close against replaydata.duckdb (tolerance 0.25 pts = "
                         "1 NQ tick). Adds db_anchored_bars to the audit when "
                         "the read is in-range.")
    ap.add_argument("--recognition-prompt", action="store_true",
                    help="swap the standard AUDIT_PROMPT for the targeted "
                         "pattern-recognition prompt (find a list of candidate "
                         "values, identify which colored box each lives in, "
                         "report text color, classify what each represents). "
                         "Use --target-list to supply the values to look for.")
    ap.add_argument("--target-list", default=" ".join(DEFAULT_TARGETS),
                    help="space-separated candidate values to search for "
                         "(only used with --recognition-prompt)")
    args = ap.parse_args()

    # Validate session date
    try:
        datetime.strptime(args.session_date, "%Y-%m-%d")
    except ValueError:
        print("ERROR: --session-date must be YYYY-MM-DD", file=sys.stderr)
        return 2

    targets = args.target_list.split()
    if not targets:
        print("ERROR: --target-list is empty", file=sys.stderr)
        return 2

    out_dir = args.out or (
        f"E:/1TradingApp/TradingTools/miniend/TradingWorkflow/"
        f"Trading sessons/live vision/{args.session_date}"
    )
    os.makedirs(out_dir, exist_ok=True)

    # 1. Find + bring NT chart to front
    nt = find_nt_window()
    if not nt:
        print("ERROR: NT8 chart window not found", file=sys.stderr)
        return 3
    # capture_nt.find_nt_window() returns a dict: {hwnd, title, rect}
    hwnd = nt["hwnd"]
    title = nt["title"]
    rect = nt["rect"]
    print(f"[OK] NT window: hwnd={hwnd} title={title!r} rect={rect}")
    if not args.no_bring_to_front:
        try:
            bring_to_front(hwnd)
        except Exception as e:
            print(f"[WARN] bring_to_front failed: {e} (continuing)")
    time.sleep(0.5)

    # 2. Capture at NATIVE resolution
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    img = ImageGrab.grab(bbox=(x0, y0, x1, y1), all_screens=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    raw_path = os.path.join(out_dir, f"{stamp}_UTC_raw.png")
    img.save(raw_path, "PNG", optimize=False)
    print(f"[OK] raw capture: {raw_path}  ({img.size[0]}x{img.size[1]})")

    # 3. Meta
    meta = {
        "session_date": args.session_date,
        "captured_utc": datetime.now(timezone.utc).isoformat(),
        "hwnd": hwnd,
        "title": title,
        "rect": [x0, y0, x1, y1],
        "dims": [img.size[0], img.size[1]],
        "targets": targets,
        "prompt_kind": None,  # filled in below
    }
    meta_path = os.path.join(out_dir, f"{stamp}_UTC_recognition_meta.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(f"[OK] meta: {meta_path}")

    # 4. Build prompt + call LLM
    if args.recognition_prompt:
        prompt = build_prompt(args.session_date, targets)
        prompt_kind = "recognition"
        print(f"[..] recognition mode: prompt={len(prompt)} chars, "
              f"targets={len(targets)}")
    else:
        # Standard production path: import the canonical AUDIT_PROMPT
        # from the live orchestrator. Per memory: single-shot, full
        # native image, no chunks, no downscale, no scope variants.
        try:
            from screenshot_and_audit import AUDIT_PROMPT as STD_PROMPT
        except Exception as e:
            print(f"ERROR: could not import AUDIT_PROMPT: {e}", file=sys.stderr)
            return 4
        prompt = STD_PROMPT.replace("{SESSION_DATE}", args.session_date)
        prompt_kind = "standard"
        print(f"[..] standard mode: prompt={len(prompt)} chars")

    meta["prompt_kind"] = prompt_kind
    res = call_llm(raw_path, prompt, max_tokens=4000)
    print(f"[OK] inference: {res['elapsed_s']:.1f}s, "
          f"tokens={res['usage'].get('completion_tokens', '?')}/"
          f"{res['usage'].get('total_tokens', '?')}")

    # 5. Parse JSON
    parsed, parse_err = parse_json_strict(res["text"])

    # 6. Optional DB anchor (replaydata.duckdb cross-check).
    # Only meaningful for the standard AUDIT_PROMPT path; the
    # recognition prompt returns an array of value-locator objects
    # (no timeframe/instrument/black-box fields) so anchor() would
    # always be a no-op there. Skip when we're in recognition mode.
    db_anchor_payload = None
    if args.db_anchor and parsed and prompt_kind == "standard":
        try:
            from db_anchor import anchor as db_anchor_fn
            anchor_input = {
                "rightmost_bar": {
                    "close": (parsed.get("black_box") or "").strip() or None,
                    "bucket_utc": None,
                },
                "timeframe_str": parsed.get("timeframe_str"),
                "instrument": parsed.get("instrument"),
            }
            db_anchor_payload = db_anchor_fn(anchor_input, session_date=args.session_date)
        except Exception as e:
            db_anchor_payload = {"error": str(e)}

    # 7. Audit
    audit = dict(meta)
    audit.update({
        "prompt_chars": len(prompt),
        "llm_elapsed_s": round(res["elapsed_s"], 2),
        "llm_usage": res["usage"],
        "raw_response": res["text"],
        "parsed": parsed,
        "parse_error": parse_err,
        "db_anchor": db_anchor_payload,
    })
    # Filename reflects which prompt was used so the folder stays
    # scannable when you mix modes.
    audit_tag = "recognition" if prompt_kind == "recognition" else "audit"
    audit_path = os.path.join(out_dir, f"{stamp}_UTC_{audit_tag}.json")
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)
    print(f"[OK] audit: {audit_path}")
    if parse_err:
        print(f"[WARN] JSON parse error: {parse_err}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
