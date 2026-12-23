"""Probe: how many of the 23 literal-path offenders are prose-only (docstring/comment)?"""
import re, ast, pathlib

V2 = pathlib.Path("TradingTools v2")
GATED = "1" + "TradingApp"
pat = re.compile(r"[A-Za-z]:[/\\]+" + GATED, re.IGNORECASE)

code_hits = []
prose_hits = 0
for f in sorted(V2.rglob("*.py")):
    if f.name == "_paths.py" or "scripts" in f.parts:
        continue
    text = f.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(text)
    except SyntaxError:
        continue
    doc = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.body and isinstance(node.body[0], ast.Expr) and isinstance(
                getattr(node.body[0], "value", None), ast.Constant
            ) and isinstance(node.body[0].value.value, str):
                b = node.body[0]
                for ln in range(b.lineno, (b.end_lineno or b.lineno) + 1):
                    doc.add(ln)
    real = []
    for i, l in enumerate(text.splitlines(), 1):
        if i in doc:
            continue
        if l.lstrip().startswith("#"):
            continue
        if pat.search(l):
            real.append((i, l.strip()[:90]))
    if real:
        code_hits.append((str(f.relative_to(V2)), real))

print("files with REAL (non-docstring/non-comment) literal offenders:", len(code_hits))
for f, h in code_hits:
    print("  ", f, "->", h[:3])
