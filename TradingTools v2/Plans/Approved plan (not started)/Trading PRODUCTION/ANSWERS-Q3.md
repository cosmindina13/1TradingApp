# THREE ANSWERS — structure, template, and the DB question

> 2026-12-08 · measured. Q3 is a real conflict with the plans that needs your ruling.

---

## Q1. Besides bringing files in, is anything left in the STRUCTURE?

**Yes, four things. None is a move — they are all "declare or delete".**

| # | Item | State |
|---|---|---|
| 1 | **`Plans/` at the v2 root** (160 files) | Not in S1's tree at all. You just said plans get deleted at the end — so it is temporary and should be **declared** as such, not silently ignored. Right now S1's tree simply does not mention it, which means a "tree matches plan" check would fail on a folder that is *supposed* to fail. |
| 2 | **`miniend/` has 5 of 8 subnodes that S1 names** | S1 lists `rules/`, `evidence/`, `reports/`, `journal/`, `template/`, `archive/`. On disk: 8 files across `session/` — no `template/`, no `rules/`, no `evidence/`. |
| 3 | **23 empty `.role` dirs** | Not a structural defect, but they will read as "done" in any count. The `.role` marker is a promise the dir will be filled; 23 unfulfilled promises is the number that made the tree look 45/45 complete. |
| 4 | **`_paths.py` at root needs a `.role`** | G0 says "every path has `.role` or hard error". A root-level *file* is not a node, so either it gets an entry in `root_manifest.json` or the rule needs an exception. Small, but G0 is the gate that certifies everything else. |

**Nothing structural is missing beyond those.** The nine nodes are right, the nesting is right,
`_paths.py`/`etl`/`tests` are at root per your ruling.

---

## Q2. Has `template/session_template.md` been made? Has its generator?

### No. Neither exists.

```
find TradingTools "TradingTools v2" -name "*session_template*"   -> nothing
```

What DOES exist in v1 are **templates to mine, not templates to keep** — S2 is explicit
about this, and it is more considered than I expected:

| v1 file | S2's ruling |
|---|---|
| `testing_trading-11_25/template_NQ_EU_session.md` (166 l) | **MINE** its `notes`/MFE column before retiring — "the only free-text exit commentary in corpus; prior art for `exit_note`" |
| `testing_trading-11_25/template_NQ_EU_patterns.md` (367 l) | → `reference/pattern-log.md` — "cross-session data, not a template" |
| `scripts/Organising reports/default template of questions.md` | not named as a keeper |
| `Feedback/(-2026-08-03_NQ_template.md` | old-format |

**So the template is a BUILD task, not a copy task.** S2 also says the 4-doc-per-session split
("follow the 11_24 structure") is *the cause* of a defect — 0 such files exist today — so the
template is being built to **replace** a broken convention, not to enshrine it.

### And S2 says the ORDER is deliberate

> "step **7 BEFORE template generation** (a generator built first eats the prediction prose)"

Step 7 is the mining of `template_NQ_EU_session.md`. **If we build the template generator
before mining that file, we lose the only free-text exit commentary in the corpus** — it gets
absorbed into a structure that has no slot for it. That is a one-way loss.

**Conclusion: the template must NOT be built yet.** It is correctly gated behind S2 step 7,
which has not run. Building it now would be the same class of error as copying
`scripts/` before understanding it.

---

## Q3. Should we plan for importing the DBs and their pipeline?

**This is where the plans and your intent disagree, and you should decide.**

### What S1 says: NO — the DB stays external, on purpose

S1 A3, "Which `data/` node":

> **external `TradingTools/data/` pinned by abs path + sha256 + object count;
> `E:/1TradingApp/data/` FORBIDDEN; NO `v2/data/`**

And it lists **as a rejected option**:

> "Copy the 410 MB DB into `v2/data/` (raccoon/tinsel/hy4) → **second truth + git problem —
> the exact failure that produced the 12 KB stub**; the pin is a hash, not a copy"

The reasoning is real: a copied DB is a **second source of truth**. The 12,288-byte
`E:/1TradingApp/data/replaydata.duckdb` — which looks like a database and has zero tables —
is the cautionary tale. The plans treat the DB as something you *pin*, not something you *own*.

**Five plans agree.** CROSS_SECTION_SYNTHESIS X-line: *"S1 FORBIDDEN_DB and S6 F5 agree;
S3/S4/S5 all read from the canonical root. No seam."*

### What your framing implies: the app should be self-contained

> "since we important 2-4 sections of the application"

If v2 is meant to be the application, then a DB outside it is a dangling dependency — exactly
the `scripts/` problem again (code inside, data outside).

### These are not actually incompatible — there is a third option

| option | what it means | risk |
|---|---|---|
| **A. External pin (plans' choice)** | DB stays at `TradingTools/data/`, v2 points at it | v2 is not self-contained; deleting `TradingTools/` breaks v2 |
| **B. Copy into v2** | 410 MB into `v2/data/` | **two truths** — the exact bug the plans name |
| **C. Move (not copy), then pin the new location** | DB relocates to `v2/data/`, sha256 unchanged, `_paths.py` updated, old location removed | one truth, self-contained. Needs a rollback plan |

**C satisfies both: self-contained AND one truth.** The plans rejected *copying*; they never
considered *moving* the canonical one and re-pinning. That distinction is the whole question.

### What has to be planned before any DB move

1. **Who holds it open?** `perf.db`, `replaydata.duckdb`, `global_processed.duckdb`,
   `historicaldata.duckdb`, `news_sentiment.duckdb` — the news cadence writes daily.
2. **The 410 MB + git.** Is `v2/data/` gitignored? If yes, "self-contained" is only true on
   this machine. If no, the repo gains 410 MB.
3. **Rollback.** S1-G9 wants "DB re-hashed = G0 value". A move must keep that check meaningful.
4. **The pipeline that writes them.** ETL lives at `v2/etl/` now; its output path comes from
   `_paths.py`. Moving the DB means moving `CANONICAL_DATA`, and the 21 depth fixes are already
   pending.
5. **`FORBIDDEN_DATA`** must keep pointing at the 12 KB stub so the decoy still trips.

---

## What I recommend

**Q1** — declare `Plans/` as temporary in S1's tree (one line), add `.role`/manifest entries for
the two root files, and treat the 23 empty dirs as *unfilled*, not done. Cheap, no moves.

**Q2** — do **not** build the template now. It is gated behind S2 step 7 (mining
`template_NQ_EU_session.md`), and building first destroys the only free-text exit commentary in
the corpus. This is the plan's own ordering and it is correct.

**Q3** — needs your ruling on A / B / C. My read: **C**. The plans' objection was to a *copy*
creating a second truth; a *move* plus a re-pin keeps one truth and makes v2 self-contained.
But it touches every DB reader and the daily news write, so it deserves its own gate rather than
being folded into S1.

**Nothing applied from Q3.** Q1 and Q2 need only documentation changes, which I can do on your word.
