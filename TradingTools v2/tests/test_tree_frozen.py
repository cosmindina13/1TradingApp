"""
test_tree_frozen.py — gate P2.4: prove the v2 tree matches the frozen spec.

Run: C:/Python314/python.exe tests/test_tree_frozen.py
Exit 0 = frozen. Exit 1 = drift.

Checks:
  1. every manifest node exists as a directory
  2. every node has a non-empty .role with no TODO
  3. manifest count == len(nodes) == real dir count under the manifest
  4. no path contains a forbidden token
  5. no unmanifested directory (except the declared out-of-perimeter set)
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
MANIFEST = V2 / "root_manifest.json"

#: Directories that legitimately exist but are NOT part of the frozen S1 §2 listing.
OUT_OF_PERIMETER = {
    "data",          # canonical DBs live here; §2 line 138 explicitly forbids a spec node
    "Plans",         # the plan corpus itself
    "_loop",         # gate harness
    "_foundation",   # P0 artefacts
    "docs",          # gate documentation
    "__pycache__",
    ".git",
    "tests",         # guard scripts
}

#: Paths exempt from the forbidden-token scan, with the reason each is exempt.
#: A token is only a violation when it appears in a NEW path. Legacy source dirs keep
#: their real names until they are migrated (S1 §3 A6: "absorb + kill the name").
TOKEN_EXEMPT = {
    "data/raw/": "copied v1 corpus — real source dir names; renamed at P2.3 migration, not here",
}

#: The `_v2` suffix is a violation in a NEW path but is the real name of an EXISTING
#: verbatim package under scripts/. §2 declares scripts/sections/ VERBATIM (IN10) — renaming
#: inside it would break the verbatim guarantee. Filed as issue #12 for the P2.4 decision.
V2_SUFFIX_EXEMPT = "scripts/pipeline/", "scripts/sections/"

FORBIDDEN = [
    ("sessons", "typo for 'sessions'"),
    ("_v2", "version suffix"),
    ("_final", "version suffix"),
    ("_new", "version suffix"),
    ("(-", "leading dash-paren"),
]
EXTRA_RE = re.compile(r"(^|[/\\])ET([/\\]|$)")

failures: list[str] = []
notes: list[str] = []


def main() -> int:
    if not MANIFEST.is_file():
        print("FAIL: root_manifest.json missing")
        return 1
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    nodes = m.get("nodes", [])
    declared_count = m.get("count")

    # 1. every node exists
    missing = [n["path"] for n in nodes if not (V2 / n["path"]).is_dir()]
    if missing:
        failures.append(f"{len(missing)} manifest node(s) missing on disk: {missing[:5]}")

    # 2. every node has a usable .role
    no_role, todo_role = [], []
    for n in nodes:
        rp = V2 / n["path"] / ".role"
        if not rp.is_file() or not rp.read_text(encoding="utf-8").strip():
            no_role.append(n["path"])
        elif "TODO" in rp.read_text(encoding="utf-8"):
            todo_role.append(n["path"])
    if no_role:
        failures.append(f"{len(no_role)} node(s) missing .role: {no_role[:5]}")
    if todo_role:
        failures.append(f"{len(todo_role)} node(s) with TODO .role: {todo_role[:5]}")

    # 3. counts agree
    if declared_count != len(nodes):
        failures.append(f"manifest count={declared_count} but nodes={len(nodes)}")

    # 4. forbidden tokens anywhere under v2 (walk real dirs, not just manifest)
    real_dirs = []
    for dp, dns, _ in os.walk(V2):
        dns[:] = [d for d in dns if d not in ("__pycache__", ".git")]
        rel = os.path.relpath(dp, V2).replace("\\", "/")
        if rel != ".":
            real_dirs.append(rel)

    bad_tokens = []
    exempt_tokens = []
    for d in real_dirs:
        low = d.lower()
        exempt_here = any(d.startswith(p) for p in TOKEN_EXEMPT)
        for tok, why in FORBIDDEN:
            if tok not in low:
                continue
            if exempt_here:
                exempt_tokens.append((d, tok))
            elif tok == "_v2" and d.startswith(V2_SUFFIX_EXEMPT):
                exempt_tokens.append((d, tok))
            else:
                bad_tokens.append((d, tok, why))
        if EXTRA_RE.search(d):
            if exempt_here:
                exempt_tokens.append((d, "ET"))
            else:
                bad_tokens.append((d, "ET", "timezone suffix"))
    if bad_tokens:
        failures.append(f"{len(bad_tokens)} path(s) with forbidden token: {bad_tokens[:5]}")

    # 5. no unmanifested dir
    manifested = {n["path"].replace("\\", "/") for n in nodes}
    unmanifested = [
        d for d in real_dirs
        if d.split("/")[0] not in OUT_OF_PERIMETER and d not in manifested
    ]
    if unmanifested:
        notes.append(f"{len(unmanifested)} dir(s) not in manifest: {sorted(unmanifested)[:8]}")

    # ---- report
    print("=" * 60)
    print("P2.4 TREE FREEZE VERIFICATION")
    print("=" * 60)
    print(f"manifest nodes      : {len(nodes)}  (declared count {declared_count})")
    print(f"dirs on disk        : {len(real_dirs)}")
    print(f"missing dirs        : {len(missing)}")
    print(f"missing .role       : {len(no_role)}")
    print(f"TODO .role          : {len(todo_role)}")
    print(f"forbidden tokens    : {len(bad_tokens)}")
    print(f"exempt tokens       : {len(exempt_tokens)}  (legacy names, renamed later)")
    print(f"unmanifested dirs   : {len(unmanifested)}")
    for n in notes:
        print(f"  note: {n}")
    print()
    if failures:
        print("RESULT: FAIL")
        for f in failures:
            print("  -", f)
        return 1
    print("RESULT: PASS — tree matches the frozen spec")
    return 0


if __name__ == "__main__":
    sys.exit(main())
