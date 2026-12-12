import sys, runpy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _paths
_paths.REPLAY_DB = _paths.DUCKDB_ROOT / "_obv_test.duckdb"
sys.argv = ["build_obv_mfi.py", "--date", "20261127", "--instrument", "NQ"]
runpy.run_path(str(Path(__file__).parent / "build_obv_mfi.py"), run_name="__main__")
