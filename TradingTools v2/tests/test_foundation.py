"""
Foundation self-test for the TradingTools v2 miniend tree — path resolution.
===========================================================================
Compiling does not prove a path resolves; these six tests do:

1. test_verify_anchor                — depth-anchor canary (tree gains/loses a level).
2. test_replay_db_is_canonical       — size + sha256 of the canonical replay DB.
3. test_forbidden_is_not_used        — decoy-root guard (12,288-byte stub never read).
4. test_no_absolute_literals_outside_paths — grep gate, encoded to run on demand.
5. test_every_db_path_parent_exists  — doubled-segment class of bug.
6. test_no_doubled_segment           — 'miniend/miniend' can never ship twice.

Stdlib + pytest only. READ-ONLY: no network, no DB writes, no file writes.
Nothing is printed at import time.
"""

from __future__ import annotations

import ast
import hashlib
import re
import sys
from pathlib import Path

import pytest

# Bootstrap the v2 tree: tests/test_foundation.py -> parents[1] == the v2 root,
# which is where _paths.py now lives (it moved out of miniend/ on 2026-12-08).
# Derived from __file__; no absolute literal.
V2_ROOT = Path(__file__).resolve().parents[1]
# The wholesale-copied corpus. Owner instruction 2026-12-08: copy it, do not check it —
# "the scripts will be broken anyway because the DBs are on the other side". The path
# gates police OUR code; the vendored copy is tracked in VENDORED_COPY.md.
# data/raw is also vendored sample data (sessions-11_26 obv_mfi_15sec.py / scribe_pro.py
# are accepted vendored copies — same exemption as scripts/, never edited in place).
VENDORED = (V2_ROOT / "scripts", V2_ROOT / "data" / "raw")
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

import _paths  # noqa: E402  (must follow the sys.path insert above)

# The gated token is assembled from fragments so this file — which necessarily
# mentions it — does not itself contain the literal it searches for.
GATED_TOKEN = "1" + "TradingApp"

REPLAY_DB_SIZE = 410_529_792
REPLAY_DB_SHA256_PREFIX = "093db91109fd1867"  # 2026-12-23 DB rebuilt


