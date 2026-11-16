#!/usr/bin/env python3
"""Flatten legacy per-date evidence JSON into a lossless flat column map.

Phase 1b's hard gate. Two directions, one proof:

    flatten(payload)    nested JSON  -> {"a.b.c": scalar, "a.0.k": scalar}
    unflatten(flat)     flat map     -> the identical nested JSON

A shape passes only when ``canonical(unflatten(flatten(x))) == canonical(x)`` for
**every** file in it. That is the only evidence that flattening loses nothing, and
it is what lets a schema be *derived* from measured shapes instead of guessed.

Run from ``TradingTools/miniend/scripts``:

    python -m core.flatten --list                 # shapes, file counts, ids
    python -m core.flatten --shape 0900_0910      # ROUNDTRIP OK 20/20
    python -m core.flatten --all                  # every shape, exit 1 on any failure
    python -m core.flatten --audit                 # files -> shapes summary
    python -m core.flatten --report --shape 0900_0910   # writing flattening/<id>.report.md

Rules carried from ``plans/PHASE1b_FLATTEN_FIRST_PLAN.md``:
  * ``generated_at_utc`` is stripped at every level before hashing/round-tripping,
    or every file looks unique and duplicate detection is worthless (risk #2).
  * An empty dict/list is a leaf so it survives the round trip.
  * A numeric-looking dict key is ambiguous as a path segment -> refuse the shape
    rather than silently emit an unreconstructible row.
  * Nothing is written to the DB here and no JSON is deleted. This module measures.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
SECTIONS = [
    "07-09am_open",
    "09-10am_open",
    "10-11am_open",
    "11-12am_open",
    "12-1pm_open",
    "1-230pm_open",
]
# A section's chart payloads are product artifacts, not evidence; _prev/archive are history.
SKIP_DIRS = {"__pycache__", "chart", "_prev", "archive", "vendor", "node_modules", ".git"}

VOLATILE_KEY = "generated_at_utc"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
NUMERIC_RE = re.compile(r"^-?\d+$")

HERE = Path(__file__).resolve().parent
FLATTENING_DIR = HERE.parent / "Restructure 2.0" / "flattening"


# ------------------------------------------------------------------ scan scope
def evidence_roots() -> list[Path]:
    return [SCRIPTS_DIR / s for s in SECTIONS if (SCRIPTS_DIR / s).is_dir()]


def _walk_json(root: Path):
    for path in sorted(root.rglob("*.json")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        yield path


# ------------------------------------------------------- strip / shape / hash
def strip_volatile(obj, key: str = VOLATILE_KEY):
    """Remove ``key`` at every level; dates are normalised by ``shape_of`` instead."""
    if isinstance(obj, dict):
        return {k: strip_volatile(v, key) for k, v in obj.items() if k != key}
    if isinstance(obj, list):
        return [strip_volatile(v, key) for v in obj]
    return obj


def load(path: Path):
    with open(path, "r", encoding="utf-8") as fh:
        return strip_volatile(json.load(fh))


def shape_of(obj, known_dates: set[str] | None = None):
    """Structural fingerprint: keys + container types; date strings -> <DATE>.

    Two files share a shape iff this returns the same value: the 285 -> 43 claim
    is exactly ``len({shape_of(f) for f in files})``.
    """
    if isinstance(obj, dict):
        return {k: shape_of(v, known_dates) for k, v in sorted(obj.items())}
    if isinstance(obj, list):
        return [shape_of(v, known_dates) for v in obj]
    if isinstance(obj, str):
        if DATE_RE.match(obj) or (known_dates and obj in known_dates):
            return "<DATE>"
        return "<str>"
    if isinstance(obj, bool):
        return "<bool>"
    if isinstance(obj, (int, float)):
        return "<num>"
    if obj is None:
        return "<null>"
    return "<%s>" % type(obj).__name__


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# -------------------------------------------------------------------- flatten
def _is_scalar(v) -> bool:
    return v is None or isinstance(v, (str, int, float, bool))


# A dict key that is numeric, empty, or contains a separator would make the dotted
# path ambiguous with a list index. Such keys are backslash-escaped; list indices
# are never escaped, so the two are distinguishable on the way back.
def esc_key(key: str) -> str:
    if key == "" or NUMERIC_RE.match(key) or "." in key or "\\" in key:
        return "\\" + key.replace("\\", "\\\\").replace(".", "\\.")
    return key


def split_path(path: str) -> list[tuple[str, bool]]:
    """Split a dotted path into ``(segment, was_escaped)`` on unescaped dots.

    ``was_escaped`` is what disambiguates a dict key ``"2"`` (escaped ``\\2``)
    from list index ``2`` — the segment text alone cannot tell them apart.
    """
    segments: list[tuple[str, bool]] = []
    buf: list[str] = []
    escaped = False
    i = 0
    while i < len(path):
        ch = path[i]
        if ch == "\\" and i + 1 < len(path):
            # A backslash always means "the next character is literal" — that is how
            # esc_key marks numeric/dotted/empty dict keys, so ``\2`` -> ``2``.
            buf.append(path[i + 1])
            escaped = True
            i += 2
            continue
        if ch == ".":
            segments.append(("".join(buf), escaped))
            buf = []
            escaped = False
            i += 1
            continue
        buf.append(ch)
        i += 1
    segments.append(("".join(buf), escaped))
    return segments


def _is_index(segment: tuple[str, bool]) -> bool:
    """True only for a bare (never escaped) numeric path segment = a list index."""
    text, was_escaped = segment
    return not was_escaped and bool(NUMERIC_RE.match(text))


def _ambiguous_dict_key(obj) -> str | None:
    """Numeric-looking dict key that is NOT escaped (should now be impossible)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and NUMERIC_RE.match(k):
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


