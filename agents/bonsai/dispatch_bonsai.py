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
SERVER_EXE = DEMO_DIR / "bin" / "cuda" / "llama-server.exe"
LOG = Path(os.environ.get("TMPDIR", os.environ.get("TEMP", "."))) / "bonsai-server.log"


def server_cmd(port: int) -> list[str]:
    """The measured launch command (runbook §1). q4_0 KV = 90,112 ctx at ~9,588 MiB."""
    override = os.environ.get("BONSAI_SERVER_CMD")
    if override:
        return override.split()
    return [
        str(SERVER_EXE), "-m", str(GGUF),
        "-ngl", "99", "-c", "90112", "-fa", "on", "--jinja", "-np", "1",
        "--spec-type", "draft-mtp", "--spec-draft-n-max", "3", "--spec-draft-p-min", "0.1",
        "--reasoning-budget", "0", "--reasoning-format", "none",
        "--cache-type-k", "q4_0", "--cache-type-v", "q4_0",
        "--host", HOST, "--port", str(port),
    ]


def is_up(port: int, timeout: float = 2.0) -> bool:
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/v1/models", timeout=timeout) as r:
            return r.status == 200
    except (urllib.error.URLError, OSError):
        return False


def start_server(port: int, wait: int) -> bool:
    cmd = server_cmd(port)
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
    ap.add_argument("--start-only", action="store_true",
                    help="ensure the server is up, then exit (no task)")
    ap.add_argument("--no-start", action="store_true", help="do not launch the server")
    ap.add_argument("--dry-run", action="store_true", help="print the commands, run nothing")
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--wait", type=int, default=240, help="seconds to wait for startup")
    ap.add_argument("--timeout", type=int, default=900, help="seconds for the agent run")
    ap.add_argument("--tools", default="file,terminal", help="pin the toolset (default file,terminal)")
    ap.add_argument("--skills", default="", help="comma-separated skills to inject")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--in", dest="workdir", default="E:/1TradingApp")
    args = ap.parse_args(argv)

    up = is_up(args.port)
    if args.check:
        print(f"llama-server :{args.port} -> {'UP' if up else 'DOWN'}")
        if not up:
            print("start it with: hermes -z ... is pointless until this runs:")
            print("  " + " ".join(server_cmd(args.port)))
        return 0 if up else 2

    if args.start_only:
        if up:
            print("server already UP on :%d" % args.port)
            return 0
        return 0 if start_server(args.port, args.wait) else 3

    if not args.task:
        ap.print_help()
        return 1
    task = " ".join(args.task)

    hermes_cmd = [shutil.which("hermes") or "hermes", "-z", task,
                  "--provider", "bonsai", "-m", args.model, "-t", args.tools,
                  "--in", args.workdir, "--yolo"]
    if args.skills:
        hermes_cmd += ["--skills", args.skills]

    if args.dry_run:
        print("server:", "UP (reuse)" if up else "DOWN (would start)")
        if not up:
            print("start :", " ".join(server_cmd(args.port)))
        print("run   :", " ".join(hermes_cmd))
        return 0

    if not up:
        if args.no_start:
            print(f"ERROR: llama-server is not running on :{args.port} and --no-start was given.\n"
                  f"Start it with:\n  " + " ".join(server_cmd(args.port)), file=sys.stderr)
            return 2
        if not start_server(args.port, args.wait):
            return 3

    print(f"dispatching to {args.model} (tools={args.tools}"
          + (f", skills={args.skills}" if args.skills else "") + ")", file=sys.stderr)
    r = subprocess.run(hermes_cmd, timeout=args.timeout)
    return r.returncode


if __name__ == "__main__":
    raise SystemExit(main())
