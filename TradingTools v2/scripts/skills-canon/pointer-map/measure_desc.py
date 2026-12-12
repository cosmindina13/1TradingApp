#!/usr/bin/env python3
"""Measure description length for all 9 project-store skills. Read-only."""
import os, re, sys, json

STORE = r"E:/1TradingApp/.hermes/skills"
CAP = 60

def parse_frontmatter(text):
    """Return (raw_desc_block, desc_value, style) from YAML frontmatter."""
    lines = text.split("\n")
    if not lines or lines[0].strip() not in ("---", "---\r"):
        return None, None, "no-frontmatter"
    # find closing ---
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "---\r"):
            end = i
            break
    if end is None:
        return None, None, "unterminated"
    fm = lines[1:end]
    # locate description key
    dstart = None
    for i, ln in enumerate(fm):
        if re.match(r'^\s*description\s*:', ln):
            dstart = i
            break
    if dstart is None:
        return None, None, "no-description-key"
    first = fm[dstart]
    _, _, after = first.partition(":")
    after = after.strip()
    if after.startswith("|") or after.startswith(">"):
        # block scalar: gather indented lines that follow
        block = []
        for ln in fm[dstart+1:]:
            if ln.strip() == "" and not block:
                continue
            if (ln.startswith(" ") or ln.startswith("\t")) and ln.strip():
                block.append(ln.strip())
            elif ln.strip() and not (ln.startswith(" ") or ln.startswith("\t")):
                break
            elif block and not ln.strip():
                break
        joined = " ".join(block)
        # strip surrounding quotes if present
        if len(joined) >= 2 and joined[0] == joined[-1] and joined[0] in "\"'":
            joined = joined[1:-1]
        return joined, joined, "block-scalar"
    else:
        val = after
        # handle continuation lines for plain style (rare)
        rest = []
        for ln in fm[dstart+1:]:
            if ln.startswith(" ") or ln.startswith("\t"):
                rest.append(ln.strip())
            else:
                break
        if rest:
            val = " ".join([val] + rest)
        if len(val) >= 2 and val[0] == val[-1] and val[0] in "\"'":
            val = val[1:-1]
        return val, val, "flow"

def main():
    skills = sorted([d for d in os.listdir(STORE)
                     if os.path.isdir(os.path.join(STORE, d))])
    rows = []
    for s in skills:
        p = os.path.join(STORE, s, "SKILL.md")
        if not os.path.exists(p):
            rows.append({"skill": s, "exists": False, "len": None,
                         "style": "MISSING-SKILL.md", "over": True,
                         "desc": None})
            continue
        with open(p, "r", encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        raw, val, style = parse_frontmatter(text)
        n = len(val) if val is not None else 0
        rows.append({"skill": s, "exists": True, "len": n, "style": style,
                     "over": n > CAP, "desc": val})
    print(f"{'skill':<24} {'len':>5} {'cap':>4} {'over?':<7} style")
    print("-" * 78)
    nfail = 0
    for r in rows:
        over = "FAIL" if r["over"] else "ok"
        if r["over"]:
            nfail += 1
        ln = "-" if r["len"] is None else str(r["len"])
        print(f"{r['skill']:<24} {ln:>5} {CAP:>4} {over:<7} {r['style']}")
    print("-" * 78)
    print(f"total skills: {len(rows)}   over cap(>{CAP}): {nfail}")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "desc_measure.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=2, ensure_ascii=False)
    print(f"wrote {out}")

if __name__ == "__main__":
    main()
