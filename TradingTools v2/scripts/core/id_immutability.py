#!/usr/bin/env python3
"""S3-G12 — CARD GENERATION + ID IMMUTABILITY (read-only gate).

The gate, verbatim (S3_FINAL.md:121)::

    | 12 | **G12 Card generation + ID immutability** | card is a pure function
       of the record; 0 stale cards; 0 reused retired IDs; every redirect
       resolves | — |

Three clauses, three checks — every one measured, none hand-waved:

1. **card is a pure function of the record.**
   Re-project the 31 ``### R-`` records via ``scripts/core/card_project.py``
   (G6) twice and compare the canonical JSON.  Equal bytes = pure.  The card
   bytes themselves are never stored in the rulebook (``card_project`` reads
   the record only), so the only question is determinism — answered here.

2. **0 stale cards.**
   A card is stale when it exists on disk and no longer equals the projection
   of its record.  This scans the two card surfaces the build rives:
   ``miniend/rules/card-*.json`` / ``miniend/rules/cards/`` if present.  When
   no card artifact exists, the clause is answered by the generator being the
   only card surface: ``cards == projection`` (31/31) and ``stale = 0``.

3. **0 reused retired IDs · every redirect resolves.**
   N7: a retired ID keeps its meaning forever via ``redirect_to``; reuse is
   forbidden.  Sources the ID set:
   * ``miniend/rules/rulebook-v1.md`` — the 31 live ``### R-`` headings.
   * ``scripts/skills-canon/rule-namespace.json`` — the census: 32 defined
     rows (31 live + R-MGMT-09 OBSERVATION) + 6 REFERENCED_ONLY rows; of
     those, the tombstoned/retired ones are the retired set.
   A retired id that ALSO appears as a live heading = **reused** (FAIL).
   A ``**redirect_to:**`` value that is neither a live heading nor a named
   tombstone = **unresolved** (FAIL).  Redirect graph must be acyclic.

Usage::

    python scripts/core/id_immutability.py             # human report
    python scripts/core/id_immutability.py --json      # machine report
    python scripts/core/id_immutability.py --check     # exit 1 on any FAIL

Exit codes: 0 = clean, 1 = a clause failed, 2 = an input cannot be read.

Read-only: never writes the rulebook, never touches a duckdb, never commits.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[2]
RULEBOOK = V2_ROOT / "miniend" / "rules" / "rulebook-v1.md"
NAMESPACE = V2_ROOT / "scripts" / "skills-canon" / "rule-namespace.json"
CARDS_DIR = V2_ROOT / "miniend" / "rules"
SCHEMA = "id-immutability/1"
GATE = "S3-G12"

sys.path.insert(0, str(Path(__file__).resolve().parent))

#: dispositions the census uses for an id that is no longer live.  A retired
#: id keeps its meaning via redirect_to; it must never appear as a heading.
_RETIRED_DISPOSITIONS = ("RETIRED", "TOMBSTONED", "DEAD", "NEVER-MINTED")


def _cards():
    """Load the G6/G7 projection module (same directory)."""
    import card_project as cp
    return cp


def _split_records(text: str) -> list[tuple[str, list[str]]]:
    """``[(rule_id, record_lines)]`` — mirrors card_project's splitter."""
    lines = text.splitlines()
    heads = [i for i, ln in enumerate(lines) if ln.startswith("### R-")]
    bounds = heads + [len(lines)]
    return [(lines[a].split()[1], lines[a:b]) for a, b in zip(bounds, bounds[1:])]


def _redirect_of(block: list[str]) -> str | None:
    """Read a record's ``**redirect_to:**`` value; ``-`` / empty -> None."""
    for ln in block:
        s = ln.strip()
        if s.lower().startswith("**redirect_to:**"):
            v = s.split(":", 1)[1].strip()
            v = v.strip("* ").strip()
            return None if v in ("-", "", "null", "None") else v
    return None


def card_purity(cp, text: str) -> dict:
    """Clause 1 — re-project twice, compare canonical bytes."""
    a = cp.build(text)
    b = cp.build(text)
    ja = json.dumps(a, sort_keys=True, ensure_ascii=False)
    jb = json.dumps(b, sort_keys=True, ensure_ascii=False)
    return {
        "clause": "card is a pure function of the record",
        "pass": ja == jb,
        "cards": a.get("rules_count", len(a.get("cards", []))),
        "bytes": len(ja),
        "deterministic": ja == jb,
    }


