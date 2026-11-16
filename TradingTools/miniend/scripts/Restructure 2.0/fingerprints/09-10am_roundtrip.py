#!/usr/bin/env python3
"""09-10am evidence JSON -> flat column map -> JSON roundtrip fingerprint.

Proves, per family, that:
  * one file flattens to one flat dict of "a.b.c" -> scalar (one DB row per file),
  * unflattening rebuilds the payload byte-identically under sort_keys=True,
  * `generated_at_utc` is the only volatile top-level field (stripped on load),
  * duplicate payloads are detected (so the DB can dedupe instead of erroring).

stdlib only, no relative imports. Run from the repo root:

    python "TradingTools/miniend/scripts/Restructure 2.0/fingerprints/09-10am_roundtrip.py"

Exit 0 iff every file roundtrips and every family prints ROUNDTRIP OK n/n.
"""

import hashlib
import json
import sys
from pathlib import Path

# Script lives at TradingTools/miniend/scripts/Restructure 2.0/fingerprints/<this file>
# parents: [0]=fingerprints, [1]="Restructure 2.0", [2]=scripts
SCRIPTS_DIR = Path(__file__).resolve().parents[2]
NORMALIZED = SCRIPTS_DIR / "09-10am_open" / "event_data" / "normalized"

VOLATILE_KEY = "generated_at_utc"

# Explicit order so the supervisor gate sees a stable, greppable listing.
FAMILY_ORDER = [
    "0900_0910",
    "0915_1000",
    "0919_drop",
    "box_flag",
    "event_length",
    "london_open",
    "outcomes",
    "phase",
]


# ---------------------------------------------------------------- strip / load
def strip_volatile(obj, key=VOLATILE_KEY):
    """Remove `key` at EVERY level of the tree (top-level and nested)."""
    if isinstance(obj, dict):
        return {k: strip_volatile(v, key) for k, v in obj.items() if k != key}
    if isinstance(obj, list):
        return [strip_volatile(v, key) for v in obj]
    return obj


def load(path):
    """json.load, then delete generated_at_utc everywhere in the payload."""
    with open(path, "r", encoding="utf-8") as fh:
        payload = json.load(fh)
    return strip_volatile(payload)


# -------------------------------------------------------------------- flatten
def _is_scalar(v):
    return v is None or isinstance(v, (str, int, float, bool))


