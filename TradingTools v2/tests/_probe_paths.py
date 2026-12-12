"""P1.2 probe: which _paths.py / etl.config.py constants exist on disk right now?"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(r"E:/1TradingApp/TradingTools v2")
sys.path.insert(0, str(ROOT))

spec = importlib.util.spec_from_file_location("_paths", ROOT / "_paths.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

names = [n for n in dir(P) if not n.startswith("_")]
print("=== _paths.py ===")
for n in names:
    v = getattr(P, n)
    if isinstance(v, Path):
        print(f"{'EXISTS ' if v.exists() else 'MISSING'} {n:28s} {v}")
    elif isinstance(v, (tuple, list)) and v and isinstance(v[0], Path):
        print(f"  tuple {n}: " + ", ".join(f"{'Y' if x.exists() else 'N'}:{x.name}" for x in v))

print("\n=== etl/config.py ===")
spec2 = importlib.util.spec_from_file_location("etlconfig", ROOT / "etl" / "config.py")
C = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(C)
for n in dir(C):
    if n.startswith("_"):
        continue
    v = getattr(C, n)
    if isinstance(v, Path):
        print(f"{'EXISTS ' if v.exists() else 'MISSING'} {n:28s} {v}")
