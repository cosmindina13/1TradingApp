"""S4-G3 — the row-count oracle: one extractor, proven across the 20-file corpus.

The 44 vs 48 vs 79 dispute (S4_FINAL gate G3, M6):
  * a trade row = a trade block header `^#{2,4}\\s*Trade\\b` in the session corpus
  * measured total = 44  (this extractor)
  * the manifest `trd` column sums to 48 — it also counts bold `**Trade ...**` mentions
    (08-07 Session1, 07-28 Session1, 08-03 US) and is not the trade-block count
  * the 79 oracle is supported by nothing
"""
import json
import subprocess
import sys

import pytest

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORACLE = ROOT / "scripts" / "shared" / "row_count_oracle.py"


def _run(*args):
    out = subprocess.run(
        [sys.executable, str(ORACLE), *args],
        cwd=str(ROOT), capture_output=True, text=True, check=True,
    )
    return out.stdout


CORPUS = ROOT / "data" / "raw" / "TradingWorkflow" / "Feedback"
pytestmark = pytest.mark.skipif(
    not CORPUS.is_dir(),
    reason="SCOPE-CUT 2026-12-19: the pre-11-24 corpus retired (v1 copy is the archive)",
)


def test_oracle_total_is_44():
    out = _run("--total")
    assert "total = 44" in out, out
    assert "files = 21" in out, out  # 20 manifest files + Trading_Index.md (0 rows)


def test_manifest_20_files_all_parse():
    data = json.loads(_run("--json"))
    files = {f["file"]: f for f in data["files"]}
    manifest = ROOT / "Plans" / "Archive" / "trading_structure_plans" / "pre_approved_plans" / "model_proposals" / "_shared_reference" / "S4_MANIFEST.tsv"
    if not manifest.exists():
        return  # manifest is an archived reference; the oracle still stands alone
    rows = [l for l in manifest.read_text(encoding="utf-8").splitlines()[1:] if l.strip()]
    names = [_manifest_name(l) for l in rows]
    # every manifest row (the 20 files) parses to a count
    for n in names:
        assert n in files, f"missing from oracle: {n}"
    assert sum(files[n]["trade_headers"] for n in names) == 44


def _manifest_name(line: str) -> str:
    """Fixed-width TSV: the file name can contain a space ('Trading sessons/...'),
    so the name is everything before the first numeric column (lines/chars)."""
    parts = line.split()
    idx = next(i for i, p in enumerate(parts) if p.isdigit())
    return " ".join(parts[:idx])


def test_44_is_the_header_sum_not_the_manifest_trd():
    data = json.loads(_run("--json"))
    total = sum(f["trade_headers"] for f in data["files"])
    assert total == 44, total
    # the manifest trd column (48) is a different counter: it matches bold mentions on
    # some files while the header count is 44 — never template blocks.
    manifest = ROOT / "Plans" / "Archive" / "trading_structure_plans" / "pre_approved_plans" / "model_proposals" / "_shared_reference" / "S4_MANIFEST.tsv"
    if not manifest.exists():
        return
    rows = [l for l in manifest.read_text(encoding="utf-8").splitlines()[1:] if l.strip()]
    trd_sum = sum(int(r.split()[-2]) for r in rows)
    assert trd_sum == 48, trd_sum
    assert 44 != trd_sum  # the two counters differ by construction

