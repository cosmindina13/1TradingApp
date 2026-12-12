# PROGRESS — Step 4.1 AT A GLANCE blocks

STEP: 3/4 — both blocks inserted, formatting fixed, running acceptance
DONE:
- render_events.py: AT A GLANCE after the metadata table + PROVISIONAL note, before `## 1.`;
  ops/revs/reached/held/cls hoisted (definitions moved, NOT recomputed) so the block precedes them;
  4 rows: openings 17/17, reversal reached 9/17, held >=15 1/17, close 17/17 + Read-first line
- render_major_moves.py: AT A GLANCE after PROVISIONAL note, before "What counts";
  tot_legs/tot_major hoisted; two conclusion counts from measure() with the ladder's exact args
  (working default 60% and 40% row) + Read-first line
- run_section.py rebuild OK, exit 0; md5 both reports unchanged (dcb34a4e..., 5342855c...); --check exit 0
- Two blank-line defects found and fixed (_fix_nl.py, temporary helper, to delete)
NEXT: rerun build + md5 + --check + pytest (11), show sed heads, delete _fix_nl.py, write REVIEW
BLOCKED: none
FILES: renderers/render_events.py, renderers/render_major_moves.py, PROGRESS.md, _fix_nl.py (temp)
