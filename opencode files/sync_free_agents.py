#!/usr/bin/env python
"""sync_free_agents.py - keep opencode.json's worker roster in step with the LIVE free catalog.

WHY: the Zen `*-free` roster rotates. A slug that disappears leaves a dead pin, and a dead pin
stops `opencode` booting at all (`Model unavailable`). Hand-editing opencode.json every time a
new free model is posted is the bug this script exists to kill.

WHAT it does (idempotent, stdlib only):
  1. runs `opencode models` (the ONLY authority on what exists) and keeps every
     `opencode/*-free` slug PLUS the always-free placeholders in EXTRA_SLUGS
     (`big-pickle`: a stable name for a ROTATING, usually-unreleased model opencode
     uses for blind testing - it is free but carries no `-free` suffix, so a
     suffix-only filter silently loses it)
  2. unpins the flexible ROLE agents (supervisor / traderwork / dex) -> they inherit the
     dispatch model (`--model`, or the top-level default). Supervisor = primary, so `--model`
     picks the whole team's model at launch; a subagent with no pin inherits the primary's.
  3. generates ONE `mode: all` worker agent per live free slug that no role agent already pins,
     so newly posted free models are callable by the supervisor by name with zero hand edits
  4. removes generated agents whose slug left the catalog (dead-pin protection), never touches
     hand-written agents
  5. repairs the top-level `model` if it went stale
  6. regenerates `.opencode/team/WORKERS.md` - the roster the supervisor reads to pick a worker

USAGE
  python "opencode files/sync_free_agents.py"              # apply (backup + atomic write)
  python "opencode files/sync_free_agents.py" --dry-run    # show the plan, write nothing
  python "opencode files/sync_free_agents.py" --check      # exit 1 if config is stale (CI/scheduler)

EXIT: 0 ok | 1 drift (--check) | 2 catalog unavailable (config left UNTOUCHED)
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "opencode.json"
STATE = ROOT / "opencode files" / "free_agents_state.json"
ROSTER = ROOT / ".opencode" / "team" / "WORKERS.md"

# Agents whose model MUST stay open: they inherit the dispatch model.
FLEX_ROLES = ("supervisor", "traderwork", "dex")
# Roles that legitimately pin one specific family (they ARE that family's worker).
PINNED_ROLES = ("glm", "crouton")

# Slugs that are FREE but do NOT carry the `-free` suffix: they must be listed explicitly.
# `big-pickle` is opencode's blind-test placeholder - the public name is stable, the model
# behind it rotates to whatever is not yet released, and it is always free. Suffix-only
# filtering drops it, so an allowlist is the ONLY reliable way to keep it on the team.
EXTRA_SLUGS = ("big-pickle",)

# short name per slug family (slug minus the -free suffix is the fallback)
NAME_MAP = {
    "big-pickle": "pickle",
    "deepseek-v4.1-flash-free": "deepseek",
    "glm-5.3-flash-free": "glm",
    "crouton-alpha-free": "crouton",
    "mimo-v2.6-flash-free": "mimo",
    "pulse-alpha-free": "pulse",
    "beam-free": "beam",
    "flint-40b-free": "flint",
    "nemotron-3.5-lightning-free": "nemotron-lightning",
    "nemotron-3.5-super-vl-free": "nemotron-super-vl",
}

# specialty hints drive both `description` and the generated `system` prompt
HINTS = {
    "pickle": "blind-testing an UNRELEASED model behind a rotating placeholder (behaviour can change without notice)",
    "deepseek": "general reasoning and drafting",
    "glm": "web research and external docs",
    "crouton": "long-context agentic coding and multi-file refactors",
    "mimo": "fast, mechanical edits and precise single-value outputs",
    "pulse": "general reasoning and analysis",
    "beam": "very long context (1M window) and large-document work",
    "flint": "fast, mechanical edits and precise single-value outputs",
    "nemotron-lightning": "fast, mechanical edits and precise single-value outputs",
    "nemotron-super-vl": "vision-language work: reading screenshots and chart images",
}
DEFAULT_HINT = "general-purpose worker tasks"

# Curated quality tiers live in a HAND-WRITTEN doc; the catalog can only say what exists.
NOTES_PATH = ROOT / "opencode files" / "MODEL_NOTES.md"
TIER_LEGEND = {
    "A": "consistently good - default choice",
    "TEMP": "usually very good but TEMPORARY (alpha/stealth) - can vanish",
    "SIT": "situational - only when the specialty matches",
}


def load_notes() -> dict[str, tuple[str, str]]:
    """Parse `| `opencode/<slug>` | TIER | note |` rows from MODEL_NOTES.md."""
    notes: dict[str, tuple[str, str]] = {}
    try:
        text = NOTES_PATH.read_text(encoding="utf-8")
    except OSError:
        return notes
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("| `opencode/"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3:
            continue
        slug = cells[0].strip("`").replace("opencode/", "", 1)
        notes[slug] = (cells[1], cells[2])
    return notes

# preference order when the top-level model has to be repaired
PREFERRED = ("deepseek-v4.1-flash-free", "glm-5.3-flash-free", "crouton-alpha-free",
             "mimo-v2.6-flash-free", "pulse-alpha-free", "beam-free", "flint-40b-free",
             "nemotron-3.5-lightning-free", "nemotron-3.5-super-vl-free")

RETAIN = "Retention boundary: never route real positions, account info, or proprietary trading logic through a *-free model."
CONTRACT = "Your full discipline (PRE-FLIGHT, navigation, literals, reserved final two steps, REVIEW schema) is loaded from `.opencode/team/contract.md` - follow it."


def norm(pin: str) -> str:
    """Accept both a bare slug and a provider-prefixed pin."""
    return pin if pin.startswith("opencode/") else f"opencode/{pin}"


def short_name(slug: str) -> str:
    base = slug[:-5] if slug.endswith("-free") else slug
    if slug in NAME_MAP:
        return NAME_MAP[slug]
    base = re.sub(r"[._]", "-", base)
    base = re.sub(r"-v?\d+[a-z0-9.]*", "", base) or base
    return re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-")


def find_opencode() -> str:
    exe = Path.home() / ".opencode" / "bin" / "opencode.exe"
    if exe.exists():
        return str(exe)
    found = shutil.which("opencode")
    if not found:
        sys.exit("FATAL: opencode CLI not found (looked in ~/.opencode/bin and PATH)")
    return found


def live_free_slugs() -> list[str]:
    env = dict(os.environ)
    env.pop("PWD", None)  # native binary resolves MSYS PWD literally and fails to chdir
    try:
        out = subprocess.run([find_opencode(), "models"], cwd=str(ROOT), env=env,
                             capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"FATAL: `opencode models` failed: {exc}")
        sys.exit(2)
    if out.returncode != 0 and not out.stdout.strip():
        print(f"FATAL: `opencode models` exit {out.returncode}: {out.stderr.strip()[:300]}")
        sys.exit(2)
    slugs = []
    for line in out.stdout.splitlines():
        line = line.strip()
        if not line.startswith("opencode/"):
            continue
        slug = line[len("opencode/"):]
        if (slug.endswith("-free") or slug in EXTRA_SLUGS) and slug not in slugs:
            slugs.append(slug)
    if not slugs:
        print("FATAL: catalog returned ZERO *-free slugs - refusing to touch opencode.json")
        sys.exit(2)
    return slugs


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"generated": {}}


def worker_block(name: str, slug: str, tier: str, note: str) -> dict:
    hint = HINTS.get(name, DEFAULT_HINT)
    label = f"[{tier}] {note}" if note else f"[?] {hint} (unrated - add a row to MODEL_NOTES.md)"
    return {
        "model": f"opencode/{slug}",
        "mode": "all",
        "steps": 12,
        "description": f"Worker: {label} (opencode/{slug})",
        "system": (
            f"You are `{name}`, a worker subagent on the opencode team, running on "
            f"`opencode/{slug}`. Specialty: {hint}. {label} The supervisor gives you ONE "
            f"self-contained subtask with a deliverable path; execute it with your tools and "
            f"end with the REVIEW block. {CONTRACT} {RETAIN}"
        ),
    }


def render_roster(rows: list[tuple[str, str, str, str]], flexible_model: str,
                  unrated: list[str]) -> str:
    lines = [
        "# opencode team - live worker roster (GENERATED)",
        "",
        "> Auto-generated by `opencode files/sync_free_agents.py` from `opencode models`,",
        "> merged with the curated judgment in `opencode files/MODEL_NOTES.md`.",
        "> Do not hand-edit: the next sync overwrites it. Edit MODEL_NOTES.md instead.",
        "",
        f"Flexible roles inherit the dispatch model (`--model`, else top-level `{flexible_model}`):",
        "`supervisor` (team lead), `traderwork` (reasoning/drafting), `dex` (mechanical/precise).",
        "",
        "Tiers: **A** = consistently good, default choice · **TEMP** = usually very good but",
        "temporary (alpha/stealth - may vanish, never depend on it) · **SIT** = situational,",
        "only when the specialty matches the subtask · **?** = unrated (add a row to MODEL_NOTES.md).",
        "",
        "| worker | model | tier | use for |",
        "|---|---|---|---|",
    ]
    order = {"A": 0, "TEMP": 1, "SIT": 2}
    for name, slug, tier, note in sorted(rows, key=lambda r: (order.get(r[2], 3), r[0])):
        lines.append(f"| `{name}` | `opencode/{slug}` | {tier} | {note} |")
    lines += [
        "",
        "## Picking rules (apply these, not vibes)",
        "1. Default to tier **A**: `deepseek` for reasoning/edits, `glm` for web research.",
        "2. Use **TEMP** hard when the task is hard - `crouton` for large multi-file refactors,",
        "   `pulse` for a second opinion - and accept it may not exist tomorrow.",
        "3. Use **SIT** only when the specialty name matches (vision / 1M context / single value).",
        "   A situational model on the wrong task is worse than an A model on the right one.",
        "4. Mechanical or byte-exact work -> `dex` (unpinned) or `mimo`.",
        "5. ONE worker per subtask. Never spawn three overlapping models to compare.",
        "6. Never spawn a worker whose model is absent from this table.",
        "",
    ]
    if unrated:
        lines += ["**Unrated live models (no MODEL_NOTES.md row):** " + ", ".join(unrated), ""]
    return "\n".join(lines)


def plan(cfg: dict, slugs: list[str], state: dict,
         notes: dict[str, tuple[str, str]] | None = None) -> tuple:
    """Return (new_cfg, changes, stale, new_state). Mutates a deep copy of cfg."""
    notes = notes if notes is not None else load_notes()
    new = json.loads(json.dumps(cfg))
    agents = new.setdefault("agents", {})
    changes: list[str] = []
    live = {f"opencode/{s}" for s in slugs}
    by_slug = {short_name(s): s for s in slugs}
    generated: dict[str, str] = {}
    unrated: list[str] = []

    # 1. flexible roles lose their pin -> inherit the dispatch model
    for role in FLEX_ROLES:
        if role in agents and "model" in agents[role]:
            del agents[role]["model"]
            changes.append(f"UNPIN   {role} (inherits dispatch model)")

    # 2. pinned roles: keep if live, unpin if the slug retired (hand-written, never regenerated)
    for role in PINNED_ROLES:
        blk = agents.get(role)
        if not blk:
            continue
        pin = blk.get("model")
        if pin and norm(pin) not in live:
            del blk["model"]
            changes.append(f"UNPIN   {role} (stale pin {pin} left the catalog)")

    # 2b. tier labels reach hand-written roles too (they keep their own system prompt)
    for role in PINNED_ROLES:
        blk = agents.get(role) or {}
        pin = blk.get("model")
        if not pin:
            continue
        tier, note = notes.get(norm(pin).split("/", 1)[1], ("?", ""))
        desc = f"Worker: [{tier}] {note}"
        if note and blk.get("description") != desc:
            blk["description"] = desc
            changes.append(f"LABEL   {role} [{tier}]")

    # 3. drop GENERATED agents whose slug is gone (dead-pin protection)
    prev = state.get("generated", {})
    for name, pin in list(prev.items()):
        if name in PINNED_ROLES or name in FLEX_ROLES:
            continue  # hand-written agents are never pruned
        if name in agents and norm(pin) not in live:
            del agents[name]
            changes.append(f"REMOVE  {name} (slug retired: {pin})")

    # 4. one worker per live free slug not already served by a role agent
    served = {p for p in (agents.get(r, {}).get("model") for r in PINNED_ROLES) if p}
    rows: list[tuple[str, str, str, str]] = []
    for name in sorted(by_slug):
        slug = by_slug[name]
        pin = f"opencode/{slug}"
        hint = HINTS.get(name, DEFAULT_HINT)
        tier, note = notes.get(slug, ("?", ""))
        if tier == "?":
            unrated.append(slug)
        if name in PINNED_ROLES or (pin in served and name in agents):
            rows.append((name, slug, tier, note or hint))
            continue  # a hand-written role already serves this family - never regenerate it
        want = worker_block(name, slug, tier, note)
        have = agents.get(name)
        if have is None:
            agents[name] = want
            changes.append(f"ADD     {name} -> {pin}")
        elif have != want:
            agents[name] = want
            changes.append(f"UPDATE  {name} -> {pin} [{tier}]")
        generated[name] = slug
        rows.append((name, slug, tier, note or hint))

    # 5. top-level model repair (a dead default also stops boot)
    top = new.get("model")
    if top not in live:
        pick = next((f"opencode/{p}" for p in PREFERRED if f"opencode/{p}" in live),
                    f"opencode/{by_slug[sorted(by_slug)[0]]}")
        new["model"] = pick
        changes.append(f"REPAIR  model {top!r} -> {pick}")
    flexible_model = new.get("model", "?")

    # 6. roster file must be injected, or the supervisor never sees it
    instr = new.setdefault("instructions", [])
    if ".opencode/team/WORKERS.md" not in instr:
        instr.append(".opencode/team/WORKERS.md")
        changes.append("INJECT  .opencode/team/WORKERS.md into instructions[]")

    roster = render_roster(rows, flexible_model, unrated)
    stale = [c for c in changes]
    new_state = {"generated": generated,
                 "slugs": slugs,
                 "stamp": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
                 "roster_sha": str(hash(roster) & 0xFFFFFFFF)}
    return new, changes, stale, new_state, roster


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="sync the opencode free-model worker roster")
    ap.add_argument("--dry-run", action="store_true", help="print the plan, write nothing")
    ap.add_argument("--check", action="store_true", help="exit 1 if config is stale")
    ap.add_argument("--no-backup", action="store_true")
    args = ap.parse_args(argv)

    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    state = load_state()
    slugs = live_free_slugs()
    new, changes, _stale, new_state, roster = plan(cfg, slugs, state)

    roster_changed = not ROSTER.exists() or ROSTER.read_text(encoding="utf-8") != roster
    drift = bool(changes) or roster_changed

    print(f"live free slugs ({len(slugs)}): {', '.join(slugs)}")
    if not drift:
        print("OK: opencode.json + WORKERS.md already match the live catalog")
        return 0
    for c in changes:
        print(f"  {c}")
    if roster_changed:
        print("  UPDATE  .opencode/team/WORKERS.md")

    if args.check:
        print("STALE: run `python \"opencode files/sync_free_agents.py\"` to fix")
        return 1
    if args.dry_run:
        print("DRY-RUN: nothing written")
        return 0

    if not args.no_backup:
        stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        bak = CONFIG.with_suffix(f".json.bak-{stamp}")
        shutil.copy2(CONFIG, bak)
        for old in sorted(ROOT.glob("opencode.json.bak-*"))[:-10]:
            old.unlink(missing_ok=True)
        print(f"backup: {bak.name}")

    tmp = CONFIG.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    json.loads(tmp.read_text(encoding="utf-8"))  # validate before it lands
    os.replace(tmp, CONFIG)
    ROSTER.parent.mkdir(parents=True, exist_ok=True)
    ROSTER.write_text(roster, encoding="utf-8")
    STATE.write_text(json.dumps(new_state, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE: opencode.json ({len(new.get('agents', {}))} agents), WORKERS.md, state")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))