import importlib.util
from datetime import date, datetime, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def load(name):
 p=ROOT/'shared'/f'{name}.py'; s=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
m=load('measurements'); c=load('coverage')

def test_conversion():
 assert m.ticks_to_points(20)==5.0
 assert m.points_to_ticks(5.0)==20.0

def test_empty_metrics():
 assert m.segment_metrics([])['net_points'] is None

def test_coverage():
 rows=[(datetime(2026,8,10,8,i),100,101,99,100,1) for i in range(59)]
 assert c.coverage(rows,date(2026,8,10),time(8),time(9),60)['status']=='PARTIAL'
