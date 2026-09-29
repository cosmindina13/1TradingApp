"""per_value_probe.py — One focused prompt per candidate value.

recognition_test.py sends a single batched prompt that the model tends
to template-answer (e.g. "right edge vertical strip" for every price).
This script instead sends one tight prompt per value, each with explicit
candidate regions, so the model has to actually look at the image for
each value independently.

Use case: when you have a small list of values you want the model to
find individually, and you want pixel-anchored results for each.

Usage:
  venv python vision/per_value_probe.py --image PATH
                                        --values "v1 v2 v3 ..."
                                        [--mode locate|colorbox|both]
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

LLM_URL = os.environ.get("LLAMA_URL", "http://127.0.0.1:18080/v1/chat/completions")


# Region vocabulary — model picks from these (or "other" with free text).
REGIONS = [
    "top_toolbar",
    "candle_pane_left_price_axis",
    "candle_pane_right_price_axis",
    "candle_pane_inside",
    "candle_pane_horizontal_line_label",
    "candle_pane_trade_marker_text",
    "macd_pane",
    "obv_pane",
    "rsi_pane",
    "vwma_pane",
    "volume_pane",
    "bottom_time_axis",
    "inside_black_box",
    "inside_yellow_box",
    "inside_red_box",
    "inside_green_box",
    "other",
]


def build_locate_prompt(value: str) -> str:
    region_list = "\n".join(f"   - {r}" for r in REGIONS)
    return f"""You see a single screenshot of a financial trading chart at native resolution (~2172 wide x ~1163 tall).

Your ONLY job: find the exact text "{value}" in the image and report where it is.

POSSIBLE LOCATIONS (pick the best one, or use "other"):
{region_list}

CONTEXT HINTS:
- Top toolbar (y=0 to ~50) holds timeframe/instrument labels.
- Candle pane is the largest area, roughly y=50 to y=600. It has a LEFT and RIGHT price axis
  with NQ price tick labels (format like 29907.25, 29891.25).
- Below the candle pane are stacked indicator sub-panes (MACD, OBV, RSI, VWMA, Volume), each
  with its own left-axis scale numbers.
- A "horizontal_line_label" is a price tag drawn at the end of a horizontal reference line
  (like a support/resistance level).
- Trade marker text is the small "Entry @ price" or "Close @ price" label near a candle.
- Colored boxes (black/yellow/red/green) are small panels on the right strip holding live
  trading parameters (current price, entry, stop, target).
- A "position_pnl_overlay" is a small text label on the main candle pane showing the current
  position's tick value (e.g. "14.00") in green when in profit, red when in loss, often
  drawn on or near a colored background.
- Any "text on a colored background" anywhere else on the chart is also valid — describe it
  honestly in the "notes" field even if it doesn't match a category above.

Return STRICT JSON with exactly these fields:
  "value":     "{value}"  (echo back)
  "found":     true OR false
  "region":    one of the region names above, or "other"
  "approx_x":  integer, horizontal pixel coord of the text START (0 = left edge). 0 if not found.
  "approx_y":  integer, vertical pixel coord of the text BASELINE (0 = top edge). 0 if not found.
  "text_color":  the EXACT color you see the digits rendered in. Use a free-form string
                 like "white", "yellow", "red", "green", "blue", "pink", "magenta",
                 "purple", "cyan", "orange", "gray", "black", "lime", "teal", "maroon",
                 or "other" with a short note.
  "bg_color":    the color of pixels BEHIND the text. Same free-form vocabulary as text_color,
                 or "transparent" if the digits sit on the regular chart background.
                 If the text is drawn on a small colored panel, name that panel's color.
  "confidence":  "high" | "medium" | "low" | "guess"
  "notes":       one short sentence — what you actually saw at that location (or "not visible" if found=false)

CRITICAL RULES:
- Look at the ACTUAL pixels. If "{value}" is not actually rendered, return found=false.
- For "29940.00" — if you see a horizontal price line near the top of the chart with that value
  as its label, that is a "candle_pane_horizontal_line_label", NOT an axis tick.
- Be honest about the color. The chart may use ANY color the rendering engine produced —
  purple, cyan, magenta, lime, etc. are all valid. Do not force-fit to a small fixed palette.
- Position P&L overlays (small colored text on the main chart) can be green/red/pink/etc.
  depending on profit/loss state. Name the actual color you see.
- Confidence "high" only if you can clearly read the digits. "low" if you're guessing
  based on context (e.g. value is plausible for the region but you can't see the actual
  text). "guess" if you're just making it up.
- No prose. No markdown. Return JSON only."""


def build_colorbox_prompt(value: str) -> str:
    return f"""You see a single screenshot of a financial trading chart at native resolution (~2172 wide x ~1163 tall).

Your ONLY job: determine if the value "{value}" is rendered INSIDE a small colored price/parameter panel on the chart.

COLORED PANELS — these are small rectangular boxes on the chart, each containing a single
number. The background of the box is a distinct color. Common examples:
  - BLACK box  : current/live price
  - YELLOW box : entry price
  - RED box    : stop loss
  - GREEN box  : target / take-profit
  - PURPLE / CYAN / MAGENTA / ORANGE / etc. : any other colored panel the chart may use
                                                (e.g. position P&L overlay, custom indicator)
  Each panel contains one number rendered in a contrasting color on its background.