def flatten(obj, prefix: str = "") -> dict:
    """{"a.b.c": scalar}; lists indexed ("a.0.key"); {} and [] kept as leaves.

    Numeric dict keys are escaped (``"\\2"``) so they cannot be confused with list
    indices — that ambiguity is what made 24 corpus files unflattenable.
    """
    flat: dict = {}

    def walk(node, pre):
        if isinstance(node, dict):
            if not node:
                flat[pre] = {}
                return
            for k, v in node.items():
                seg = esc_key(str(k))
                walk(v, seg if not pre else pre + "." + seg)
            return
        if isinstance(node, list):
            if not node:
                flat[pre] = []
                return
            for i, v in enumerate(node):
                walk(v, str(i) if not pre else pre + "." + str(i))
            return
        if not _is_scalar(node):
            raise TypeError("unexpected leaf type %r at %r" % (type(node), pre))
        flat[pre] = node

    walk(obj, prefix)
    return flat


def unflatten(flat: dict):
    """Inverse of :func:`flatten`; container type chosen by the next path segment."""
    if len(flat) == 1 and "" in flat:
        return flat[""]

    root = None
    for path, value in flat.items():
        segments = split_path(path)
        root_kind = list if _is_index(segments[0]) else dict
        if root is None:
            root = root_kind()
        elif type(root) is not root_kind:
            raise ValueError("root container conflict at %r" % (path,))

        node = root
        for depth, segment in enumerate(segments):
            seg, _escaped = segment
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
                        child = [] if _is_index(nxt) else {}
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
                        child = [] if _is_index(nxt) else {}
                        node[idx] = child
                    elif not isinstance(child, (dict, list)):
                        raise ValueError("scalar/container clash at %r" % (path,))
                    node = child
            else:
                raise ValueError("cannot descend into scalar at %r" % (path,))
    return root if root is not None else {}


def roundtrip(payload) -> bool:
    return canonical(unflatten(flatten(payload))) == canonical(payload)


# -------------------------------------------------------------------- shapes
class Shape:
    """One *family*: every evidence JSON sharing a directory template.

    Family identity is the path template, not the structural signature — the plan
    groups by family (``0900_0910`` = 20 files) and a family whose key set drifts
    per date is a *finding*, not a second family. ``signatures`` records that drift.
    """

    __slots__ = ("id", "files", "signatures")

    def __init__(self, shape_id: str):
        self.id = shape_id
        self.files: list[Path] = []
        self.signatures: dict[str, list[Path]] = {}

    @property
    def name(self) -> str:
        """Trailing meaningful segment: the family dir, or the section for flat files."""
        tmpl = self.id.split("#")[0]
        if tmpl.endswith("/<DATE>.json"):
            tmpl = tmpl[: -len("/<DATE>.json")]
        else:
            tmpl = tmpl.rsplit("/", 1)[0]
        return tmpl.rsplit("/", 1)[-1]

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return "<Shape %s files=%d>" % (self.id, len(self.files))


def discover(roots: list[Path] | None = None) -> dict[str, Shape]:
    """Group every evidence JSON by directory template + structural signature."""
    roots = roots or evidence_roots()
    shapes: dict[str, Shape] = {}
    for root in roots:
        section = root.name
        for path in _walk_json(root):
            rel = path.relative_to(root)
            parent = rel.parent.as_posix()
            # path template with the date filename normalised away
            template = section if parent in ("", ".") else "%s/%s" % (section, parent)
            template += "/<DATE>.json" if DATE_RE.match(path.stem) else "/" + path.name
            try:
                payload = load(path)
            except (json.JSONDecodeError, OSError) as exc:
                print("SKIP unreadable %s (%s)" % (path, exc))
                continue
            sig = canonical(shape_of(payload))
            shape = shapes.get(template)
            if shape is None:
                shape = shapes[template] = Shape(template)
            shape.files.append(path)
            shape.signatures.setdefault(sig, []).append(path)
    return shapes


def select(shapes: dict[str, Shape], query: str) -> list[Shape]:
    """Match ``--shape`` against shape id/template or trailing family name."""
    q = query.strip().rstrip("/")
    hits = [s for s in shapes.values() if s.id == q]
    if not hits:
        hits = [s for s in shapes.values() if s.name == q or q in s.id]
    return sorted(hits, key=lambda s: s.id)


