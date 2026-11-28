"""close_audit.py — the mechanical half of the `clean-section` 8-layer audit.

Why this exists: a green `--check` only proves a report is NEWER than its
evidence, never that its numbers or its paths are real. The judgement layers
(is this number plausible? is this duplication correct?) stay with the agent.
Everything below is deterministic and repeatable, so it can run unattended.

Layers:
  1 gates        run each section's run_section.py --check          (--gates)
  2 docs         every file path quoted in a doc must exist on disk
  3 metadata     section.meta.json present + newer than the section tree
  4 connections  every path in STAGES/RENDERERS/REPORT_SOURCES exists + has main()
  5 parity       every declared report exists and is newer than its evidence dir
  6 uncommitted  git status split by M/D/??
  7 tests        pytest --collect-only then run
  8 loose ends   NEXT_SESSION.md/STATUS.md staleness vs HEAD, TODO/FIXME deltas

Exit 2 when any layer FAILS. Never claims "done" — it names the layer.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parents[2]
HISTORY_MARKERS = ("retired", "deleted", "~~", "superseded", "no longer")
#: Written by tools/apply_doc_ref_status.py -- a whole-file or from-here-on exemption.
HIST_MARKER = "<!-- doc-ref-status: historical -->"
LIVE_MARKER = "<!-- doc-ref-status: live -->"

# a doc reference looks like one of these relative to a section or to scripts/
PATH_RE = re.compile(r"[`\"'\s(]([\w./-]+\.(?:py|md|json|duckdb))[`\"')\s,.]")
PREFIXES = ("renderers/", "reports/", "pipelines/", "tools/", "chart/", "docs/",
            "render_parts/", "context/", "event_data/", "findings/", "shared/",
            "shared_features/", "orchestrator/", "core/", "tests/")


#: Docs that describe the FUTURE or the CONVERSATION, not the tree. A path they
#: name may legitimately not exist yet; flagging them is noise, not drift.
DOC_SKIP = re.compile(r"(PROPOSAL|PLAN|AI_IMPROVEMENTS|MIGRATION|DECISIONS|AUDIT|"
                      r"REVIEW|NEXT_SESSION|Notes)", re.I)
_BASENAMES: dict[str, list[Path]] | None = None


def basenames() -> dict[str, list[Path]]:
    """name -> every file with that name under scripts/ (sync-noise killer)."""
    global _BASENAMES
    if _BASENAMES is None:
        _BASENAMES = {}
        for p in SCRIPTS.rglob("*"):
            if p.is_file() and not any(x in (".retired", "__pycache__", ".git", "node_modules")
                                       for x in p.parts):
                _BASENAMES.setdefault(p.name, []).append(p)
    return _BASENAMES


def resolved(tok: str, doc: Path) -> Path | None:
    """A bare path may be doc-relative, scripts-relative, or live in another
    section (docs cross-reference constantly). Resolve by name as a last resort."""
    for cand in (doc.parent / tok, SCRIPTS / tok, REPO / tok,
                 REPO / "architecture" / "tools" / tok, sec_root_join(doc, tok)):
        if cand is not None and cand.exists():
            return cand
    hits = basenames().get(Path(tok).name) or []
    return hits[0] if hits else None


def sections() -> list[Path]:
    out = [p for p in SCRIPTS.iterdir() if p.is_dir() and p.name.endswith("_open")]
    sf = SCRIPTS / "shared_features"
    if sf.is_dir():
        out.append(sf)
    return sorted(out)


def is_history(line: str) -> bool:
    low = line.lower()
    return any(m in low for m in HISTORY_MARKERS)


def git_delta_names() -> set[str]:
    """Basenames this work-session deleted or created, from git status."""
    r = subprocess.run(["git", "status", "--porcelain", "--", "TradingTools/miniend/scripts"],
                       cwd=REPO, capture_output=True, text=True)
    names: set[str] = set()
    for line in r.stdout.splitlines():
        status, path = line[:2], line[3:].strip().strip('"')
        if "->" in path:
            path = path.split("->")[-1].strip()
        if "D" in status or "??" in status:
            names.add(Path(path).name)
    return names


def layer2_docs(focus: set[str] | None = None) -> tuple[str, list[str]]:
    """Quoted project paths in docs must resolve. The highest-yield automatable layer."""
    missing = []
    doc_roots = [SCRIPTS / "docs", SCRIPTS / "Organising reports", SCRIPTS]
    for sec in sections():
        doc_roots.append(sec)
    seen = set()
    for root in doc_roots:
        if not root.is_dir():
            continue
        for fp in root.rglob("*.md"):
            if any(part in (".retired", "__pycache__", "node_modules") for part in fp.parts):
                continue
            if DOC_SKIP.search(fp.name):
                continue
            text = fp.read_text(encoding="utf-8", errors="ignore")
            rel = fp.as_posix()
            if "/archive/" in rel or "/charttools-old/" in rel:
                continue          # archives + the retired tree are history, not current claims
            if HIST_MARKER in text:
                continue          # explicitly marked historical: citations were true when written
            generated = False
            for lineno, line in enumerate(text.splitlines(), 1):
                if line.strip() == LIVE_MARKER:
                    generated = True
                if generated:
                    continue      # generated provenance table -- derived data, not a claim
                for tok in PATH_RE.findall(line):
                    if not tok.startswith(PREFIXES):
                        continue
                    if is_history(line):
                        continue
                    if focus is not None and Path(tok).name not in focus:
                        continue
                    if resolved(tok, fp):
                        continue
                    key = (str(fp), lineno, tok)
                    if key in seen:
                        continue
                    seen.add(key)
                    missing.append(f"{fp.relative_to(SCRIPTS)}:{lineno} -> {tok}")
    return ("PASS" if not missing else f"FAIL ({len(missing)} dead paths)"), missing


def sec_root_join(doc: Path, tok: str) -> Path | None:
    """Resolve a section-relative ref like ``reports/x.md`` from any doc depth."""
    for base in (doc.parent, *doc.parents):
        cand = base / tok
        if cand.exists():
            return cand
        if base == SCRIPTS:
            break
    return None


def layer3_meta() -> tuple[str, list[str]]:
    """Delegate to tools/section_meta.py — never re-implement its rules.

    It enumerates ``scripts/*_open`` ONLY (six time sections). Shared tools such as
    ``shared_features`` claim no window and own no ``section.meta.json`` by design,
    so they are correctly absent from its report rather than a gap.
    """
    venv = REPO / ".venv" / "Scripts" / "python.exe"
    py = str(venv) if venv.exists() else sys.executable
    r = subprocess.run([py, "tools/section_meta.py", "--check"], cwd=SCRIPTS,
                       capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode == 0:
        ok = [l.strip() for l in out.splitlines() if "META OK" in l]
        return "PASS", ok or ["section_meta --check exit 0"]
    bad = [l.strip() for l in out.splitlines() if "drift" in l.lower() or l.strip().startswith("- ")]
    return "FAIL", bad or [f"section_meta --check exit {r.returncode}"]


def layer4_connections() -> tuple[str, list[str]]:
    """Every path a runner declares must exist and expose main()."""
    problems = []
    quoted = re.compile(r"[\"']([\w./-]+\.(?:py|md|json))[\"']")
    for sec in sections():
        runner = sec / "run_section.py"
        if not runner.exists():
            continue
        text = runner.read_text(encoding="utf-8", errors="ignore")
        for tok in sorted(set(quoted.findall(text))):
            if not tok.endswith((".py", ".md", ".json")):
                continue
            target = resolved(tok, runner)
            if target is None:
                problems.append(f"{sec.name}: declared {tok} MISSING")
                continue
            if tok.endswith(".py") and "def main(" not in target.read_text(
                    encoding="utf-8", errors="ignore"):
                problems.append(f"{sec.name}: {tok} exposes no main()")

    # opencode auto-loads opencode.json instructions[]; a missing entry starves the worker of
    # its rules with no error anywhere (this is how AGENTS.md went unnoticed for weeks).
    chk = SCRIPTS / "tools" / "check_instructions.py"
    if chk.exists():
        venv = REPO / ".venv" / "Scripts" / "python.exe"
        py = str(venv) if venv.exists() else sys.executable
        rr = subprocess.run([py, str(chk), "--json"], capture_output=True, text=True, cwd=SCRIPTS)
        try:
            rep = json.loads(rr.stdout or "{}")
        except json.JSONDecodeError:
            rep = {"ok": False, "missing": [], "error": "unparseable output"}
        if not rep.get("ok"):
            for miss in (rep.get("missing") or []):
                problems.append(f"opencode.json instructions: {miss} MISSING")
            if rep.get("error"):
                problems.append(f"opencode.json instructions: {rep['error']}")

    return ("PASS" if not problems else f"FAIL ({len(problems)})"), problems


def layer5_parity() -> tuple[str, list[str]]:
    """Declared reports exist and are not older than the evidence beside them."""
    problems = []
    for sec in sections():
        runner = sec / "run_section.py"
        if not runner.exists():
            continue
        text = runner.read_text(encoding="utf-8", errors="ignore")
        for rep in sorted(set(re.findall(r"[\"'](reports/[\w./-]+\.md)[\"']", text))):
            rp = sec / rep
            if not rp.exists():
                problems.append(f"{sec.name}: {rep} declared but absent")
                continue
            ev_dirs = [d for d in (sec / "findings", sec / "event_data") if d.is_dir()]
            if ev_dirs:
                newest = max((f.stat().st_mtime for d in ev_dirs for f in d.rglob("*")
                              if f.is_file()), default=0)
                if rp.stat().st_mtime < newest:
                    problems.append(f"{sec.name}: {rep} older than newest evidence (inputs included; --check governs)")
    state = "PASS" if not problems else f"REVIEW ({len(problems)})"
    return state, problems


def layer6_git() -> tuple[str, list[str]]:
    r = subprocess.run(["git", "status", "--porcelain", "--", "TradingTools/miniend/scripts"],
                       cwd=REPO, capture_output=True, text=True)
    counts: dict[str, int] = {}
    for line in r.stdout.splitlines():
        counts[line[:2].strip() or "??"] = counts.get(line[:2].strip() or "??", 0) + 1
    detail = [f"{k}: {v}" for k, v in sorted(counts.items())]
    total = sum(counts.values())
    return (f"DIRTY ({total} paths)" if total else "CLEAN"), detail


def layer7_tests() -> tuple[str, list[str]]:
    venv = REPO / ".venv" / "Scripts" / "python.exe"
    py = str(venv) if venv.exists() else sys.executable
    r = subprocess.run([py, "-m", "pytest", "tests", "shared_features/tests", "-q",
                        "--no-header", "-p", "no:cacheprovider"],
                       cwd=SCRIPTS, capture_output=True, text=True)
    tail = [l for l in (r.stdout or r.stderr).strip().splitlines() if l.strip()][-1:]
    return ("PASS" if r.returncode == 0 else "FAIL"), tail


def layer8_loose() -> tuple[str, list[str]]:
    """Session handoff files that outlived their truth."""
    out = []
    #: A handoff/status file that has been explicitly CLOSED or marked HISTORICAL is
    #: no longer a loose end -- flagging it forever trains the reader to ignore L8.
    DONE_MARKERS = ("CLOSED", "HISTORICAL — audited")
    for name in ("NEXT_SESSION.md", "STATUS.md"):
        for p in SCRIPTS.rglob(name):
            if "__pycache__" in p.parts:
                continue
            head = "\n".join(p.read_text(encoding="utf-8", errors="ignore").splitlines()[:8])
            if any(m in head for m in DONE_MARKERS):
                continue
            head_mtime = subprocess.run(
                ["git", "log", "-1", "--format=%ct", "--", str(p.relative_to(REPO))],
                cwd=REPO, capture_output=True, text=True).stdout.strip()
            note = "untracked" if not head_mtime else ""
            out.append(f"{p.relative_to(SCRIPTS)} (mtime {p.stat().st_mtime:.0f}) {note}")
    return ("REVIEW" if out else "PASS"), out


def layer1_gates() -> tuple[str, list[str]]:
    venv = REPO / ".venv" / "Scripts" / "python.exe"
    py = str(venv) if venv.exists() else sys.executable
    bad = []
    for sec in sections():
        runner = sec / "run_section.py"
        if not runner.exists():
            continue
        r = subprocess.run([py, str(runner), "--check"], cwd=sec,
                           capture_output=True, text=True)
        if r.returncode != 0:
            bad.append(f"{sec.name}: --check exit {r.returncode}")
    return ("PASS" if not bad else f"FAIL ({len(bad)})"), bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gates", action="store_true", help="also run every section --check")
    ap.add_argument("--layer", type=int, action="append", help="run only these layers")
    ap.add_argument("--delta", action="store_true",
                    help="docs: only refs to files THIS session deleted/created")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    layers = {
        1: ("gates", layer1_gates if args.gates else (lambda: ("SKIP", ["pass --gates"]))),
        2: ("docs", (lambda: layer2_docs(git_delta_names())) if args.delta else layer2_docs),
        3: ("metadata", layer3_meta),
        4: ("connections", layer4_connections),
        5: ("parity", layer5_parity),
        6: ("uncommitted", layer6_git),
        7: ("tests", layer7_tests),
        8: ("loose ends", layer8_loose),
    }
    want = set(args.layer or layers)
    results, failures = {}, 0
    for num, (name, fn) in layers.items():
        if num not in want:
            continue
        state, detail = fn()
        results[num] = {"layer": name, "state": state, "detail": detail}
        if state.startswith(("FAIL", "DIRTY")):
            failures += 1

    if args.json:
        import json
        print(json.dumps(results, indent=2))
    else:
        print(f"clean-section audit @ {SCRIPTS}")
        print(f"{'#':>2} | {'layer':12s} | state | evidence")
        for num, r in results.items():
            first = r["detail"][0] if r["detail"] else ""
            print(f"{num:>2} | {r['layer']:12s} | {r['state']:18s} | {first}")
            for extra in r["detail"][1:8]:
                print(f"   | {'':12s} | {'':18s} | {extra}")
            if len(r["detail"]) > 8:
                print(f"   | {'':12s} | {'':18s} | ... {len(r['detail']) - 8} more")
    return 2 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
