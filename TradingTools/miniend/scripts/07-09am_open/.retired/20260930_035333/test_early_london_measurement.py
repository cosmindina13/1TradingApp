from datetime import date, datetime
import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "early_london_measurement.py"
SPEC = importlib.util.spec_from_file_location("early_london_measurement", SCRIPT)
assert SPEC and SPEC.loader
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def bars(start_minute, count, close_delta=1.0, volume=100):
    out = []
    for i in range(count):
        minute = start_minute + i
        open_price = 100.0 + i * close_delta
        out.append((datetime(2026, 8, 10, minute // 60, minute % 60), open_price, open_price + 1, open_price - 1, open_price + close_delta, volume))
    return out


def test_slice_is_half_open():
    rows = bars(480, 2)
    selected = module.slice_rows(rows, date(2026, 8, 10), module.time(8, 0), module.time(8, 1))
    assert len(selected) == 1
    assert selected[0][0].minute == 0


def test_coverage_reports_missing_bar():
    rows = bars(480, 59)
    result = module.coverage(rows, date(2026, 8, 10), "core")
    assert result["status"] == "PARTIAL"
    assert result["missing_bars"] == 1


def test_coverage_reports_duplicate_bar():
    rows = bars(480, 60)
    result = module.coverage(rows + [rows[-1]], date(2026, 8, 10), "core")
    assert result["status"] == "PARTIAL"
    assert result["duplicate_bars"] == 1


def test_flat_core_is_not_forced_into_direction():
    rows = []
    for i in range(60):
        minute = 480 + i
        rows.append((datetime(2026, 8, 10, minute // 60, minute % 60), 100.0, 100.5, 99.5, 100.0, 100))
    result = module.measure(rows, date(2026, 8, 10), "core")
    assert result["direction"] == "FLAT"
    assert result["strength"] == "FLAT"
    assert result["net_points"] == 0.0


def test_empty_window_is_missing():
    result = module.coverage([], date(2026, 8, 10), "core")
    assert result["status"] == "MISSING"
