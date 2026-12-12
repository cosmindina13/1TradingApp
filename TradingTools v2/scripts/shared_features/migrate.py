"""migrate.py -- the ONE stage dispatcher for shared_features table writers.

WHY THIS EXISTS
---------------
``grading.py`` / ``nulls.py`` / ``transitions.py`` are pure **libraries**: they
compute grades, nulls and transition categories but have no ``main()``. The
writers that persist them live in ``tools/migrate_shared_features.py``.

``run_section.py`` resolves a stage as ``<module>.main(argv)``, so pointing a
stage at ``grading.py`` prints ``[refuse] grading.py exposes no main()`` and
fails a full rebuild -- while ``--check`` still passes, because --check never
runs the stages. This module is the adapter between the two.

It adds NO measurement. Every number comes from the migration script; this file
only chooses which writer to run and forwards the flag.

Usage (from scripts/):
    python shared_features/migrate.py --stage grades
    python shared_features/migrate.py --stage all
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
for _p in (str(SCRIPTS), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

#: stage key -> (function name in tools/migrate_shared_features.py, evidence uri)
STAGE_WRITERS: dict[str, tuple[str, str]] = {
    "grades": ("build_market_grades", "db:market_grades"),
    "nulls": ("build_market_nulls", "db:market_nulls"),
    "transitions": ("build_market_transitions", "db:market_transitions"),
    "sub": ("build_market_sub", "db:market_features_sub"),
    "coverage_rows": ("build_section_findings", "db:section_findings"),
}

#: Stages that WRITE the DB. ``features`` is excluded on purpose: it is measured
#: by ``features.build_features`` and persisted by the migration's own
#: ``build_market_features`` -- run it explicitly with --stage features.
DEFAULT_STAGES = ("grades", "nulls", "transitions", "sub", "coverage_rows")


def _run_one(name: str, dry_run: bool) -> int:
    """Call one writer by name. Returns its row count, or -1 on failure."""
    import importlib

    mod = importlib.import_module("tools.migrate_shared_features")
    fn = getattr(mod, STAGE_WRITERS[name][0], None)
    if fn is None:
        print(f"[refuse] migrate: writer {STAGE_WRITERS[name][0]!r} not found")
        return -1
    return int(fn(dry_run=dry_run) or 0)


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", default="all",
                    choices=("all",) + tuple(STAGE_WRITERS) + ("features",))
    ap.add_argument("--dry-run", action="store_true",
                    help="compute but write nothing")
    args = ap.parse_args(argv)

    if args.stage == "features":
        import importlib
        mod = importlib.import_module("tools.migrate_shared_features")
        n = int(mod.build_market_features(dry_run=args.dry_run) or 0)
        print(f"features: {n} rows{' (dry-run)' if args.dry_run else ''}")
        return 0

    stages = STAGE_WRITERS if args.stage == "all" else (args.stage,)
    failed = []
    for name in stages:
        try:
            n = _run_one(name, args.dry_run)
        except Exception as exc:  # noqa: BLE001
            print(f"[fail] {name}: {type(exc).__name__}: {exc}")
            failed.append(name)
            continue
        if n < 0:
            failed.append(name)
        else:
            print(f"[ok] {name}: {n} rows{' (dry-run)' if args.dry_run else ''}")

    if failed:
        print(f"[fail] migrate: {', '.join(failed)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())