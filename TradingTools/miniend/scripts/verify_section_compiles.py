"""Compile every .py under a section, report failures, optionally clean caches.

WHY THIS EXISTS
---------------
After a mass relocation the cheapest gate is "does every file still parse", and
the obvious one-liner is wrong on Windows:

    py_compile.compile(path, cfile=os.devnull)   # WRONG

`os.devnull` is the string "nul", not a regular file, so CPython refuses to
write it and raises on EVERY file — reporting 40 failures for a tree that is
actually fine. The symptom is a uniform error mentioning `nul is a non-regular
file`, which looks like a corruption bug and is really just a bad `cfile`.

Write the bytecode to a temp directory instead. That also means the check
leaves no `__pycache__` behind, which matters because a verification run that
dirties the tree makes the next `git status` unreadable.

USAGE
-----
    python verify_section_compiles.py <section_dir> [--clean]
    python verify_section_compiles.py <section_dir> --clean   # also drop caches

Exit code is the count of files that failed to compile (0 = all good).
"""
from __future__ import annotations

import argparse
import os
import py_compile
import shutil
import sys
import tempfile


def iter_sources(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in sorted(filenames):
            if name.endswith(".py"):
                yield os.path.join(dirpath, name)


def clean_caches(root: str) -> int:
    removed = 0
    for dirpath, dirnames, _ in os.walk(root):
        for name in [d for d in dirnames if d == "__pycache__"]:
            shutil.rmtree(os.path.join(dirpath, name), ignore_errors=True)
            removed += 1
    return removed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("section", help="path to the section directory")
    ap.add_argument("--clean", action="store_true",
                    help="remove __pycache__ directories after compiling")
    args = ap.parse_args()

    if not os.path.isdir(args.section):
        print(f"not a directory: {args.section}")
        return 2

    # A real temp dir, never os.devnull — see the module docstring.
    tmp = tempfile.mkdtemp(prefix="verify_compile_")
    target = os.path.join(tmp, "out.pyc")
    ok, failures = 0, []
    try:
        for path in iter_sources(args.section):
            try:
                py_compile.compile(path, doraise=True, cfile=target)
                ok += 1
            except Exception as exc:
                failures.append((os.path.relpath(path, args.section), exc))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    for rel, exc in failures:
        print(f"FAIL {rel}\n     {type(exc).__name__}: {exc}")

    print(f"compiled {ok} ok, {len(failures)} failed")

    if args.clean:
        print(f"cleaned {clean_caches(args.section)} __pycache__ dir(s)")

    return len(failures)


if __name__ == "__main__":
    raise SystemExit(main())