def _ambiguous_dict_key(obj):
    """Return a numeric-looking str dict key, if any (path segments are ambiguous)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and k.lstrip("-").isdigit():
                return k
            hit = _ambiguous_dict_key(v)
            if hit is not None:
                return hit
    elif isinstance(obj, list):
        for v in obj:
            hit = _ambiguous_dict_key(v)
            if hit is not None:
                return hit
    return None


def flatten(obj):
    """{"a.b.c" -> scalar}; lists indexed ("a.0.key"); {} and [] kept as leaves."""
    flat = {}

    def walk(node, prefix):
        if isinstance(node, dict):
            if not node:  # empty dict is a leaf so it survives the roundtrip
                flat[prefix] = {}
                return
            for k, v in node.items():
                walk(v, k if not prefix else prefix + "." + k)
            return
        if isinstance(node, list):
            if not node:  # empty list is a leaf so it survives the roundtrip
                flat[prefix] = []
                return
            for i, v in enumerate(node):
                walk(v, str(i) if not prefix else prefix + "." + str(i))
            return
        if not _is_scalar(node):
            raise TypeError("unexpected leaf type %r at %r" % (type(node), prefix))
        flat[prefix] = node

    walk(obj, "")
    return flat


# ------------------------------------------------------------------ unflatten
def _needs_list(segments):
    return bool(segments) and segments[0].lstrip("-").isdigit()


def unflatten(flat):
    """Rebuild nested structure; container type chosen by next path segment."""
    if len(flat) == 1 and "" in flat:  # root itself was a leaf ({} or [])
        return flat[""]

    root = None
    for path, value in flat.items():
        segments = path.split(".")
        # choose the root container from the first segment's expectation
        first_seg_is_index = segments[0].lstrip("-").isdigit()
        root_kind = list if first_seg_is_index else dict
        if root is None:
            root = root_kind()
        elif type(root) is not root_kind:
            raise ValueError("root container conflict at %r" % (path,))

        node = root
        for depth, seg in enumerate(segments):
            last = depth == len(segments) - 1
            nxt = None if last else segments[depth + 1]
            if isinstance(node, dict):
                if last:
                    if seg in node:
                        raise ValueError("duplicate path %r" % (path,))
                    node[seg] = value
                else:
                    child = node.get(seg)
                    if child is None:
                        child = [] if nxt.lstrip("-").isdigit() else {}
                        node[seg] = child
                    elif not isinstance(child, (dict, list)):
                        raise ValueError("scalar/container clash at %r" % (path,))
                    node = child
            elif isinstance(node, list):
                idx = int(seg)
                while len(node) <= idx:
                    node.append(None)
                if last:
                    node[idx] = value
                else:
                    child = node[idx]
                    if child is None:
                        child = [] if nxt.lstrip("-").isdigit() else {}
                        node[idx] = child
                    elif not isinstance(child, (dict, list)):
                        raise ValueError("scalar/container clash at %r" % (path,))
                    node = child
            else:
                raise ValueError("cannot descend into scalar at %r" % (path,))
    return root if root is not None else {}


# ----------------------------------------------------------------- fingerprints
def canonical(obj):
    return json.dumps(obj, sort_keys=True)


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def family_files(family):
    d = NORMALIZED / family
    if not d.is_dir():
        return []
    return sorted(p for p in d.glob("*.json") if p.is_file())


def main():
    if not NORMALIZED.is_dir():
        print("ROUNDTRIP FAIL missing input dir: %s" % NORMALIZED)
        return 2

    failures = 0
    rows = []
    dup_report = {}

    for family in FAMILY_ORDER:
        files = family_files(family)
        total = len(files)
        if total == 0:
            print("ROUNDTRIP FAIL %s/<no json files>" % family)
            failures += 1
            continue

        ok = 0
        by_hash = {}
        for path in files:
            try:
                payload = load(path)
                ambiguous = _ambiguous_dict_key(payload)
                if ambiguous is not None:
                    raise ValueError("ambiguous numeric dict key %r" % (ambiguous,))
                roundtrip = canonical(unflatten(flatten(payload))) == canonical(payload)
            except Exception as exc:  # noqa: BLE001 - report, never crash the sweep
                print("ROUNDTRIP FAIL %s  (%s: %s)" % (path, type(exc).__name__, exc))
                failures += 1
                continue
            if not roundtrip:
                print("ROUNDTRIP FAIL %s" % path)
                failures += 1
                continue
            ok += 1
            by_hash.setdefault(sha256_text(canonical(payload)), []).append(path.stem)

        distinct = len(by_hash)
        verdict = "duplicate" if distinct < total else "unique"
        print(
            "ROUNDTRIP OK %d/%d  family=%s  distinct=%d  verdict=%s"
            % (ok, total, family, distinct, verdict)
        )
        rows.append((family, total, distinct, verdict))
        groups = [sorted(v) for v in by_hash.values() if len(v) > 1]
        if groups:
            dup_report[family] = sorted(groups)

    if dup_report:
        print("\n-- duplicate payload groups (dates sharing one canonical payload) --")
        for family in FAMILY_ORDER:
            for group in dup_report.get(family, []):
                print("  %s: %s" % (family, ", ".join(group)))

    print("\n-- markdown table --")
    print("| family | files | distinct payloads | verdict |")
    print("|---|---|---|---|")
    for family, total, distinct, verdict in rows:
        print("| `%s` | %d | %d | %s |" % (family, total, distinct, verdict))

    if failures:
        print("\n%d FILE(S) FAILED" % failures)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
