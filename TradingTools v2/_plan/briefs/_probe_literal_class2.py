"""Classify each offender hit: is the literal used AS A PATH (real code) or as prose text?"""
import re, pathlib, sys

V2 = pathlib.Path("TradingTools v2")
GATED = "1" + "TradingApp"
pat = re.compile(r"[A-Za-z]:[/\\]+" + GATED, re.IGNORECASE)

sys.path.insert(0, str(V2.resolve()))
import ast

def doc_lines(tree):
    d = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.body and isinstance(node.body[0], ast.Expr) and isinstance(
                getattr(node.body[0], "value", None), ast.Constant
            ) and isinstance(node.body[0].value.value, str):
                b = node.body[0]
                for ln in range(b.lineno, (b.end_lineno or b.lineno) + 1):
                    d.add(ln)
    return d

# lines that assign to a path or call Path()/sys.path/Path.push = code use
CODE_USE = re.compile(r"(Path\s*\(|sys\.path|\.write_text|open\s*\()")
real_code, prose_only = [], []
for f in sorted(V2.rglob("*.py")):
    if f.name == "_paths.py" or "scripts" in f.parts:
        continue
    text = f.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(text)
    except SyntaxError:
        continue
    doc = doc_lines(tree)
    for i, l in enumerate(text.splitlines(), 1):
        if i in doc or l.lstrip().startswith("#"):
            continue
        if pat.search(l):
            (real_code if CODE_USE.search(l) else prose_only).append(f"{f.relative_to(V2)}:{i}")
print("REAL CODE PATH LITERALS (%d):" % len(real_code))
for x in real_code: print("  ", x)
print("PROSE-IN-STRING (%d):" % len(prose_only))
for x in prose_only: print("  ", x)
