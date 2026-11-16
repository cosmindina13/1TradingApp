"""Global figure spec builder: one pane per section, ordered by window, paginated.

Pure data; renders nothing. Extraction is delegated to core.tool_registry, so the
figure never branches on a section name. A missing payload key is reported as
MISSING (figure["missing"] / ["warnings"]), never rendered as an empty result:
an absent key and a measured zero are different facts.

Run: python -m charttools.shell --default --print
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from core import tool_registry  # noqa: E402  (needs the sys.path insert above)

FIGURE_SCHEMA = "miniend.figure/1"
REGISTRY_JSON = SCRIPTS / "charttools" / "sections" / "registry.json"
DEFAULT_PAYLOADS = ("10-11am_open/chart/1010_chart_payload.json",
                    "11-12am_open/chart/1110_chart_payload.json",
                    "12-1pm_open/chart/1200_chart_payload.json",
                    "1-230pm_open/chart/1230_chart_payload.json")


# window normalisation (payloads carry a dict; str/list handled defensively)
def _hm(minutes: Any) -> str:
    """720 -> '12:00'; anything non-numeric passes through as text."""
    try:
        m = int(minutes)
    except (TypeError, ValueError):
        return str(minutes)
    return f"{m // 60:02d}:{m % 60:02d}"

def _to_minutes(value: Any) -> int | None:
    """720 or '12:00' (or '12:00-13:00') -> 720; None when unreadable."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and ":" in value:
        try:
            h, m = value.split("-")[0].strip().split(":")
            return int(h) * 60 + int(m)
        except ValueError:
            return None
    return None

def window_bounds(payload: dict) -> tuple[int | None, str]:
    """(start minute, 'HH:MM-HH:MM' label) for a payload window of any shape."""
    win, start, label = payload.get("window"), None, ""
    if isinstance(win, dict):
        mod = win.get("minutes_of_day") or win.get("minutes")
        utc = win.get("utc") or win.get("labels")
        if isinstance(mod, (list, tuple)) and mod:
            start = _to_minutes(mod[0])
            label = f"{_hm(mod[0])}-{_hm(mod[1])}" if len(mod) > 1 else _hm(mod[0])
        if isinstance(utc, (list, tuple)) and len(utc) >= 2:
            label = f"{utc[0]}-{utc[1]}"
    elif isinstance(win, str):
        start, label = _to_minutes(win), win
    elif isinstance(win, (list, tuple)) and win:
        start = _to_minutes(win[0])
        label = f"{_hm(win[0])}-{_hm(win[1])}" if len(win) >= 2 else _hm(win[0])
    return start, (label or (_hm(start) if start is not None else "?"))

