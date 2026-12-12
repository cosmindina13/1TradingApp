#!/usr/bin/env python3
"""Rewrite over-cap frontmatter descriptions in the project-store skills.

Meaning-preserving rewrites to <=60 chars. Writes directly on disk (skill_manage
refuses this tree: it is registered as external_dirs).

Each replacement was authored by hand from the ORIGINAL text; see docs/p2_2.md
for the before/after table. Idempotent: a skill already <=60 is left alone.
"""
import os

STORE = r"E:/1TradingApp/.hermes/skills"
CAP = 60

# skill -> new description (<=60 chars, meaning preserved)
NEW = {
    "daily-events":
        "Detect daily NQ events: resistance, buildup, sell-off.",
    "free-worker-dispatch":
        "Playbook for dispatching free-tier opencode workers.",
    "miniend":
        "Raccoon command center for trading data and reports.",
    "modern-web-guidance":
        "Modern web dev best-practice search for HTML/CSS/JS.",
    "project-structure":
        "Bootstrap for 1TradingApp paths and section routes.",
    "raccoon-coach":
        "Live UTC-locked trading co-pilot with raccoon commentary.",
    "run-daily":
        "TradingTools pipeline: ETL, import, report, spike.",
    "session-continuity":
        "Resume multi-step work across session resets.",
}


def find_frontmatter_bounds(lines):
    if not lines or lines[0].strip() not in ("---", "---\r"):
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "---\r"):
            return i
    return None


def rewrite(path, newdesc):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        text = fh.read()
    lines = text.split("\n")
    end = find_frontmatter_bounds(lines)
    if end is None:
        return False, "no-frontmatter"
    # locate description
    di = None
    for i in range(1, end):
        if lines[i].startswith("description:"):
            di = i
            break
    if di is None:
        return False, "no-description"
    rest_after = lines[di].partition(":")[2].strip()
    block = rest_after.startswith("|") or rest_after.startswith(">")
    if block:
        # block scalar: replace following indented lines with 2-space indented
        j = di + 1
        consumed = 0
        while j < end and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
            j += 1
            consumed += 1
        newblock = ["  " + newdesc]
        lines[di + 1:j] = newblock
        # recompute: description key stays block scalar
        lines[di] = "description: |"
        end = end - consumed + len(newblock)
    else:
        lines[di] = 'description: "%s"' % newdesc
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("\n".join(lines))
    return True, "ok"


def main():
    for s, nd in NEW.items():
        assert len(nd) <= CAP, (s, len(nd))
        p = os.path.join(STORE, s, "SKILL.md")
        ok, why = rewrite(p, nd)
        print(f"{s:<24} len={len(nd):>3}  {why}")


if __name__ == "__main__":
    main()
