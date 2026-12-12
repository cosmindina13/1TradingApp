"""scripts/tools — analysis + audit tools.

Must be a REGULAR package (this file). Without it, ``import tools`` resolves to
Hermes' own ``tools`` package (a regular package on the inherited PYTHONPATH),
because a namespace portion never beats a regular package. That silently broke
``from tools.migrate_shared_features import ...`` in every stage child.
"""
