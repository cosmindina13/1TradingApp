#!/usr/bin/env python3
"""Dispatch a task to Bonsai, starting llama-server first if it is not up.

Why this exists: `hermes -z --provider bonsai` fails with a connection error if the local
server is not running, and "start the server" is a 12-flag command nobody remembers. This
wrapper probes :8080, starts the server when needed, waits for readiness, then runs a FULL
Hermes agent on the local model (all tools, optional skills) and returns its exit code.

Usage
    python agents/bonsai/dispatch_bonsai.py --check
    python agents/bonsai/dispatch_bonsai.py "Reproduce the failing test and report the diff"
    python agents/bonsai/dispatch_bonsai.py --skills project-structure --tools file,terminal "..."
    python agents/bonsai/dispatch_bonsai.py --no-start "..."      # fail fast, do not launch
    python agents/bonsai/dispatch_bonsai.py --dry-run "..."       # print, touch nothing

Exit codes: 0 task ran (server was up or got started) · 2 server unavailable and --no-start
            · 3 server failed to become ready · otherwise the hermes exit code.

Test hook: set BONSAI_SERVER_CMD to override the launch command (used to prove the
start-and-wait path without loading the 27B into VRAM).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8080
MODEL = "bonsai-2.5-27b"
DEMO_DIR = Path("E:/models/Bonsai-demo")
GGUF = DEMO_DIR / "models" / "bonsai25-gguf" / "27B" / "Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf"
#: Byte-identical preamble prepended to every --task-file brief (prompt-cache prefix reuse).
PREAMBLE = "E:/1TradingApp/TradingTools v2/_plan/briefs/_PREAMBLE.md"
SHARED_PREAMBLE_MARK = "# BONSAI WORKER — SHARED PREAMBLE"
SERVER_EXE = DEMO_DIR / "bin" / "cuda" / "llama-server.exe"
LOG = Path(os.environ.get("TMPDIR", os.environ.get("TEMP", "."))) / "bonsai-server.log"


def server_cmd(port: int, profile: str = "thinking") -> list[str]:
    """Measured launch command (2026-12-05). See reference/BONSAI_THINKING-2026-12-05.md §5b.

    ``profile='thinking'`` (default) serves per-request thinking with a 2K thinking cap,
    a 4K client max_tokens floor, and an effort allowlist that turns the template's
    "Unexpected reasoning effort" HTTP 500 into a clean fallback to ``medium``.
    ``profile='bulk'`` is the old trace-hidden config for pure reading/summarising.

    NOTE: ``--n-predict`` is deliberately absent — it is silently IGNORED on
    /v1/chat/completions. Only the client's max_tokens caps generation there.
    """
    override = os.environ.get("BONSAI_SERVER_CMD")
    if override:
        return override.split()
    # Context is env-tunable: BONSAI_CTX wins when set (the shell launcher already
    # honours it; this Python path hardcoded 76800 and silently ignored it).
    ctx = os.environ.get("BONSAI_CTX") or "68000"  # A/B measured 2026-12-11: 68k == 76.8k speed, less VRAM/RAM
    base = [
        str(SERVER_EXE), "-m", str(GGUF),
        "-ngl", "99", "-c", str(ctx), "-fa", "on", "--jinja", "-np", "1",
        "-ctxcp", "4", "-cms", "4096",
        "-b", "512", "-ub", "256",  # canonical peripheral settings (A/B measured 2026-12-11)
        "--spec-type", "draft-mtp", "--spec-draft-n-max", "3", "--spec-draft-p-min", "0.1",
    ]
    if profile == "bulk":
        reasoning = ["--reasoning", "off", "--no-reasoning-preserve",
                     "--reasoning-budget", "0", "--reasoning-format", "none"]
    else:
        reasoning = [
            "--no-reasoning-preserve",
            "--reasoning-format", "deepseek",
            "--reasoning-budget", "2048",
            "--reasoning-max-tokens-floor", "4000",
            "--reasoning-effort-allow", "xhigh,medium,none,low",
            "--reasoning-effort-fallback", "medium",
        ]
    return base + reasoning + [
        "--cache-type-k", "q4_0", "--cache-type-v", "q4_0",
        "--host", HOST, "--port", str(port),
    ]


#: Per-workload request templates. = BONSAI_THINKING-2026-12-05.md §5e.
#:
#: ``max_tokens`` here is ADVISORY — ``hermes -z`` has no --max-tokens flag and Hermes
#: deliberately ignores model.max_tokens / HERMES_MAX_TOKENS / providers.*.max_output_tokens
#: (tests/gateway/test_output_caps_removed.py). The server's
#: ``--reasoning-max-tokens-floor 4000`` is the REAL, unbypassable cap. Use this number to
#: size prompts and to know when to restart with a taller floor, not as a sent value.
#: Verified 2026-12-05: server log shows "max_tokens 2000 raised to 4000" on real dispatches.
WORKLOAD_PROFILES: dict[str, dict] = {
    "bulk":    {"enable_thinking": False, "effort": None,     "think_budget": None, "max_tokens": 1500},
    "read30k": {"enable_thinking": False, "effort": None,     "think_budget": None, "max_tokens": 2000},
    "tool":    {"enable_thinking": True,  "effort": "medium", "think_budget": None, "max_tokens": 2000},
    "analyze": {"enable_thinking": True,  "effort": "medium", "think_budget": None, "max_tokens": 4000},
    "read30k_think": {"enable_thinking": True, "effort": "medium", "think_budget": None, "max_tokens": 6000},
    "plan":    {"enable_thinking": True,  "effort": "xhigh",  "think_budget": None, "max_tokens": 8000},
    "capped":  {"enable_thinking": True,  "effort": "medium", "think_budget": 512,  "max_tokens": 2000},
}
DEFAULT_WORKLOAD = "analyze"


def is_up(port: int, timeout: float = 2.0) -> bool:
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/v1/models", timeout=timeout) as r:
            return r.status == 200
    except (urllib.error.URLError, OSError):
        return False


def start_server(port: int, wait: int, profile: str = "thinking") -> bool:
    cmd = server_cmd(port, profile)
    if not Path(cmd[0]).exists() and not shutil.which(cmd[0]):
        print(f"ERROR: server binary not found: {cmd[0]}", file=sys.stderr)
        return False
    print(f"starting llama-server on :{port} (log: {LOG})", file=sys.stderr)
    flags = 0
    if os.name == "nt":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    with open(LOG, "wb") as lf:
        subprocess.Popen(cmd, cwd=str(DEMO_DIR), stdout=lf, stderr=subprocess.STDOUT,
                         creationflags=flags, close_fds=True)
    t0 = time.time()
    while time.time() - t0 < wait:
        if is_up(port, timeout=1.0):
            print(f"server ready in {time.time() - t0:.0f}s", file=sys.stderr)
            return True
        time.sleep(1.5)
    print(f"ERROR: server not ready after {wait}s — see {LOG}", file=sys.stderr)
    return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", nargs="*", help="the task text (quote it)")
    ap.add_argument("--check", action="store_true", help="report server state and exit")
    ap.add_argument("--task-file", default="",
                    help="read the task text from a FILE (avoids bash mangling quotes)")
    ap.add_argument("--start-only", action="store_true",
                    help="ensure the server is up, then exit (no task)")
    ap.add_argument("--no-start", action="store_true", help="do not launch the server")
    ap.add_argument("--dry-run", action="store_true", help="print the commands, run nothing")
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--wait", type=int, default=240, help="seconds to wait for startup")
    ap.add_argument("--timeout", type=int, default=600, help="seconds for the agent run (default 600: hard ceiling per user instruction; tasks beyond Bonsai's reach go to hy4 or the coordinator)")
    ap.add_argument("--tools", default="file,terminal", help="pin the toolset (default file,terminal)")
    ap.add_argument("--skills", default="", help="comma-separated skills to inject")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--in", dest="workdir", default="E:/1TradingApp")
    ap.add_argument("--workload", default=None, choices=sorted(WORKLOAD_PROFILES),
                    help="per-request thinking/cap template (default: analyze). "
                         "See reference/BONSAI_THINKING-2026-12-05.md §5e")
    ap.add_argument("--server-profile", default="thinking", choices=["thinking", "bulk"],
                    help="launch-flag set used if the server has to be started")
    args = ap.parse_args(argv)

    up = is_up(args.port)
    if args.check:
        print(f"llama-server :{args.port} -> {'UP' if up else 'DOWN'}")
        if not up:
            print("start it with: hermes -z ... is pointless until this runs:")
            print("  " + " ".join(server_cmd(args.port, args.server_profile)))
        return 0 if up else 2

    if args.start_only:
        if up:
            print("server already UP on :%d" % args.port)
            return 0
        return 0 if start_server(args.port, args.wait) else 3

    if not args.task and not args.task_file:
        ap.print_help()
        return 1
    task = " ".join(args.task)
    if args.task_file:
        tf = Path(args.task_file)
        if not tf.is_absolute():
            tf = Path(args.workdir) / tf
        if not tf.exists():
            print(f"ERROR: --task-file not found: {tf}", file=sys.stderr)
            return 1
        task = tf.read_text(encoding="utf-8")
        # OPTION A — shared cache preamble. Every brief gets the SAME leading bytes so
        # llama.cpp can reuse one prompt-cache prefix instead of allocating a new entry
        # per run (measured 26 evictions / ~11 KB entries before this).
        preamble = Path(PREAMBLE)
        if preamble.exists() and not task.startswith(SHARED_PREAMBLE_MARK):
            task = preamble.read_text(encoding="utf-8") + "\n\n" + task

    workload = args.workload or DEFAULT_WORKLOAD
    prof = WORKLOAD_PROFILES[workload]

    # The per-request thinking control. Hermes sends `reasoning_effort: none` when the
    # global config is `none`, so the workload's effort MUST be passed here or the server
    # never sees it. `none` is a valid wire level for this model (measured 2026-12-05).
    effort = prof["effort"] if prof["enable_thinking"] else "none"

    hermes_cmd = [shutil.which("hermes") or "hermes", "-z", task,
                  "--provider", "bonsai", "-m", args.model, "-t", args.tools,
                  "--reasoning", effort,
                  "--in", args.workdir, "--yolo"]
    if args.skills:
        hermes_cmd += ["--skills", args.skills]

    if args.dry_run:
        print("server:", "UP (reuse)" if up else "DOWN (would start)")
        if not up:
            print("start :", " ".join(server_cmd(args.port, args.server_profile)))
        print(f"workload: {workload} -> effort={effort}"
              f" | floor caps generation at 4000 (advisory want {prof['max_tokens']})")
        print("run   :", " ".join(hermes_cmd))
        return 0

    if not up:
        if args.no_start:
            print(f"ERROR: llama-server is not running on :{args.port} and --no-start was given.\n"
                  f"Start it with:\n  " + " ".join(server_cmd(args.port, args.server_profile)), file=sys.stderr)
            return 2
        if not start_server(args.port, args.wait, args.server_profile):
            return 3

    print(f"dispatching to {args.model} (tools={args.tools}"
          + (f", skills={args.skills}" if args.skills else "") + ")", file=sys.stderr)
    r = subprocess.run(hermes_cmd, timeout=args.timeout)
    return r.returncode


if __name__ == "__main__":
    raise SystemExit(main())
