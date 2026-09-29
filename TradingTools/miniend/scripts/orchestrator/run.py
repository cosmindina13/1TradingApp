"""Run selected miniend modules directly and write separate results."""
from __future__ import annotations
import argparse, importlib.util, json
from datetime import date
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MODULES={
 'early_london': ROOT/'07-09am_open'/'early_london_measurement.py',
 'late_hour': ROOT/'10-11am_open'/'context'/'late_hour_cli.py',
}

def load(path):
 s=importlib.util.spec_from_file_location(path.stem,path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def main() -> int:
 ap=argparse.ArgumentParser(); ap.add_argument('--module',choices=sorted(MODULES),required=True); ap.add_argument('--date',required=True); ap.add_argument('--output-dir',type=Path,default=ROOT/'findings'/'orchestrator'); args=ap.parse_args()
 outdir=args.output_dir; outdir.mkdir(parents=True,exist_ok=True); mod=load(MODULES[args.module]); day=date.fromisoformat(args.date)
 if args.module=='early_london': result=mod.analyze_day(day)
 else: raise SystemExit('late_hour module requires its dedicated CLI contract')
 path=outdir/f'{args.module}_{day.isoformat()}.json'; path.write_text(json.dumps(result,indent=2,default=str)+'\n',encoding='utf-8'); manifest=outdir/'manifest.json'; entries=json.loads(manifest.read_text()) if manifest.exists() else {'schema':'miniend.orchestrator/1.0','runs':[]}; entries['runs']=[x for x in entries['runs'] if not (x.get('module')==args.module and x.get('date')==day.isoformat())]; entries['runs'].append({'module':args.module,'date':day.isoformat(),'result':path.name,'status':result.get('status','UNKNOWN')}); manifest.write_text(json.dumps(entries,indent=2)+'\n',encoding='utf-8'); print(path); return 0
if __name__=='__main__': raise SystemExit(main())
