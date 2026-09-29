"""Volume-spike evidence for 11-12am.

The generic structural detectors answer "did a shape occur". This module answers
"when did the hour actually get busy", which is usually the more useful filter
for deciding which sessions to study by hand.

Two independent readings, deliberately kept separate:
  * local expansion  - bar volume vs the preceding 30 minutes
  * hour-level regime - this hour's mean vs the session's own 10:00-13:00 mean

Baseline is per-session. Cross-session comparison is left to the composer, which
must use prior sessions only.
"""
from __future__ import annotations

import argparse
import json
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

import section_config as cfg

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE / "event_data"
CONTRACT = "miniend.result/1.0"

# Local baseline window (minutes) used for a per-bar expansion ratio.
LOCAL_BASELINE_MIN = 30
# Multiple of the local baseline that marks a high-volume candidate bar.
SPIKE_RATIO = 1.3
# Minimum number of contiguous spike bars before calling it an episode.
MIN_EPISODE_BARS = 2
# Session-level reference window for the hour-regime comparison.
REGIME_START, REGIME_END = "10:00:00", "13:00:00"


def connection():
    return duckdb.connect(cfg.DB_PATH, read_only=True)


def available_days() -> list[date]:
    conn = connection()
    try:
        return [row[0] for row in conn.execute(
            "SELECT DISTINCT CAST(bucket AS DATE) FROM bars_1min WHERE instrument = ? ORDER BY 1",
            [cfg.INSTRUMENT]).fetchall()]
    finally:
        conn.close()


def detect_episodes(bars: list[tuple], baseline_minutes: int = LOCAL_BASELINE_MIN,
                    spike_ratio: float = SPIKE_RATIO, min_bars: int = MIN_EPISODE_BARS) -> list[dict[str, Any]]:
    """Contiguous runs of bars at or above `spike_ratio` x the trailing mean.

    The baseline is the mean of the `baseline_minutes` bars immediately before
    each candidate bar, so a spike is judged against its own local context and
    not against a fixed number.
    """
    episodes: list[dict[str, Any]] = []
    current: list[tuple] = []
    for index, bar in enumerate(bars):
        if index == 0:
            continue
        window = bars[max(0, index - baseline_minutes):index]
        if not window:
            continue
        mean = sum(w[5] for w in window) / len(window)
        if mean <= 0:
            continue
        ratio = bar[5] / mean
        if ratio >= spike_ratio:
            current.append((bar, ratio))
        else:
            if len(current) >= min_bars:
                episodes.append(current)
            current = []
    if len(current) >= min_bars:
        episodes.append(current)
    return [_episode(e) for e in episodes]


def _episode(bars: list[tuple]) -> dict[str, Any]:
    ratios = [r for _, r in bars]
    volumes = [b[5] for b, _ in bars]
    return {
        "start_utc": bars[0][0][0].strftime("%H:%M"),
        "end_utc": bars[-1][0][0].strftime("%H:%M"),
        "duration_min": len(bars),
        "peak_ratio": round(max(ratios), 2),
        "mean_ratio": round(sum(ratios) / len(ratios), 2),
        "peak_volume": max(volumes),
        "mean_volume": round(sum(volumes) / len(volumes), 1),
    }


def run_day(day: date) -> dict[str, Any]:
    conn = connection()
    try:
        bars = conn.execute(
            "SELECT bucket, open, high, low, close, volume FROM bars_1min "
            "WHERE instrument = ? AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [cfg.INSTRUMENT, f"{day.isoformat()} {cfg.SCAN_START}", f"{day.isoformat()} {cfg.SCAN_END}"],
        ).fetchall()
        regime = conn.execute(
            "SELECT bucket, volume FROM bars_1min "
            "WHERE instrument = ? AND bucket >= ? AND bucket <= ? ORDER BY bucket",
            [cfg.INSTRUMENT, f"{day.isoformat()} {REGIME_START}", f"{day.isoformat()} {REGIME_END}"],
        ).fetchall()
    finally:
        conn.close()

    hour = [b for b in bars if 660 <= b[0].hour * 60 + b[0].minute < 720]
    observed = len(hour)
    status = "COMPLETE" if observed == cfg.EXPECTED_BARS else ("PARTIAL" if observed else "MISSING")

    episodes = detect_episodes(hour) if hour else []
    hour_mean = round(sum(b[5] for b in hour) / len(hour), 1) if hour else None
    regime_mean = round(sum(v for _, v in regime) / len(regime), 1) if regime else None
    ratio_vs_regime = round(hour_mean / regime_mean, 3) if hour_mean and regime_mean else None

    return {
        "contract": CONTRACT,
        "result_type": "volume_measurement",
        "module": "volume_spikes",
        "module_version": "11-12am/1",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "instrument": cfg.INSTRUMENT,
        "time_basis": "UTC",
        "session_date": day.isoformat(),
        "resolution": "1min",
        "window_utc": f"{cfg.HOUR_START[:5]}-{cfg.HOUR_END[:5]}",
        "coverage": {"status": status, "expected_bars": cfg.EXPECTED_BARS,
                     "observed_bars": observed, "missing_bars": max(0, cfg.EXPECTED_BARS - observed)},
        "measurements": {
            "hour_mean_volume": hour_mean,
            "regime_mean_volume_10_13": regime_mean,
            "hour_vs_regime_ratio": ratio_vs_regime,
            "episode_count": len(episodes),
            "total_episode_minutes": sum(e["duration_min"] for e in episodes),
        },
        "events": [{"type": "VOLUME_EPISODE", **e} for e in episodes],
        "labels": {"episodes_detected": bool(episodes), "episode_count": len(episodes)},
        "thresholds": {
            "local_baseline_minutes": LOCAL_BASELINE_MIN,
            "spike_ratio": SPIKE_RATIO,
            "min_episode_bars": MIN_EPISODE_BARS,
            "regime_window_utc": f"{REGIME_START[:5]}-{REGIME_END[:5]}",
            "status": "first estimate; unvalidated for 11-12am",
        },
        "warnings": [] if status == "COMPLETE" else [
            {"code": status, "path": "coverage", "message": "Incomplete 11:00-12:00 coverage."}],
    }


def write_all_days(days: list[date], repository: Path) -> list[Path]:
    out = repository / "normalized" / "volume"
    written = []
    for day in days:
        record = run_day(day)
        path = out / f"{day.isoformat()}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=2, default=str) + "\n", encoding="utf-8")
        written.append(path)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all-dates", action="store_true", default=True)
    group.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--repository", type=Path, default=REPOSITORY)
    args = parser.parse_args()
    days = [args.date] if args.date else available_days()
    written = write_all_days(days, args.repository)
    print(f"[volume] {len(days)} sessions -> {len(written)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
