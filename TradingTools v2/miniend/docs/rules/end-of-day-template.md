# END-OF-DAY REVIEW — merged into `lesson-template.md` §1b

> Status: **MOVED 2026-12-19 (owner)**. The day-close review is part of the **lesson
> file**, not the report: the block, its row shape and its field rules now live in
> **`lesson-template.md` §1b** (`1b` = the EOD row, `1b.1` = the rendered block).
> This stub stays so old links resolve; the worked example below is kept for reference.
> Source of the block: `miniend/rules/lessons-<date>.md` line
> `- END OF DAY — trader's own review: "…"` (never parsed, never paraphrased).

## 1. Who does what (same loop as the rest)

| Step | Actor | Tool |
|---|---|---|
| the quote | **owner** (trader), verbatim at close | the session transcript |
| derived facts | script (day net, trades count, rule violations, verdict tally) | `facet_query.py`, `measure_facets`, `t4_write` |
| the "what did I learn" line | **Bonsai** (optional, one sentence) | from §2 + the session's lesson sheets |
| verify | main model | count + grep + the arithmetic check |

## 2. The block (what renders at day close)

```
## END OF DAY — trader's own review

**Review (verbatim):** "<the trader's own words, exactly as recorded>"

**Session facts:** net {day_net} on {n_trades} trades · blocks {n_blocks} ·
verdicts {COMPLIED}/{VIOLATED}/{UNKNOWN} · lessons {n_lessons}

**Rule check:** {the violations flagged on the day, ids only — R-* from the catalogue}

**Lesson of the day:** <ONE sentence — Bonsai-authored, optional; `-` if none>

**Verdict:** {CLEAN | VIOLATED | MIXED} — derived from the day's rule check
```

## 3. Field rules (hard)

- `Review (verbatim)` — **the quote only**. The script may append a separate
  `[derived: …]` note after it, but never edits, summarises or "fixes" the quote.
  Empty state: `NULL — no end-of-day review recorded`.
- `Session facts` — **script-filled only**, from `trades` / `session_blocks` /
  `INSTANCE-TABLE-v1.csv`. Must agree with the report's own arithmetic check
  (`day_net` = sum of block nets, difference exactly 0.00).
- `Rule check` — rule ids from `CATALOGUE-3cat-v1.csv` only; `-` when none.
  Never invent a rule id; a violation without a matching rule is a `note`.
- `Lesson of the day` — ONE sentence, optional, authored (never a measurement, no `$`).
  This is the *single* takeaway of the day, not a repeat of the 57 lesson sheets.
- `Verdict` — derived from the rule check (no judgement by the script).

## 4. Worked example — 2026-11-26 (from the seed narrative, verbatim)

```
## END OF DAY — trader's own review

**Review (verbatim):** "A win, but it was by rule violation. The correct decision would
have been to exit at 9:53. I didn't and got stuck for +17 more minutes than I was
allowed. Practically a win, recovered most of the bad practices from previous section,
and unfortunately only by luck I have not been punished at the end. 09:54-09:59 was a
lie with its up-first 1/9 — the spike chart was correct. I don't know how I could have
known the price would change direction at :53. Yes OBV has shown build up, but for most
of the section the market followed the patterns from the data."

**Session facts:** net +3518.60 on 40 trades · blocks 17 · verdicts 25/17/15 · lessons 57

**Rule check:** R-MGMT-01 (rows #38-#40 held ~17-24 min past the 1-1:30min / session
rule) · R-ENTRY-02 (counter-trend entries)

**Lesson of the day:** A win by rule violation is still a violation — holding past the
time stop ahead of a visible turn is not validated by the result.

**Verdict:** VIOLATED
```

On 11-26 the trader says it himself: *"A win, but it was by rule violation"* — the
`Verdict: VIOLATED` is the script's derived line, not the trader's word.

## 5. Where it lives / who links to it

| Item | Path |
|---|---|
| this template | `miniend/docs/rules/end-of-day-template.md` |
| the block itself | `lesson-template.md` §1b.1 (the report carries no end-of-day block) |
| the seed line | `miniend/rules/lessons-<date>.md` (`- END OF DAY — trader's own review: "…"`) |
| the lesson sheet | points at it via `**Related:**` ids; never repeats the quote |
