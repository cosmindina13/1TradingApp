#!/usr/bin/env python3
"""Resolve every 'Load X' / pointer reference in the project-store skills.

For each candidate reference found in a SKILL.md (or any .md in the store's
in-scope skills), decide whether the target resolves on disk relative to the
skill dir (primary) or repo root (fallback). Anything that resolves nowhere is
a DEAD pointer.

Read-only: never writes outside the pointer-map dir.
"""
import os, re, json, sys

STORE = r"E:/1TradingApp/.hermes/skills"
ROOTS = [r"E:/1TradingApp"]
CAP = 60

# In-scope: the 9 project-store skills.
SKILLS = sorted([d for d in os.listdir(STORE)
                 if os.path.isdir(os.path.join(STORE, d))])

# Patterns that constitute a "pointer reference".
PATTERNS = [
    # backticked `Load X` or plain: Load `references/foo.md`
    (r'`?Load\s+`?([A-Za-z0-9_.][A-Za-z0-9_./-]*\.(?:md|py|json|tsv|csv|ya?ml|txt))`?',
     "load-to-file"),
    # bare backticked path-looking token with a known extension anywhere
    (r'`([A-Za-z0-9_.][A-Za-z0-9_./-]*\.(?:md|py|json|tsv|csv))`',
     "backticked-path"),
    # "Load `foo`" for a skill-name reference (no extension) -> skill pointer
    (r'`?Load\s+`?([a-z][a-z0-9-]{2,})`?\s+(?:first|skill|instead)',
     "load-skill"),
]

# Things we deliberately do NOT treat as file pointers.
IGNORE_TOKENS = {
    "f16", "q4f16", "webauthn-polyfills", "@microsoft/focusgroup-polyfill",
}

def exists_any(target, skill_dir):
    return resolve(target, skill_dir)[0], resolve(target, skill_dir)[1]


def build_basename_index(root):
    idx = {}
    for dirpath, dirnames, files in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d not in ("__pycache__", ".git", "node_modules")]
        for f in files:
            idx.setdefault(f, []).append(os.path.join(dirpath, f))
    return idx


ROOT_IDX = build_basename_index(ROOTS[0])


def resolve(target, skdir):
    t = target.replace("\\", "/")
    for cand in (os.path.join(skdir, t),
                 os.path.join(skdir, os.path.basename(t))):
        if os.path.exists(cand):
            return True, cand, "skill-dir"
    c = os.path.join(ROOTS[0], t)
    if os.path.exists(c):
        return True, c, "repo-root"
    base = os.path.basename(t)
    if base in ROOT_IDX:
        return True, ROOT_IDX[base][0], "basename-search"
    return False, None, "unresolved"

def main():
    rows = []
    seen = set()
    for s in SKILLS:
        skdir = os.path.join(STORE, s)
        skill_md = os.path.join(skdir, "SKILL.md")
        # Only scan SKILL.md for the skills other than modern-web-guidance
        # (its guides/ are real files that exist, so scanning them adds noise);
        # we scan all .md but mark guide-file ones separately.
        files = []
        if os.path.exists(skill_md):
            files.append(skill_md)
        # also scan references/ if present (they can contain pointers too)
        for dp, _, fs in os.walk(os.path.join(skdir, "references")):
            for f in fs:
                if f.endswith(".md"):
                    files.append(os.path.join(dp, f))
        for md in files:
            try:
                text = open(md, "r", encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            rel = os.path.relpath(md, skdir)
            for lineno, line in enumerate(text.split("\n"), 1):
                for pat, kind in PATTERNS:
                    for m in re.finditer(pat, line):
                        tok = m.group(1)
                        if tok in IGNORE_TOKENS:
                            continue
                        # skip obvious non-pointers in guide code blocks
                        key = (s, rel, lineno, tok)
                        if key in seen:
                            continue
                        seen.add(key)
                        # decide origin dir: for references/*.md resolve from
                        # skill dir root still (references live under skill)
                        ok, resolved, how = resolve(tok, skdir)
                        dup = key in seen
                        rows.append({
                            "skill": s,
                            "referenced_by": f"{s}/{rel}:{lineno}",
                            "pointer": tok,
                            "kind": kind,
                            "target_missing": (not ok),
                            "resolved_path": resolved,
                            "resolved_by": how,
                            "dup_of_first": dup,
                            "line": line.strip()[:200],
                        })
                        seen.add(key)
    dead_u = {}
    for r in rows:
        if r["target_missing"]:
            k = (r["skill"], r["pointer"])
            dead_u.setdefault(k, r)
    print(f"unique (skill,pointer) candidates: {len(seen)}")
    print(f"unique DEAD targets: {len(dead_u)}\n")
    print("=== UNIQUE DEAD POINTERS ===")
    for (s, p), r in sorted(dead_u.items()):
        print(f"  [{s}] {p}")
        print(f"      ref={r['referenced_by']} kind={r['kind']}")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "raw_pointer_scan.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=2, ensure_ascii=False)
    print(f"\nwrote {out}")

if __name__ == "__main__":
    main()
