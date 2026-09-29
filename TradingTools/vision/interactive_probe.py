"""interactive_probe.py — REPL conversation against the local Qwen2.5-VL vision model.

Give it one captured chart PNG, then chat back-and-forth with the model,
ONE problem at a time. No batch, no JSON schema — free-form Q&A. The image
is attached once and stays in the conversation context the whole time.

Think of it as: you == interrogator, the model == one stubborn witness you
get to keep poking until the story makes sense.

Usage:
    venv python vision/interactive_probe.py --image <path.png>
        [--image-alias 'NQ SEP26']     # optional: what to call the chart in the prompt
        [--green-biased]               # prime the model to hunt the green target box honestly
        [--out session.txt]            # optional: append transcript to a text file

Type your question, hit enter, read the answer, keep going. Type:
    quit / exit / q   -> leave
    image PATH        -> swap the attached image mid-session (re-attaches at round N)
    help              -> this list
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

LLM_URL = os.environ.get("LLAMA_URL", "http://127.0.0.1:18080/v1/chat/completions")

# Default system framing. Kept keyed so --green-biased can layer on top.
BASE_SYSTEM = """You are looking at ONE screenshot of a financial trading chart \
(NinjaTrader, trading instrument). Answer fluently and directly in plain \
sentences — NO JSON format, no bullet scaffolding unless asked.

