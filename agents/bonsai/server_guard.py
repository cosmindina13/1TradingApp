#!/usr/bin/env python3
"""Bonsai server guard — the only reliable output cap + a GPU watchdog.

WHY THIS EXISTS (measured 2026-12-05)
    llama-server's `--n-predict` flag is IGNORED on /v1/chat/completions.
    A client asking max_tokens=999999 ran 9,861 tokens to EOS. On the GPU side
    that is minutes of 90%+ utilization with nobody waiting for it, because
    killing the worker does NOT cancel the generation.

    `--n-predict` IS honoured on the native /completion endpoint, so we do not
    proxy the request path: we cap by (1) telling every caller a ceiling and
    (2) killing a generation that outlives its usefulness.

USAGE
    python agents/bonsai/server_guard.py --watch          # watchdog (recommended)
    python agents/bonsai/server_guard.py --probe          # show current state
    python agents/bonsai/server_guard.py --stop           # stop the server now

The watchdog is safe by design: it only stops llama-server, never Hermes.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

HOST, PORT = "127.0.0.1", 8080

#: A single generation older than this is almost certainly runaway. A warm 3.5K-token
#: decode at ~95 tok/s takes ~38 s; the 9,861-token runaway took 75 s. 300 s is generous
#: for legit long-form work and far below "burning the card all night".
MAX_GEN_SECONDS = 300
#: Stop a generation that has produced no new tokens for this long.
STALL_SECONDS = 120


def _get(path: str, timeout: float = 3.0):
    with urllib.request.urlopen(f"http://{HOST}:{PORT}{path}", timeout=timeout) as r:
        return json.load(r)


def server_up() -> bool:
    try:
        _get("/health", timeout=2.0)
        return True
    except (urllib.error.URLError, OSError, ValueError):
        return False


def slot_state() -> dict:
    """Live per-slot state. llama.cpp reports n_past/n_prompt_tokens; a moving
    n_past between two polls means a generation is in flight."""
    try:
        slots = _get("/slots")
        return slots[0] if slots else {}
    except Exception:
        return {}


def gpu_util() -> int:
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10).stdout.strip().splitlines()
        return int(out[0]) if out else 0
    except Exception:
        return 0


def stop_server() -> None:
    print("stopping llama-server (this is the ONLY thing that aborts a generation)…")
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Stop-Process -Name llama-server -Force -ErrorAction SilentlyContinue"],
                   capture_output=True, timeout=30)
    # prove it
    for _ in range(10):
        if not server_up():
            print("  server is down.")
            return
        time.sleep(1)
    print("  WARNING: still answering on /health after the stop.")


def probe() -> int:
    up = server_up()
    print(f"server :{'UP' if up else 'DOWN'} on {HOST}:{PORT}")
    print(f"gpu    : {gpu_util()}% util")
    if up:
        s = slot_state()
        nt = (s.get("next_token") or [{}])[0]
        print(f"slot   : n_ctx={s.get('n_ctx')} busy={s.get('is_processing')} "
              f"task={s.get('id_task')} n_decoded={nt.get('n_decoded')} "
              f"n_remain={nt.get('n_remain')}")
    return 0 if up else 2


def watch(max_seconds: int = MAX_GEN_SECONDS) -> int:
    """Poll /slots; stop the server when one generation outlives max_seconds or stalls."""
    if not server_up():
        print("server is down — nothing to watch.")
        return 2
    print(f"watching (cap {max_seconds}s per generation, {STALL_SECONDS}s stall detection)")
    task_id = None
    started = None
    last_decoded = 0
    last_progress = None
    try:
        while True:
            s = slot_state()
            busy = s.get("is_processing")
            cur_task = s.get("id_task")
            nt = (s.get("next_token") or [{}])[0]
            decoded = nt.get("n_decoded") or 0
            util = gpu_util()
            now = time.time()

            if busy:
                if cur_task != task_id:          # a new generation started
                    task_id, started = cur_task, now
                    last_decoded, last_progress = 0, now
                if decoded > last_decoded:       # tokens are flowing
                    last_decoded, last_progress = decoded, now
                age = round(now - started)
                stalled = round(now - last_progress)
                print(f"\r task={cur_task} decoded={decoded} age={age}s "
                      f"stalled={stalled}s gpu={util}%   ", end="", flush=True)

                if age > max_seconds:
                    print(f"\nRUNAWAY: generation alive {age}s > {max_seconds}s "
                          f"({decoded} tokens, gpu {util}%).")
                    stop_server()
                    return 1
                if stalled > STALL_SECONDS:
                    print(f"\nSTALLED: no new tokens for {stalled}s at {decoded} tokens "
                          f"(gpu {util}%) — abandoned generation.")
                    stop_server()
                    return 1
            else:
                if task_id is not None:          # just went idle
                    print(f"\r task={task_id} finished after {round(now - started)}s "
                          f"({last_decoded} tokens) — idle.              ")
                task_id = started = None
                last_decoded = 0
                last_progress = None
                print(f"\r idle  gpu={util}%   ", end="", flush=True)

            time.sleep(2)
    except KeyboardInterrupt:
        print("\nwatch stopped by user (server left running).")
        return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--watch", action="store_true", help="run the watchdog")
    ap.add_argument("--probe", action="store_true", help="print current state")
    ap.add_argument("--stop", action="store_true", help="stop the server now")
    ap.add_argument("--max-seconds", type=int, default=MAX_GEN_SECONDS)
    a = ap.parse_args(argv)

    if a.stop:
        stop_server()
        return 0
    if a.probe:
        return probe()
    if a.watch:
        return watch(a.max_seconds)
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
