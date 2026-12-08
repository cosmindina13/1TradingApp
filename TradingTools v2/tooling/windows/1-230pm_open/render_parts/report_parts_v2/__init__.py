"""report_parts_v2 — one module per chapter, `common.py` for the numbers.

`ORDER` lives in the orchestrator (`renderers/compose_report.py`), not here: adding,
removing or reordering a chapter is a one-line change there, which is what makes
splitting a large report later cheap (render a subset of ORDER).
"""