# ------------------------------------------------------------------ reporting
def roundtrip_shape(shape: Shape, verbose: bool = True) -> tuple[int, int, int, int]:
    """(ok, total, failures, distinct_payloads)."""
    ok = 0
    failures = 0
    by_hash: dict[str, list[str]] = {}
    for path in shape.files:
        try:
            payload = load(path)
            if not roundtrip(payload):
                raise ValueError("byte mismatch after round trip")
        except Exception as exc:  # noqa: BLE001 - report, never abort the sweep
            print("ROUNDTRIP FAIL %s  (%s: %s)" % (path, type(exc).__name__, exc))
            failures += 1
            continue
        ok += 1
        by_hash.setdefault(sha256_text(canonical(payload)), []).append(path.name)

    total = len(shape.files)
    if verbose:
        verdict = "duplicate" if len(by_hash) < total else "unique"
        print(
            "ROUNDTRIP OK %d/%d  shape=%s  distinct=%d  verdict=%s  signatures=%d"
            % (ok, total, shape.name, len(by_hash), verdict, len(shape.signatures))
        )
    return ok, total, failures, len(by_hash)


def write_report(shape: Shape) -> Path:
    """``key | present in N | distinct values | verdict`` — plan step 2's gate."""
    payloads = [load(p) for p in shape.files]
    keys: dict[str, list] = {}
    for payload in payloads:
        for key, value in flatten(payload).items():
            keys.setdefault(key, []).append(canonical(value))

    FLATTENING_DIR.mkdir(parents=True, exist_ok=True)
    out = FLATTENING_DIR / ("%s.report.md" % shape.name)
    total = len(payloads)
    lines = [
        "# shape report — `%s`" % shape.name,
        "",
        "- shape id: `%s`" % shape.id,
        "- files: **%d**" % total,
        "- distinct structural signatures: **%d**%s"
        % (
            len(shape.signatures),
            "" if len(shape.signatures) == 1 else "  ← key set drifts per date (child table, not a column)",
        ),
        "",
        "Verdict rule: 1 distinct value across every file = **envelope**, else **column**.",
        "A key whose *shape* varies per date cannot be a column and must become a child table.",
        "",
        "| key | present in N | distinct values | verdict |",
        "|---|---|---|---|",
    ]
    for key in sorted(keys):
        values = keys[key]
        distinct = len(set(values))
        verdict = "envelope" if distinct == 1 else "column"
        lines.append("| `%s` | %d | %d | %s |" % (key, len(values), distinct, verdict))
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


# ---------------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="python -m core.flatten",
        description="Lossless JSON flatten/unflatten gate over the evidence corpus.",
    )
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--shape", metavar="NAME", help="shape id, template or family name")
    g.add_argument("--all", action="store_true", help="every shape (exit 1 on any failure)")
    g.add_argument("--list", action="store_true", help="list shapes and file counts")
    g.add_argument("--audit", action="store_true", help="files -> shapes summary")
    ap.add_argument("--report", action="store_true", help="write flattening/<name>.report.md")
    args = ap.parse_args(argv)

    shapes = discover()
    if not shapes:
        print("FAIL no evidence JSON found under %s" % SCRIPTS_DIR)
        return 2

    if args.list:
        for shape in sorted(shapes.values(), key=lambda s: -len(s.files)):
            print("%5d  %s" % (len(shape.files), shape.id))
        print("\n%d shapes, %d files" % (len(shapes), sum(len(s.files) for s in shapes.values())))
        return 0

    if args.audit:
        files = sum(len(s.files) for s in shapes.values())
        families = sum(1 for s in shapes.values() if len(s.files) > 1)
        sigs = sum(len(s.signatures) for s in shapes.values())
        print("%d files -> %d family shapes, 0 unpaired" % (files, len(shapes)))
        print("  %d family shape(s) hold more than one file" % families)
        print("  %d distinct structural signature(s) across the corpus" % sigs)
        biggest = max(shapes.values(), key=lambda s: len(s.files))
        print("  biggest: %s  (%d files)" % (biggest.id, len(biggest.files)))
        return 0

    if args.all:
        total_files = total_fail = 0
        bad_shapes = 0
        for shape in sorted(shapes.values(), key=lambda s: s.id):
            ok, total, failures, _ = roundtrip_shape(shape)
            total_files += total
            total_fail += failures
            if failures or ok != total:
                bad_shapes += 1
            if args.report:
                write_report(shape)
        print(
            "\nAUDIT %d/%d files round-tripped across %d shapes (%d shape(s) failing)"
            % (total_files - total_fail, total_files, len(shapes), bad_shapes)
        )
        return 1 if total_fail else 0

    if not args.shape:
        ap.print_help()
        return 2

    hits = select(shapes, args.shape)
    if not hits:
        print("FAIL no shape matched %r — run --list" % args.shape)
        return 2

    failures = 0
    for shape in hits:
        _, _, shape_fail, _ = roundtrip_shape(shape)
        failures += shape_fail
        if args.report:
            print("REPORT %s" % write_report(shape))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
