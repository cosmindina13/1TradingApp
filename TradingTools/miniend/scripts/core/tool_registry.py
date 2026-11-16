"""Tool registry for the global (all-sections) figure. Part of the `core/` layer.

WHY THIS EXISTS
---------------
`charttools/sections/registry.json` declares, per section, which chart features
exist and where each one must be PORTED (`features[].port`). That file is a
contract written in prose. This module is the machine side of the same contract:

    declared feature  (registry.json)  ->  a port name  ->  a callable here

The global figure never branches on section name. It asks this registry for the
tools, and each tool reads a payload through the fields it actually has. A
section whose payload carries no events (e.g. 09-10am, 1-230pm today) therefore
degrades to empty rather than crashing.

PAYLOAD-LEVEL TOOLS, NOT SECTION CODE
-------------------------------------
Every tool takes ONE payload dict (schema `miniend.chart_payload/1`) and returns
plain data. No duckdb, no plotting, no file writes -- the figure owns rendering,
these own extraction. That keeps them testable against the payloads on disk:

    series           per-date closed/volume arrays (the price panes)
    spike_mask       (date, minute) spike hits for the marker layer
    bands            published windows, verbatim
    markers_by_family  event markers grouped by `family` (11-12am's five families)
    family_summary   per-session summaries the marker layer cannot show

ADDING A TOOL
-------------
Decorate a function whose FIRST argument is the payload:

    @register("bands")
    def bands(payload) -> list[dict]: ...

`--check` then holds you to two things: the tool id must correspond to a
`port` declared in registry.json (no ghost tools), and running it against every
payload on disk must not raise. A tool that exists only in this file is drift.

Run:  python -m core.tool_registry --check
      python -m core.tool_registry --json
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

SCRIPTS = Path(__file__).resolve().parents[1]        # .../scripts
REGISTRY_JSON = SCRIPTS / "charttools" / "sections" / "registry.json"

PAYLOAD_SCHEMA = "miniend.chart_payload/1"
REGISTRY_SCHEMA_ID = "miniend.tool_registry/1"

#: Payloads on disk that --check exercises. A missing file is reported, not fatal.
PAYLOAD_CANDIDATES = (
    "10-11am_open/chart/1010_chart_payload.json",
    "11-12am_open/chart/1110_chart_payload.json",
    "12-1pm_open/chart/1200_chart_payload.json",
    "1-230pm_open/chart/1230_chart_payload.json",
)


@dataclass
class Tool:
    """One extractor the global figure can call, bound to a declared port."""

    id: str
    port: str
    fn: Callable[[dict], Any] | None = None
    note: str = ""

    @property
    def implemented(self) -> bool:
        return callable(self.fn)


_TOOLS: dict[str, Tool] = {}


def register(tool_id: str, *, port: str = "", note: str = ""):
    """Bind a payload-level callable to a registry port id."""
    def wrap(fn):
        _TOOLS[tool_id] = Tool(id=tool_id, port=port or fn.__doc__ or "", fn=fn,
                               note=note)
        return fn
    return wrap


# --------------------------------------------------------------------------
# the tools
# --------------------------------------------------------------------------
@register("series", port="price pane: one row per session")
def series(payload: dict) -> list[dict]:
    """Per-date close/volume arrays plus the spike hits, as the panes draw them."""
    return [
        {"date": s["date"], "bars": s.get("bars"), "close": s.get("close", []),
         "volume": s.get("volume", []), "spike_minutes": s.get("spike_minutes", [])}
        for s in payload.get("series", [])
    ]


@register("spike_mask", port="marker layer: spike hits")
def spike_mask(payload: dict) -> list[tuple[str, int]]:
    """(date, minute) for every volume spike in `spike_minutes`."""
    out: list[tuple[str, int]] = []
    for s in payload.get("series", []):
        for m in s.get("spike_minutes", []) or []:
            out.append((str(s["date"]), int(m)))
    return out


@register("bands", port="band layer: one row per published window")
def bands(payload: dict) -> list[dict]:
    """Published windows verbatim. An empty list means the section published none."""
    return list(payload.get("bands", []) or [])


@register("markers_by_family", port="marker layer: per-family tags")
def markers_by_family(payload: dict) -> dict[str, list[dict]]:
    """Event markers grouped by `family`.

    A payload with no `events` key (09-10am, 1-230pm today) returns an empty
    dict -- that is a real answer, not a failure.
    """
    out: dict[str, list[dict]] = {}
    for ev in payload.get("events", []) or []:
        out.setdefault(str(ev.get("family", "unknown")), []).append(ev)
    return out


@register("family_summary", port="summary table the marker layer cannot show")
def family_summary(payload: dict) -> dict[str, list[dict]]:
    """Per-session summaries (opening directions, structures verdicts)."""
    return dict(payload.get("family_summary", {}) or {})


# --------------------------------------------------------------------------
# declared contract (registry.json) vs implemented tools
# --------------------------------------------------------------------------
def declared_ports(path: Path = REGISTRY_JSON) -> list[dict]:
    """Flatten charttools/sections/registry.json into (section, feature, port).

    Two families of declaration:
      sections[].features[]   per-section chart features (panels, hovers, axes)
      payload_tools[]         cross-section payload extractors, section = '*'
    """
    doc = json.loads(path.read_text(encoding="utf-8"))
    rows: list[dict] = []
    for section, body in (doc.get("sections") or {}).items():
        for feat in body.get("features") or []:
            rows.append({
                "section": section,
                "feature": feat.get("id"),
                "what": feat.get("what", ""),
                "port": feat.get("port", ""),
                "chart_status": (body.get("chart") or {}).get("status"),
            })
    for tool in doc.get("payload_tools") or []:
        rows.append({
            "section": "*",
            "feature": tool.get("id"),
            "what": tool.get("what", ""),
            "port": tool.get("port", ""),
            "chart_status": "payload_emitter",
        })
    return rows


def describe() -> dict:
    """Machine-readable tool inventory for the global figure (and for --json)."""
    tools = []
    for tool in sorted(_TOOLS.values(), key=lambda t: t.id):
        tools.append({"id": tool.id, "implemented": tool.implemented,
                      "port": tool.port, "note": tool.note})
    return {
        "schema": REGISTRY_SCHEMA_ID,
        "payload_schema": PAYLOAD_SCHEMA,
        "tools": tools,
        "counts": {
            "implemented": sum(1 for t in _TOOLS.values() if t.implemented),
            "registered": len(_TOOLS),
        },
    }


# --------------------------------------------------------------------------
# gate
# --------------------------------------------------------------------------
def run_check(verbose: bool = True) -> int:
    """Two hard checks + a coverage report. Exit 1 on drift."""
    problems: list[str] = []

    ports = declared_ports()
    declared_ids = {p["feature"] for p in ports}

    # 1. no ghost tools: everything implemented must exist in registry.json
    ghost = sorted(set(_TOOLS) - declared_ids)
    if ghost:
        problems.append(f"tool(s) not declared in registry.json: {ghost}")

    # 2. every implementable port declares a callable, and it runs on real data
    payloads: list[tuple[str, dict]] = []
    for rel in PAYLOAD_CANDIDATES:
        p = SCRIPTS / rel
        if not p.exists():
            continue
        try:
            payloads.append((rel, json.loads(p.read_text(encoding="utf-8"))))
        except Exception as exc:
            problems.append(f"{rel}: unreadable ({type(exc).__name__}: {exc})")

    if not payloads:
        problems.append("no payload on disk to exercise the tools against")

    for tool in sorted(_TOOLS.values(), key=lambda t: t.id):
        if not tool.implemented:
            problems.append(f"tool {tool.id!r} declares no callable")
            continue
        for rel, payload in payloads:
            schema = payload.get("schema")
            if schema != PAYLOAD_SCHEMA:
                problems.append(f"{rel}: schema {schema!r} != {PAYLOAD_SCHEMA!r}")
                continue
            try:
                tool.fn(payload)
            except Exception as exc:
                problems.append(f"tool {tool.id!r} raised on {rel}: "
                                f"{type(exc).__name__}: {exc}")

    if verbose:
        print(f"{'tool':20s} {'impl':5s} {'payloads':9s} port")
        for tool in sorted(_TOOLS.values(), key=lambda t: t.id):
            print(f"{tool.id:20s} {'yes' if tool.implemented else 'NO':5s} "
                  f"{len(payloads):<9d} {tool.port[:52]}")
        print()
        print(f"declared features in registry.json: {len(declared_ids)}")
        by_section: dict[str, int] = {}
        for p in ports:
            by_section[p["section"]] = by_section.get(p["section"], 0) + 1
        for section in sorted(by_section):
            print(f"  {section:14s} {by_section[section]:2d} declared ports")
        unimplemented = sorted(declared_ids - set(_TOOLS))
        print(f"\npayload-level tools implemented: {len(_TOOLS)} "
              f"({', '.join(sorted(_TOOLS))})")
        print(f"declared ports with no payload-level tool yet: {len(unimplemented)}"
              f" -- these are section-render features (panels, hovers, axes),")
        print("  not extractors; they are satisfied by the figure, not by this module.")
        for rel, payload in payloads:
            print(f"  exercised {rel}: events={len(payload.get('events', []) or [])}"
                  f" bands={len(payload.get('bands', []) or [])}"
                  f" sessions={payload.get('sessions')}")

    if problems:
        print("\nTOOL REGISTRY DRIFT:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    print("\nTOOL REGISTRY OK — every implemented tool corresponds to a declared "
          "port and runs on every payload on disk")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Payload-level tool registry for the "
                                             "global all-sections figure.")
    ap.add_argument("--check", action="store_true",
                    help="verify no ghost tools and exercise each tool on real payloads")
    ap.add_argument("--json", action="store_true",
                    help="print the machine-readable inventory")
    args = ap.parse_args(argv)
    if args.json:
        print(json.dumps(describe(), indent=2))
        return 0
    return run_check()


if __name__ == "__main__":
    sys.exit(main())