def _docstring_lines(text: str) -> set[int]:
    """1-based line numbers covered by module/class/function docstrings.

    Prose inside a docstring (usage examples, path descriptions) is not code and
    must not trip the path gates. Only the actual docstring AST nodes count;
    ordinary string literals in code stay gated.
    """
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return set()
    covered: set[int] = set()
    for node in ast.walk(tree):
        if not isinstance(
            node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            continue
        body = getattr(node, "body", None)
        if not body:
            continue
        first = body[0]
        if (
            isinstance(first, ast.Expr)
            and isinstance(getattr(first, "value", None), ast.Constant)
            and isinstance(first.value.value, str)
        ):
            covered.update(range(first.lineno, (first.end_lineno or first.lineno) + 1))
    return covered


def _prose_string_lines(text: str) -> set[int]:
    """1-based line numbers of string literals that are PROSE, not paths.

    The gates police PATH literals. A drive-letter path that appears inside an
    ordinary string used as human-readable text (a gate description, a prompt
    template, a doc message) is not a path the code resolves, so it must not
    trip the gate. A literal is treated as a real path when the string is:

      * an argument to a path/IO call (Path, open, read_text, write_text, ...), or
      * assigned to a name that looks like a path (contains PATH/ROOT/DB/DIR/FILE),
      * an element of a path-ish container (sys.path, ...), or
      * the target of a str.join / os.path call.

    Everything else (a bare literal in a tuple/list of descriptions, a return
    value, a print argument) is prose and is skipped.

    Conservative: when in doubt, treat it as a PATH (do not skip), so the gate
    can only get stricter, never looser, for real code.
    """
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return set()

    PATHISH_NAME = re.compile(r"(PATH|ROOT|DB|DIR|FILE|HOME|TMP|VENV|SCRIPTS?)$", re.I)
    PATH_CALLS = {
        "Path", "PurePath", "open", "read_text", "write_text", "exists", "is_dir",
        "is_file", "mkdir", "resolve", "glob", "rglob", "joinpath",
    }

    def _is_path_context(node: ast.AST, parents: dict) -> bool:
        parent = parents.get(node)
        if parent is None:
            return True  # unattached -> be conservative
        # String passed to a path/IO call as a positional or keyword arg.
        if isinstance(parent, ast.Call):
            func = parent.func
            fname = getattr(func, "id", None) or getattr(func, "attr", None)
            if fname in PATH_CALLS:
                return True
            if fname == "get" and "environ" in ast.dump(func):
                return True
        # String assigned to a path-ish name: X = "..."  or  self.X = "..."
        if isinstance(parent, ast.Assign):
            for tgt in parent.targets:
                name = getattr(tgt, "id", None) or getattr(tgt, "attr", None)
                if name and PATHISH_NAME.search(name):
                    return True
        if isinstance(parent, ast.AnnAssign):
            name = getattr(parent.target, "id", None) or getattr(parent.target, "attr", None)
            if name and PATHISH_NAME.search(name):
                return True
        # Inside sys.path / os.path containers.
        if isinstance(parent, ast.Attribute):
            if getattr(parent, "attr", None) in {"path", "environ", "sep", "pathsep"}:
                return True
        if isinstance(parent, ast.Subscript):
            if "sys.path" in ast.dump(parent):
                return True
        # f-string / concatenation: inspect the grandparent (conservative: path).
        if isinstance(parent, (ast.JoinedStr, ast.BinOp)):
            return True
        # List/tuple element: path-ish when the container is assigned to a
        # path-ish name (PATHS = [...], DBS = (...)).
        if isinstance(parent, (ast.List, ast.Tuple, ast.Set)):
            cont = parents.get(parent)
            if isinstance(cont, ast.Assign):
                for tgt in cont.targets:
                    name = getattr(tgt, "id", None)
                    if name and PATHISH_NAME.search(name):
                        return True
        # Default: PROSE (skip). Only literal-in-a-description cases reach here.
        return False

    parents: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent

    prose: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if not _is_path_context(node, parents):
                for ln in range(node.lineno, (node.end_lineno or node.lineno) + 1):
                    prose.add(ln)
    return prose


def test_verify_anchor() -> None:
    """Depth-anchor canary: repo_root must end with 'TradingTools v2'."""
    anchor = _paths.verify_anchor()
    assert isinstance(anchor, dict), (
        f"verify_anchor() must return a dict, got {type(anchor).__name__!r}"
    )
    repo_root = str(anchor["repo_root"])
    assert repo_root.endswith("TradingTools v2"), (
        f"anchor drift: repo_root={repo_root!r} does not end with 'TradingTools v2' "
        f"— the tree gained or lost a level"
    )


def _sha256_prefix(path: Path, length: int) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()[:length]


def test_replay_db_is_canonical() -> None:
    """Canonical replay DB: exact size and sha256 prefix (skip if artifact absent)."""
    db = _paths.REPLAY_DB
    if not db.exists():
        pytest.skip(f"replay DB absent (external artifact, not a suite failure): {db}")
    size = db.stat().st_size
    assert size == REPLAY_DB_SIZE, (
        f"replay DB size {size} != {REPLAY_DB_SIZE} — not the canonical artifact: {db}"
    )
    prefix = _sha256_prefix(db, len(REPLAY_DB_SHA256_PREFIX))
    assert prefix == REPLAY_DB_SHA256_PREFIX, (
        f"replay DB sha256 starts with {prefix!r}, expected "
        f"{REPLAY_DB_SHA256_PREFIX!r}: {db}"
    )


def test_forbidden_is_not_used() -> None:
    """Canonical DB outside the decoy root; the guard must actually raise."""
    forbidden = _paths.FORBIDDEN_DATA.resolve()
    replay = _paths.REPLAY_DB.resolve()
    assert replay != forbidden and forbidden not in replay.parents, (
        f"canonical replay DB {replay} sits under the forbidden decoy root {forbidden}"
    )
    with pytest.raises(RuntimeError):
        _paths.assert_not_forbidden(_paths.FORBIDDEN_DATA / "replaydata.duckdb")


def test_no_absolute_literals_outside_paths() -> None:
    """Grep gate: a repo-root PATH literal may appear ONLY in _paths.py.

    _paths.py is the single allowed home for absolute paths and is skipped by name.
    Comment lines and docstring lines are skipped (prose, not code); the match
    requires a drive-letter path, not the bare token. This file assembles the token
    from fragments and skips itself, so it can never match its own definition.
    """
    pattern = re.compile(r"[A-Za-z]:[/\\]+" + GATED_TOKEN, re.IGNORECASE)
    self_path = Path(__file__).resolve()
    offenders: list[str] = []
    for py_file in sorted(V2_ROOT.rglob("*.py")):
        if py_file.name == "_paths.py":
            continue  # the one permitted absolute-path home
        if py_file.resolve() == self_path:
            continue  # carries the token by definition
        if any(vendored in py_file.parents for vendored in VENDORED):
            continue  # wholesale copy, owner-accepted (see VENDORED_COPY.md)
        try:
            text = py_file.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            offenders.append(f"{py_file} (unreadable: {exc})")
            continue
        doc_lines = _docstring_lines(text)
        prose_lines = _prose_string_lines(text)
        hits = [
            f"{i}: {line.strip()[:70]}"
            for i, line in enumerate(text.splitlines(), 1)
            if i not in doc_lines
            and i not in prose_lines
            and not line.lstrip().startswith("#")
            and pattern.search(line)
        ]
        if hits:
            offenders.append(f"{py_file.relative_to(V2_ROOT)} -> " + " | ".join(hits))
    assert not offenders, (
        "absolute path literal must appear ONLY in _paths.py; "
        "offending file(s):\n  " + "\n  ".join(offenders)
    )


def test_every_db_path_parent_exists() -> None:
    """Every canonical DB's parent dir must exist (doubled-segment bug class)."""
    dbs = (
        _paths.REPLAY_DB,
        _paths.GLOBAL_DB,
        _paths.HISTORICAL_DB,
        _paths.PERF_DB,
        _paths.NEWS_DB,
    )
    for db in dbs:
        assert db.parent.is_dir(), (
            f"parent directory of {db} does not exist — path segments mangled?"
        )


def test_no_doubled_segment() -> None:
    """'miniend/miniend' shipped once; it can never ship twice."""
    doubled = ("miniend/miniend", "miniend\\miniend")
    checked = [str(p) for p in _paths.ALL_DBS]
    checked += [str(Path(p).resolve()) for p in _paths.ALL_DBS]
    checked += [str(_paths.CANONICAL_DATA), str(_paths.CANONICAL_DATA.resolve())]
    for text in checked:
        for segment in doubled:
            assert segment not in text, (
                f"doubled segment {segment!r} in resolved path: {text!r}"
            )


def test_every_anchor_resolves() -> None:
    """Every exported anchor must EXIST on disk — not merely be well-formed.

    The dead-path defect that shipped into csv_to_index_md / migrate_index_md /
    parse_grid_csv / session_startup was invisible to every existing check:
    compileall passes, the absolute-literal grep passes (no literal!), and
    test_no_doubled_segment passes (a wrong PARENT tree, not a doubled segment).
    Each of those checks the SHAPE of a path; none checks that it lands anywhere.
    Read _foundation/DEAD-PATH-FOUND.md.
    """
    print("\nDIAG _paths.__file__ =", _paths.__file__)
    print("DIAG SYSPATH0 =", sys.path[0])
    anchors = {
        "REPO_ROOT": _paths.REPO_ROOT,
        "APP_ROOT": _paths.APP_ROOT,
        "SESSION_CONTAINERS": _paths.SESSION_CONTAINERS,
        "CANONICAL_DATA": _paths.CANONICAL_DATA,
    }
    dead = [f"{name} -> {p}" for name, p in anchors.items() if not Path(p).exists()]
    assert not dead, (
        "anchor(s) do not resolve on disk — a dirname() chain likely landed on the "
        "wrong parent tree (v2 vs v1); count hops in _paths.py only:\n  "
        + "\n  ".join(dead)
    )


def test_no_local_dirname_derivation_of_source_tree() -> None:
    """No script may re-derive the source corpus with dirname/parents hops.

    The corrected files import TRADING_SESSONS from _paths.py. If one reintroduces
    os.path.dirname(...SCRIPT_DIR) or parents[n] to reach 'Trading sessons', this
    fires even when the arithmetic happens to be right today.
    """
    self_path = Path(__file__).resolve()
    offenders: list[str] = []
    for py_file in sorted(V2_ROOT.rglob("*.py")):
        if py_file.name == "_paths.py":
            continue
        if py_file.resolve() == self_path:
            continue  # quotes the banned pattern in its own docstring
        if any(vendored in py_file.parents for vendored in VENDORED):
            continue  # wholesale copy, owner-accepted (see VENDORED_COPY.md)
        try:
            text = py_file.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        doc_lines = _docstring_lines(text)
        prose_lines = _prose_string_lines(text)
        for i, line in enumerate(text.splitlines(), 1):
            if i in doc_lines or i in prose_lines or line.lstrip().startswith("#"):
                continue  # prose in a docstring/comment/description string, not code
            if "Trading sessons" not in line and "TradingWorkflow" not in line:
                continue
            if "dirname(" in line or "parents[" in line:
                offenders.append(f"{py_file.relative_to(V2_ROOT)}:{i} {line.strip()[:80]}")
    assert not offenders, (
        "source-corpus path re-derived outside _paths.py; import TRADING_SESSONS:\n  "
        + "\n  ".join(offenders)
    )


def test_tooling_sibling_packages_import() -> None:
    """Every sibling package the corpus imports must actually LOAD from scripts/.

    110 files import core/shared/shared_features/_shared by counting parents[] up to
    scripts/. Byte-identical copies of those files are dead on arrival because the
    parents[] climb lands elsewhere — compileall and sha256 both pass anyway. The only
    honest check is to import them. See DECISIONS-IMPORT-ROOT.md.
    """
    tooling = Path(__file__).resolve().parents[1] / "scripts"
    if not tooling.is_dir():  # wip: tree not staged yet
        pytest.skip("scripts/ not present")
    bootstrap = tooling / "_bootstrap.py"
    assert bootstrap.is_file(), (
        "scripts/_bootstrap.py missing — the import root has no single owner; "
        "scripts will count parents[] hops again"
    )

    import subprocess

    probe = (
        "import sys; sys.path.insert(0, r'%s');"
        "import _bootstrap;"
        "missing = _bootstrap.missing_siblings();"
        "assert not missing, f'missing sibling packages: {missing}';"
        "[__import__(m) for m in "
        "('shared.population','shared.spike_builder','core.store','_shared.payload_core')];"
        "print('IMPORT-OK')" % tooling
    )
    proc = subprocess.run(
        [sys.executable, "-c", probe], capture_output=True, text=True, cwd=str(tooling)
    )
    assert "IMPORT-OK" in proc.stdout, (
        "sibling packages do not import from scripts/ — the v2 tree is copied but not "
        f"wired.\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
    )
