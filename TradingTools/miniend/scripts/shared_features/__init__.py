"""Shared 30m/1h feature product: one measurer, one schema, many readers.

``shared_features`` per ``README.md`` lands the measurer here. ``features`` is the
only 30m measurement path; ``shared/measurements.segment_metrics`` stays the
atom. Grading (``grading``), nulls and transitions arrive in later work
packages, which is why nothing is imported eagerly in this package.
"""
from __future__ import annotations

__all__ = ["features"]
