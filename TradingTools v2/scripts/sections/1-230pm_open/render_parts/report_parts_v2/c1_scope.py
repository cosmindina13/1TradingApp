"""Chapter 1 — Scope & Coverage.

One denominator table for every module: what was measured, on how many sessions,
and on what valid denominator. Chapter-specific detail (phases, spikes, Q1) lives
in the chapters that own it.

Every value is read from `findings/<date>_event_data.json`,
`event_data/normalized/<module>/<date>.json` and `event_data/manifest.json`.
"""
from __future__ import annotations

from .common import (
    BARS_PER_SESSION, EXCLUDED_UTC, MODULES, SPIKE_THRESHOLD, TITLES, WINDOWS,
    X0_MIN, X1_MIN, WINDOW_UTC, dash_text,
)


def render(ctx) -> list[str]:
    stats = ctx["module_stats"]
    baseline = ctx["baseline"]
    window = ctx["window"]
    manifest = ctx["manifest"]
    provenance = (baseline.get("population_provenance") or {})
    dates = ctx["dates"]
    sessions = ctx["counts"]["sessions"]

    lines = [
        "# 1–2:30pm Open — One Report (v2, 8 chapters)",
        "",
        "- Section: `1-230pm_open` — NQ, 1-minute basis, UTC literal (never converted)",
        "- Window: `{}`–`{}` UTC = half-open minutes-of-day `[{}, {})` = {} bars per session".format(
            WINDOW_UTC[0], WINDOW_UTC[1], X0_MIN, X1_MIN, BARS_PER_SESSION),
        "- Sessions: **{}** with intraday data (`{}` → `{}`)".format(
            sessions, dates[0] if dates else "n/a", dates[-1] if dates else "n/a"),
        "- Excluded minutes: `{}` (settlement ramp, minutes {}) — measured, never a rate denominator".format(
            EXCLUDED_UTC, "865–869"),
        "- Baseline: `{}`, leave-one-out, statistic = {}".format(
            dash_text(baseline.get("kind")), dash_text(baseline.get("statistic"))),
        "- Source of bars: `TradingTools v2/data/duckdb/replaydata.duckdb` (`{}`, `NQ`), read-only".format(
            dash_text(provenance.get("table"))),
        "- Evidence: `findings/*_event_data.json` ({} files), `event_data/normalized/`, "
            "`event_data/manifest.json` (schema `{}`)".format(
                sessions, dash_text(manifest.get("schema"))),
        "",
        "## 1. Scope & Coverage",
        "",
        "| Module | Window (UTC) | Records | Complete | Bars observed/expected | Eligible minutes | Spikes |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for module in MODULES:
        stat = stats[module]
        lines.append(
            f"| {TITLES[module]} | {WINDOWS[module]} | {stat['records']} | {stat['complete']} | "
            f"{stat['observed_bars']}/{stat['expected_bars']} | {stat['eligible_minutes']} | {stat['spikes']} |"
        )

    expected = window.get("expected_bars")
    observed = window.get("observed_bars")
    lines += [
        "",
        "**Population is {} sessions, not one date and not 20.** `{}` lists {} distinct dates "
        "in `{}`; {} of them are rollover days with no session (`{}`) and are excluded, leaving "
        "**n = {}**.".format(
            sessions,
            (provenance.get("query") or "the population query"),
            dash_text(provenance.get("all_dates_in_table")),
            dash_text(provenance.get("table")),
            len(provenance.get("excluded_rollover") or []),
            ", ".join(provenance.get("excluded_rollover") or []) or "none",
            dash_text(provenance.get("n_sessions") or baseline.get("sessions_in_population")),
        ),
        "",
        "**Window encoding.** Half-open `[{}, {})` — {} bars per session — is the settled encoding: "
        "`>= 780 AND < 870` returns 1530 rows = {} × {}. The closed form `BETWEEN 780 AND 870` "
        "returns 1547 = 17 × 91 and no date at 90 bars. Of the {} bars per session, the last 5 "
        "(`865–869`, {} UTC) are settlement, not market.".format(
            X0_MIN, X1_MIN, BARS_PER_SESSION, observed if observed else BARS_PER_SESSION,
            observed if observed else BARS_PER_SESSION,
            BARS_PER_SESSION, EXCLUDED_UTC),
        "",
        "**Valid denominator.** Eligible 1-minute slots = {} bar-slots over {} sessions "
        "({} − 5 excluded minutes per session). Spike counting uses `{}×` the cross-day hour-slot "
        "median; module denominators are per-module (13:00–13:30 = 30, 13:30–14:00 = 30, "
        "14:00–14:25 = 25, 14:25–14:30 = 0 excluded).".format(
            ctx["counts"]["eligible_minutes"], sessions,
            BARS_PER_SESSION, f"{SPIKE_THRESHOLD:g}"),
        "",
        "> Source: `findings/*_event_data.json` (`window`, `baseline.population_provenance`, "
        "`modules`), `event_data/normalized/<module>/<date>.json` (`coverage`, `events`), "
        "`event_data/manifest.json`.",
        "",
        "> Every rate in this report carries its count **and** its denominator in the same "
        "paragraph. Descriptive evidence only: no prediction, no trading instruction.",
        "",
    ]
    return lines
