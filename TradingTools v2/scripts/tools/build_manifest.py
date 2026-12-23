"""Read-only miniend module manifest generator."""
from __future__ import annotations
import argparse, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

# Folders that are their own scope, versus nested implementation dirs that roll
# up into their section.
SECTION_ROOTS={"07-09am_open","09-10am_open","10-11am_open","11-12am_open","12-13am_open",
               "shared","tools","tests","orchestrator"}

def section_of(rel: Path) -> str:
    """Section that owns a module. Uses relative parts, never the drive letter."""
    parts=rel.parts
    if not parts: return "."
    head=parts[0]
    if head in SECTION_ROOTS: return head
    # e.g. 10-11am_open/context/late_hour_core.py -> 10-11am_open
    if len(parts)>1: return f"{head}/{parts[1]}"
    return head

def build() -> dict:
    modules=[]
    for p in sorted(ROOT.rglob('*.py')):
        if '__pycache__' in p.parts or 'tests' in p.parts or p.name.startswith('test_'): continue
        rel=p.relative_to(ROOT)
        modules.append({"path":rel.as_posix(),"section":section_of(rel),"status":"unknown","python_file":True})
    return {"schema":"miniend.manifest/1.1","root":str(ROOT),"module_count":len(modules),"modules":modules}

def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--format',choices=('json','markdown'),default='json'); ap.add_argument('--output',type=Path); args=ap.parse_args(); data=build()
    if args.format == 'json':
        text = json.dumps(data, indent=2) + "\n"
    else:
        text = ("# Miniend Manifest\n\n"
                f"Generated from the filesystem by `tools/build_manifest.py` "
                f"({data['module_count']} Python modules). Do not hand-edit.\n\n"
                "## Modules by section\n\n")
        by_section: dict[str, list[str]] = {}
        for m in data['modules']: by_section.setdefault(m['section'], []).append(m['path'])
        for section in sorted(by_section):
            text += f"## {section}\n\n"
            text += "".join(f"- `{p}`\n" for p in sorted(by_section[section]))
            text += "\n"
    if args.output: args.output.parent.mkdir(parents=True, exist_ok=True); args.output.write_text(text,encoding='utf-8')
    else: print(text,end='')
    return 0
if __name__=='__main__': raise SystemExit(main())