Rules you follow on EVERY answer:
- Read the ACTUAL pixels. Never fabricate a value, color, or box that is not \
really on the chart. If something is not clearly visible, say so plainly.
- Distinguish "the color of a box/panel's background" from "the color of the \
text drawn on top of it." The digits are usually a CONTRASTING color to the \
panel they sit in (e.g. white text on a red panel, black text on a yellow \
panel). Name both explicitly when you report a colored panel.
- When asked where something is, describe its region (toolbar / price axis \
left or right / candle pane / a specific indicator sub-pane / a colored panel \
on the right strip / bottom time axis) and, if useful, roughly where vertically \
(top, middle, bottom).
- You may answer follow-up questions using your earlier reading of the same \
image. If a later question changes your mind about something you already said, \
say so instead of silently contradicting yourself.
"""

GREEN_BIAS_SYSTEM = (
    "\nGREEN TARGET BOX HUNT (this session is focused on finding it honestly):\n"
    "- A green box/panel on the right strip holds the target/take-profit price. "
    "A green box MAY be present. If you see one, describe it. "
    "If you do NOT see one, say clearly that you do not see a green box — never "
    "invent one just because a green target would be plausible.\n"
    "- Green panels are easy to mistake for another color (calling a real green "
    "box 'yellow' or 'blue') or to fixate on. When you claim a green box exists, "
    "double-check it is genuinely the panel background that is green, and report "
    "both the panel background color and the text color inside it."
)


def image_data_uri(path: str) -> str:
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_messages(image_path: str, image_alias: str, history: list, system: str):
    """history = list of [user_text, assistant_text] pairs from prior rounds.

    The image is attached to the CURRENT (latest) user question, NOT buried at
    message[0]. Prior rounds play back as plain text BEFORE the question. This
    keeps the image adjacent to whatever was just asked, so the model reliably
    sees the chart when it answers instead of treating the question as text-only.
    """
    user_msgs = [{"role": "system", "content": system}]
    # prior rounds as plain text, image-free
    for u, a in history:
        user_msgs.append({"role": "user", "content": u})
        user_msgs.append({"role": "assistant", "content": a})
    # current question gets the image attached directly
    content = [
        {"type": "text",
         "text": f"This is the chart ({image_alias or os.path.basename(image_path)}): "
                 "the attached image. Answer my question about THIS chart."},
        {"type": "image_url", "image_url": {"url": image_data_uri(image_path)}},
    ]
    user_msgs.append({"role": "user", "content": content})
    return user_msgs


def chat(image_path: str, image_alias: str, history: list, system: str) -> tuple[str, float, dict]:
    payload = {
        "model": "qwen2.5-vl-7b",
        "messages": build_messages(image_path, image_alias, history, system),
        "max_tokens": 4000,
        "temperature": 0.2,
    }
    req = urllib.request.Request(
        LLM_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        resp = json.loads(r.read().decode("utf-8"))
    elapsed = time.time() - t0
    text = resp["choices"][0]["message"]["content"].strip()
    return text, elapsed, resp.get("usage", {})


def chat_no_image(user_text: str, history: list, system: str) -> tuple[str, float, dict]:
    """Text-only chat when no chart is attached (e.g. a connection/ping check)."""
    msgs = [{"role": "system", "content": system}]
    msgs.append({"role": "user", "content": user_text})
    for u, a in history:
        msgs.append({"role": "user", "content": u})
        msgs.append({"role": "assistant", "content": a})
    payload = {
        "model": "qwen2.5-vl-7b",
        "messages": msgs,
        "max_tokens": 4000,
        "temperature": 0.2,
    }
    req = urllib.request.Request(
        LLM_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        resp = json.loads(r.read().decode("utf-8"))
    elapsed = time.time() - t0
    text = resp["choices"][0]["message"]["content"].strip()
    return text, elapsed, resp.get("usage", {})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--image", default=None,
                    help="path to a captured chart PNG. OPTIONAL now — you can attach "
                         "one later in the REPL with: image <PATH>")
    ap.add_argument("--image-alias", default=None)
    ap.add_argument("--green-biased", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    def resolve(raw: str) -> str:
        image_path = os.path.abspath(raw)
        # Normalize MSYS-style /e/... -> E:\... so bash users aren't forced to type
        # native backslash paths. Windows Python won't understand /e/...:
        # os.path.abspath('/e/...') already mangled it toward C:\e\..., so check the RAW arg.
        if not os.path.isfile(image_path):
            clean = raw
            if raw.startswith("/") and raw[1:2].isalpha() and raw[2:3] in ("/", "\\"):
                clean = raw[1] + ":" + raw[2:].replace("/", "\\")
            if os.path.isfile(clean):
                image_path = clean
        return image_path

    image_path = None
    if args.image:
        image_path = resolve(args.image)
        if not os.path.isfile(image_path):
            print(f"ERROR: image not found: {args.image} (= {image_path})", file=sys.stderr)
            return 2

    system = BASE_SYSTEM
    if args.green_biased:
        system += GREEN_BIAS_SYSTEM
        print("[green-biased] prompt tuned to hunt the green target box honestly.")

    history = []
    out_fh = open(args.out, "a", encoding="utf-8") if args.out else None
    transcript = [f"=== interactive_probe {datetime.now(timezone.utc).isoformat()} ===",
                  f"image: {image_path or '(none yet)'}", f"image_alias: {args.image_alias}", ""]

    def tick(mark: str):
        print(f"\n{mark} [{datetime.now(timezone.utc).strftime('%H:%M:%S')} UTC]", flush=True)

    print("=== interactive_probe — chat with the vision model ===")
    print(f"  image : {image_path or '(none attached)'}")
    print("  type your question, 'quit' to leave, 'image PATH' to attach/swap the chart, 'help' for commands\n")

    try:
        while True:
            try:
                user = input("you   > ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n(EOF) bye.")
                break
            if not user:
                continue
            low = user.lower()
            if low in ("quit", "quit()", "exit", "exit()", "q"):
                print("bye. 🦝")
                break
            if low in ("help", "?"):
                print("  quit / exit / q  -> leave\n"
                      "  image PATH       -> attach/swap the image (next round uses it)\n"
                      "  help             -> this list")
                continue
            if low.startswith("image "):
                newp = user[6:].strip()
                newp = resolve(newp)
                if not os.path.isfile(newp):
                    print(f"  ERROR: not a file: {newp}")
                    continue
                image_path = newp
                # keep transcript of the swap but don't reset conversation history — the
                # model gets the old history + a new image in the next round's system msg.
                print(f"  -> image attached/swapped to: {image_path}")
                continue

            if not image_path or not os.path.isfile(image_path):
                # No chart attached yet — but a connection/ping-style message ("are you live?")
                # should get a normal reply, not the "attach an image" block. Send it as a
                # text-only pass-through so the user can confirm the pipeline is talking.
                lowq = low
                connection_intents = (
                    "are you live", "are you there", "you live", "you there",
                    "are you online", "still there", "hello", "hi", "yo",
                    "ping", "can you hear me", "test", "call test", "connection",
                    "is the server", "is the model", "awake", "alive",
                )
                if any(k in lowq for k in connection_intents):
                    tick("model")
                    try:
                        text, el, usage = chat_no_image(user, history, system)
                    except Exception as e:
                        print(f"  ERROR: {e}")
                        print("  (is llama-server running? check: curl http://127.0.0.1:18080/health)")
                        continue
                    print(f"model  > {text}")
                    tok = usage.get("total_tokens", "?")
                    print(f"[tokens: {tok} | {el:.1f}s]")
                    if out_fh:
                        out_fh.write(f"Q: {user}\nA: {text}\n")
                        out_fh.flush()
                    history.append([user, text])
                    if len(history) > 20:
                        history = history[-20:]
                    continue
                print("  No image attached yet. Attach one first with:  image <PATH>")
                continue

            tick("model")
            try:
                text, el, usage = chat(image_path, args.image_alias, history, system)
            except Exception as e:
                print(f"  ERROR: {e}")
                print("  (is llama-server running? check: curl http://127.0.0.1:18080/health)")
                continue

            print(f"model  > {text}")
            tok = usage.get("total_tokens", "?")
            print(f"[tokens: {tok} | {el:.1f}s]")

            if out_fh:
                out_fh.write(f"Q: {user}\nA: {text}\n")
                out_fh.flush()
            history.append([user, text])
            # keep memory bounded — 20 rounds is plenty of context
            if len(history) > 20:
                history = history[-20:]
    finally:
        if out_fh:
            out_fh.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())