def _registry_windows() -> dict[str, dict]:
    """section -> {start, label} from registry.json: the order/label authority."""
    try:
        doc = json.loads(REGISTRY_JSON.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: dict[str, dict] = {}
    for section, body in (doc.get("sections") or {}).items():
        wm = body.get("window_min")
        if isinstance(wm, (list, tuple)) and len(wm) >= 2:
            out[section] = {"start": int(wm[0]), "label": f"{_hm(wm[0])}-{_hm(wm[1])}"}
    return out


# payloads -> panes -> figure
def load_payloads(paths) -> list[tuple[str, dict]]:
    """[(path, payload_dict)] in the order given; raises on unreadable/invalid json."""
    loaded: list[tuple[str, dict]] = []
    for raw in paths:
        path = str(raw)
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(doc, dict):
            raise ValueError(f"{path}: payload is {type(doc).__name__}, expected object")
        loaded.append((path, doc))
    return loaded

def build_pane(path: str, payload: dict) -> dict:
    """One section pane: payload fields verbatim + every registry extractor."""
    spike_mask = tool_registry.spike_mask(payload)
    return {
        "section": payload.get("section"),
        "window": payload.get("window"),
        "minutes": payload.get("minutes"),
        "sessions": payload.get("sessions"),
        "instrument": payload.get("instrument"),
        "focus": payload.get("focus"),
        "source": path,
        "series": tool_registry.series(payload),
        "spike_mask": spike_mask,
        "bands": tool_registry.bands(payload),
        "markers": tool_registry.markers_by_family(payload),
        "summary": tool_registry.family_summary(payload),
        "has_events": "events" in payload,      # presence, not truthiness
        "has_bands": "bands" in payload,
        "spike_count": len(set(spike_mask)),
    }

def build_figure(paths, per_page: int = 1) -> dict:
    """Order panes by window start, chunk into pages, tally totals + missing families."""
    per_page = max(1, int(per_page))
    registry = _registry_windows()
    panes: list[dict] = []
    for path, payload in load_payloads(paths):
        pane = build_pane(path, payload)
        reg = registry.get(pane["section"]) or {}
        start, label = window_bounds(payload)
        if start is None:
            start = reg.get("start")
        pane["order_key"] = start if start is not None else 10 ** 6
        pane["window_label"] = label if label != "?" else (reg.get("label") or
                                                           str(pane.get("window")))
        panes.append(pane)

    panes.sort(key=lambda p: (p["order_key"], str(p["section"])))
    pages = [{"page": n + 1,
              "pane_indexes": list(range(pg, min(pg + per_page, len(panes))))}
             for n, pg in enumerate(range(0, len(panes), per_page))]
    missing_events = [p["section"] for p in panes if not p["has_events"]]
    missing_bands = [p["section"] for p in panes if not p["has_bands"]]
    warnings = [f"{s}: no 'events' key in payload - event family MISSING, not empty"
                for s in missing_events]
    warnings += [f"{s}: no 'bands' key in payload - band layer MISSING, not empty"
                 for s in missing_bands]
    return {
        "schema": FIGURE_SCHEMA,
        "panes": panes,
        "pages": pages,
        "totals": {
            "panes": len(panes),
            "pages": len(pages),
            "sessions": max([p["sessions"] or 0 for p in panes] or [0]),
            "spikes": sum(p["spike_count"] for p in panes),
            "bands": sum(len(p["bands"]) for p in panes),
        },
        "missing": {"events": missing_events, "bands": missing_bands},
        "warnings": warnings,
    }


def render_summary(figure: dict) -> str:
    t = figure["totals"]
    head = (f"FIGURE {figure['schema']}  panes={t['panes']} pages={t['pages']} "
            f"sessions={t['sessions']} spikes={t['spikes']} bands={t['bands']}")
    lines = [head,
             f"missing events: {figure['missing']['events']}; "
             f"missing bands: {figure['missing']['bands']}",
             f"{'SECTION':<20}{'WINDOW':<15}{'MIN':>4}{'SPIKES':>8}{'BANDS':>9}{'EVENTS':>9}"]
    for pane in figure["panes"]:
        # An absent key is MISSING; a present-but-empty key is a measured 0.
        events = sum(len(v) for v in pane["markers"].values()) if pane["has_events"] else "MISSING"
        bands = len(pane["bands"]) if pane["has_bands"] else "MISSING"
        lines.append(f"{str(pane['section']):<20}{str(pane.get('window_label')):<15}"
                     f"{len(pane['minutes'] or []):>4}{pane['spike_count']:>8}"
                     f"{bands!s:>9}{events!s:>9}")
    return "\n".join(lines)

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Global all-sections figure SPEC builder.")
    ap.add_argument("--payload", action="append", metavar="PATH", help="payload json (repeatable)")
    ap.add_argument("--default", action="store_true", help="the four section payloads on disk")
    ap.add_argument("--per-page", type=int, default=1, metavar="N")
    ap.add_argument("--json", metavar="PATH", help="write the figure spec here")
    ap.add_argument("--print", dest="do_print", action="store_true", help="print summary")
    args = ap.parse_args(argv)

    paths = list(args.payload or DEFAULT_PAYLOADS)
    try:
        figure = build_figure(paths, per_page=args.per_page)
    except (OSError, ValueError) as exc:
        # A payload that cannot be read is not an empty figure -- say which one.
        print(f"cannot build figure: {exc}", file=sys.stderr)
        return 2
    if not figure["panes"]:
        print("empty figure: zero panes built", file=sys.stderr)
        return 2
    if args.json:
        Path(args.json).write_text(json.dumps(figure, indent=2), encoding="utf-8")
    if args.do_print or not (args.json or args.payload or args.default):
        print(render_summary(figure))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