POSSIBLE OUTCOMES for "{value}":
  - "not_in_a_panel"  : the value is visible somewhere on the chart but NOT inside any colored panel
  - "black"           : inside a BLACK-background panel
  - "yellow"          : inside a YELLOW-background panel
  - "red"             : inside a RED-background panel
  - "green"           : inside a GREEN-background panel
  - "<other_color>"   : inside a panel of some other color (purple, cyan, magenta, etc.) —
                        report the color you see
  - "not_visible"     : the value cannot be located anywhere on the chart

Return STRICT JSON with exactly:
  "value":          "{value}"
  "panel_location": "not_in_a_panel" | "black" | "yellow" | "red" | "green" |
                    "purple" | "cyan" | "magenta" | "pink" | "orange" | "lime" |
                    "blue" | "not_visible" | (any other free-form color string)
  "panel_bg":       the color of the panel background, free-form (e.g. "black", "red",
                    "purple", "green"). Use "none" if not in a panel.
  "text_color":     the color of the digits themselves, free-form (e.g. "white", "lime",
                    "yellow"). Use "none" if not in a panel.
  "rationale":      one short sentence — how you decided. e.g. "I see a small black panel
                    on the right strip with this number rendered in white."
  "confidence":     "high" | "medium" | "low" | "guess"

CRITICAL RULES:
- A colored panel is a SMALL rectangular area with a SOLID color background, NOT an axis
  tick label. Axis tick labels on the price axis (like 29907.25, 29891.25) are NOT
  inside a colored panel.
- The panel's background is a solid color covering a small area. The number is drawn
  on top, usually in a contrasting color.
- The chart may use ANY color — purple, cyan, magenta, lime, pink, etc. are all valid.
  Do not force-fit your answer to the four "standard" box colors.
- If the chart has no green panel, do NOT say "{value}" is in a green panel just because
  you want to match it to the "obvious" color. Report "not_in_a_panel" or "not_visible".
- No prose. No markdown. Return JSON only."""


def call_llm(png_path: str, prompt: str, max_tokens: int = 600) -> dict:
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
        i, j = s.find("{"), s.rfind("}")
        if i != -1 and j != -1 and j > i:
            try:
                return json.loads(s[i : j + 1]), None
            except Exception as e2:
                return None, f"json.loads failed: {e}; slice: {e2}"
        return None, f"json.loads failed: {e}; no braces found"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True, help="path to a PNG")
    ap.add_argument("--values", required=True,
                    help="space-separated list of values to probe")
    ap.add_argument("--mode", default="both",
                    choices=["locate", "colorbox", "both"],
                    help="which prompts to run for each value")
    ap.add_argument("--out", default=None,
                    help="output JSON path (default: <image>.probe.json)")
    args = ap.parse_args()

    if not os.path.isfile(args.image):
        print(f"ERROR: image not found: {args.image}", file=sys.stderr)
        return 2

    values = args.values.split()
    if not values:
        print("ERROR: --values is empty", file=sys.stderr)
        return 2

    out_path = args.out or (args.image + ".probe.json")
    results = {
        "image": args.image,
        "probed_utc": datetime.now(timezone.utc).isoformat(),
        "values": values,
        "mode": args.mode,
        "results": [],
    }

    for v in values:
        print(f"\n=== probing: {v} ===")
        entry = {"value": v, "locate": None, "colorbox": None}

        if args.mode in ("locate", "both"):
            p = build_locate_prompt(v)
            r = call_llm(args.image, p)
            parsed, perr = parse_json_strict(r["text"])
            entry["locate"] = {
                "raw": r["text"],
                "parsed": parsed,
                "parse_error": perr,
                "elapsed_s": round(r["elapsed_s"], 2),
                "tokens": r["usage"].get("total_tokens", "?"),
            }
            print(f"  locate   : {r['elapsed_s']:.1f}s  "
                  f"found={parsed.get('found') if parsed else '?'}  "
                  f"region={parsed.get('region') if parsed else '?'}")
            if perr:
                print(f"  PARSE ERR: {perr}")

        if args.mode in ("colorbox", "both"):
            p = build_colorbox_prompt(v)
            r = call_llm(args.image, p)
            parsed, perr = parse_json_strict(r["text"])
            entry["colorbox"] = {
                "raw": r["text"],
                "parsed": parsed,
                "parse_error": perr,
                "elapsed_s": round(r["elapsed_s"], 2),
                "tokens": r["usage"].get("total_tokens", "?"),
            }
            cb = parsed or {}
            print(f"  colorbox : {r['elapsed_s']:.1f}s  "
                  f"panel={cb.get('panel_location') or cb.get('box_location') or '?'}  "
                  f"bg={cb.get('panel_bg') or '?'}  "
                  f"text={cb.get('text_color') or '?'}  "
                  f"conf={cb.get('confidence') or '?'}")
            if perr:
                print(f"  PARSE ERR: {perr}")

        results["results"].append(entry)
        # Write incrementally so a crash doesn't lose progress
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)

    print(f"\n[OK] wrote {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
