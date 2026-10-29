"""Section parts for reports/07-09am_spike_measurements.md

Split out of the 359-line build() on 2026-10-02, using the same pattern as
07-09am_open/report_parts/:

    common.py   owns the NUMBERS and the shared helpers
    *_*.py      own the WORDING, one report section each
    render_report.py  owns the ORDER

Sections were located by anchored heading markers, never by hard-coded line
numbers: an earlier attempt used line indices and the last block swallowed
the following function.
"""