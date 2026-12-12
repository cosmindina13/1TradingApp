"""Import bootstrap for the v2 scripts tree.

WHY THIS FILE EXISTS
--------------------
The vendored corpus locates its sibling packages by counting ``parents[]`` up to the
``scripts/`` directory, e.g.::

    SCRIPTS = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(SCRIPTS))
    from core import tool_registry

That works in v1 because ``scripts/`` holds ``core/``, ``shared/``, ``shared_features/``
and ``_shared/`` as siblings. Copied into the v2 tree the same line lands somewhere else
and the import dies at runtime while every static check stays green.

Measured dependency set (grep over TradingTools/miniend/scripts, 2026-12-08):

    shared           176 references
    core              22
    shared_features   15
    _shared            6

So instead of letting 110 files each count their own hops, they import THIS module first
and the scripts root goes on ``sys.path`` exactly once. See
``Plans/.../Trading PRODUCTION/DECISIONS-IMPORT-ROOT.md``.

USAGE
-----
From any file under ``TradingTools v2/scripts/``::

    import _bootstrap  # noqa: F401  (path setup side effect)
    from shared import population

Import it before any sibling package import. It is idempotent and safe to import
repeatedly.
"""

from __future__ import annotations

import sys
from pathlib import Path

# ``scripts/_bootstrap.py`` -> parents[0] is ``scripts/``, parents[1] is ``TradingTools v2``.
TOOLING_ROOT = Path(__file__).resolve().parents[0]

# Where the sibling packages must live for the corpus imports to resolve.
SIBLING_PACKAGES = ("shared", "shared_features", "core", "_shared", "charttools")


def install() -> Path:
    """Put the scripts root on ``sys.path`` (once) and report it."""
    root = str(TOOLING_ROOT)
    if root not in sys.path:
        sys.path.insert(0, root)
    return TOOLING_ROOT


def missing_siblings() -> list[str]:
    """Sibling packages that are imported but not present on disk.

    A non-empty result means the tree is not yet complete — callers and tests should
    treat it as a hard failure rather than discovering it later as a silent ImportError
    or an empty ``glob()``.
    """
    return [name for name in SIBLING_PACKAGES if not (TOOLING_ROOT / name).is_dir()]


# Import-time side effect: this module exists to be imported for the path setup.
install()