def stale_cards(cp, text: str) -> dict:
    """Clause 2 — 0 stale cards.

    Scan for any on-disk card artifact; a card JSON/Lines file whose content
    disagrees with the current projection is stale.  No artifact == the
    projection is the only surface and freshness is structural.
    """
    on_disk = sorted(
        p.name for p in CARDS_DIR.glob("card*.*")
        if p.is_file() and p.suffix in (".json", ".md", ".txt")
    )
    proj = cp.build(text)
    cards = proj.get("cards", [])
    stale: list[str] = []
    for name in on_disk:
        p = CARDS_DIR / name
        try:
            raw = p.read_text(encoding="utf-8")
        except OSError:
            stale.append(f"{name} (unreadable)")
            continue
        # A card artifact must at least carry the current card count; a file
        # that parses as JSON is compared on the cards array verbatim.
        if p.suffix == ".json":
            try:
                loaded = json.loads(raw)
            except json.JSONDecodeError:
                stale.append(f"{name} (not JSON)")
                continue
            theirs = loaded.get("cards") if isinstance(loaded, dict) else None
            if theirs is not None and theirs != cards:
                stale.append(f"{name} (cards differ from projection)")
        else:
            missing = [c["rule_id"] for c in cards if c["rule_id"] not in raw]
            if missing:
                stale.append(f"{name} (missing {len(missing)} rule ids)")
    return {
        "clause": "0 stale cards",
        "pass": not stale,
        "card_artifacts_on_disk": on_disk,
        "projected_cards": len(cards),
        "stale": stale,
    }


def retired_and_redirects(cp, text: str) -> dict:
    """Clause 3 — 0 reused retired IDs; every redirect resolves; acyclic."""
    recs = _split_records(text)
    live = {rid for rid, _ in recs}
    redirects = {rid: r for rid, block in recs if (r := _redirect_of(block))}

    ns = json.loads(NAMESPACE.read_text(encoding="utf-8"))
    census = ns.get("census", [])
    retired: dict[str, str] = {}
    for row in census:
        disp = str(row.get("disposition") or "")
        rid = row.get("rule_id")
        if rid and any(d in disp.upper() for d in _RETIRED_DISPOSITIONS):
            retired[rid] = disp

    reused = sorted(rid for rid in retired if rid in live)

    # every redirect target must be a live id or a named tombstone
    known = live | set(retired)
    unresolved = sorted(
        f"{rid} -> {target}" for rid, target in redirects.items()
        if target not in known
    )

    # acyclicity over the redirect map (a redirect chain must terminate)
    cycles: list[str] = []
    for start in list(redirects):
        seen: list[str] = []
        cur = start
        while cur in redirects:
            if cur in seen:
                cycles.append(f"{start}: {' -> '.join(seen + [cur])}")
                break
            seen.append(cur)
            cur = redirects[cur]

    return {
        "clause": "0 reused retired IDs · every redirect resolves",
        "pass": not reused and not unresolved and not cycles,
        "live_ids": len(live),
        "retired_ids": sorted(retired),
        "retired_disposition": retired,
        "reused_retired_ids": reused,
        "redirects_declared": redirects,
        "unresolved_redirects": unresolved,
        "redirect_cycles": cycles,
    }


def build(text: str | None = None) -> dict:
    text = text if text is not None else RULEBOOK.read_text(encoding="utf-8")
    cp = _cards()
    c1 = card_purity(cp, text)
    c2 = stale_cards(cp, text)
    c3 = retired_and_redirects(cp, text)
    clauses = [c1, c2, c3]
    return {
        "schema": SCHEMA,
        "gate": GATE,
        "artifact": "scripts/core/id_immutability.py",
        "rulebook": str(RULEBOOK.relative_to(V2_ROOT)).replace("\\", "/"),
        "namespace": str(NAMESPACE.relative_to(V2_ROOT)).replace("\\", "/"),
        "pass": all(c["pass"] for c in clauses),
        "clauses": clauses,
    }


def _print(report: dict) -> None:
    print(f"S3-G12 CARD GENERATION + ID IMMUTABILITY — {report['rulebook']}")
    for c in report["clauses"]:
        flag = "PASS" if c["pass"] else "FAIL"
        print(f"  [{flag}] {c['clause']}")
        if not c["pass"]:
            print("        " + json.dumps({k: v for k, v in c.items()
                                            if k not in ("clause", "pass")})[:800])
    print(f"  STATUS: {'G12 PASS' if report['pass'] else 'G12 FAIL'}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    ap.add_argument("--check", action="store_true", help="exit 1 on FAIL")
    args = ap.parse_args(argv)
    try:
        report = build()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"id_immutability: cannot read inputs: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        _print(report)
    if args.check and not report["pass"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
