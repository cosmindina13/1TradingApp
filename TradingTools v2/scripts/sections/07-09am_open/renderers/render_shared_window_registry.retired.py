"""Render reports/shared_window_registry.md: the six section windows, declared.

Reads charttools/sections/registry.json through shared.window_registry and prints
the catalog, this section's buffered span, and the W.check() verdict. The buffer
(06:45-09:15 instead of the nominal 07:00-09:00) is PLAN section 8.1's +/-15 min
applied at render time; the registry stores the nominal window only. It cannot see
bars, sessions or gaps: every bar_count here is minutes in a declared window.
"""
from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent.parent))
from shared import window_registry as W          # noqa: E402
OUT = HERE.parent / "reports" / "shared_window_registry.md"

SECTION = "07-09am_open"
BUFFER_MIN = 15


def _bar_count_label(value) -> str:
    return "-" if value is None else str(value)


def main() -> int:
    windows = W.load()
    this = W.window_for(SECTION)

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = W.check()
    message = buf.getvalue().strip().replace("|", "\\|")

    start_buf = this.start_min - BUFFER_MIN
    end_buf = this.end_min + BUFFER_MIN
    buffered_label = "%s-%s" % (W.minutes(start_buf), W.minutes(end_buf))
    buffered_bars = end_buf - start_buf

    L: list[str] = []
    L.append("# window_registry — 07-09am")
    L.append("")
    L.append("Population: the six section windows tiled %s-%s UTC, half-open."
             % (W.minutes(W.DAY_START_MIN), W.minutes(W.DAY_END_MIN)))
    L.append("")

    # --- A -----------------------------------------------------------------
    L.append("## A · Windows — the 6-section catalog")
    L.append("")
    L.append("| section | nominal window | bar_count | bars_per_date | chart |")
    L.append("|---|---|---|---|---|")
    for w in windows:
        L.append("| `%s` | %s | %d | %s | %s |"
                 % (w.section_id, w.label, w.bar_count,
                    _bar_count_label(w.bars_per_date), w.chart_status))
    L.append("")
    L.append("```sql")
    L.append(W.view_sql())
    L.append("```")
    L.append("")

    # --- B -----------------------------------------------------------------
    L.append("## B · This section's buffered window")
    L.append("")
    L.append("registry says %s (nominal); PLAN §8.1 applies ±%d min so this section "
             "measures **%s** (%d min)."
             % (this.label, BUFFER_MIN, buffered_label, buffered_bars))
    L.append("")
    L.append("| item | value |")
    L.append("|---|---|")
    L.append("| nominal window | %s |" % this.label)
    L.append("| buffer | ±%d min |" % BUFFER_MIN)
    L.append("| buffered window | %s |" % buffered_label)
    L.append("| expected bars | %d |" % buffered_bars)
    L.append("")

    # --- C -----------------------------------------------------------------
    L.append("## C · Data quality — `--check`")
    L.append("")
    L.append("| check | exit | message |")
    L.append("|---|---|---|")
    L.append("| `python -m shared.window_registry --check` | %d | %s |" % (code, message))
    L.append("")
    L.append("> The registry value is the *nominal* window; the %s buffer is applied "
             "at render time and is not stored there, so a reader comparing the two "
             "is comparing nominal vs measured, not a contradiction."
             % buffered_label.replace("-", "/"))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
