---
name: "hypothesis-probe-verification"
description: "Use when someone hands you a suspected bug with a hypothesis about its cause. Confirm or correct it by writing and running a tiny standalone probe against the real code before reporting."
---

# Verify a handed-down bug hypothesis with a probe

When a lead or user says "I think X is broken because Y", do not just read the code and agree. Write a tiny throwaway script that calls the real function with the exact inputs they saw, run it, and show the measured output next to their report.

## Steps

1. Read the suspect function and note the real entry points and where the value is resolved.
2. Write a small probe file in a scratch folder (not in the repo). For each input the reporter mentioned, plus one or two near misses, print `input -> resolved value` so the table reads itself.
3. Run it with the project's real runtime, check the exit code is 0, and capture the output table.
4. Compare measured output to the claimed behaviour. Label each row as confirmed, corrected, or new.
5. If the hypothesis is partly wrong, say so plainly in the report: what the actual cause is, and why the observable symptom still looked like the guessed one.
6. While probing, note any second defect the same code path exposes (e.g. a lookup that drops an exact-match flag). Report it as a separate finding, because it will survive fixes to the first bug and be blamed on them.
7. Keep the probe file as a deliverable next to a short experiment note, then delete your other scratch files and leave the originals alone.

## Rules

- Read-only: never write to databases or source during a probe. Open databases read-only and close them.
- A probe that prints a same-shape table for input, tag resolution, and query resolution is worth more than paragraphs of reasoning.
- State the confidence: "predicted output identical to measured output" only after you actually re-ran it once more at the end.
