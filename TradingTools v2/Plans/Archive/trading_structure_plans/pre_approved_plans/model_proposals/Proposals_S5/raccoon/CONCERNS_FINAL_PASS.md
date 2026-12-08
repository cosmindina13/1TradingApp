# RACCOON — CONCERNS for the FINAL PASS

> Small file, on purpose. These are the things I am **not confident about** after S1-S5.
> Every one is a live risk to the final merged plan. Ordered by how much damage it does if wrong.

---

## 1. 🔴 The sections contradict each other and nobody owns the arbitration

| Conflict | Where | Damage |
|---|---|---|
| **`Trading sessons/` is both archived and kept** | S4 archives it; S5 keeps 4 live scripts inside it | Archive sweep deletes the coach's DB tool |
| **11-24 split: archive vs migrate** | S4 §1 says archive; S1 says it's the current working session | Archiving deletes the only live example of the new model |
| **`template_NQ_EU_session.md`** | S5 says template; md5 `dc7778c7` says it's the 08-10 **report** | 08-10 data imported as if it were structure |
| **`EU` as a window name** | S2 ruled it invalid; old filenames and reports use it | Filename→day_key mapping breaks |

**Concern:** S1-S6 were written as parallel plans. **Nothing in the corpus arbitrates between them.** The final pass must run a *conflict sweep* across all six sections *before* merging, not after.

---

## 2. 🟠 The old corpus is smaller than it looks — and we measured that late

**S4 M2c:** for 2026-07-27 alone, CSVs hold **111 fills / $5,852.24**; both md reports hold **65 trades / $2,710.55**.

I found this at S4, after S1/S2/S3 had already assumed "corpus = the md files." **Every earlier section's corpus size may be an undercount.** S1's skeleton, S2's 954-line budget, S3's citation counts — all measure the *reports*, not the *record*.

**Concern:** if the fills are the real corpus, S2's verified "87 trades" is 87 **written-down** trades, not 87 executed. I never reconciled those. **Do not let the final plan quote a trade count without naming which layer it counts.**

---

## 3. 🟠 Numbers I asserted that drifted when re-measured

Three of the four models produced figures that moved on re-measure, and I corrected them in the README. **The pattern is consistent: ratios survive, precise counts don't.**

| Figure | Worker said | Measured | Drift |
|---|---|---|---|
| Dedup census | 47/187 of 719 | 50/191 of 715 | ~1% |
| Pairwise similarity | 91 pairs ≥0.25 | 101/496 | +11% |
| Status vocabulary | 5 forms | 7 forms | +40% |
| Citation scope | 11 IDs / 9 files | **6 IDs / 5 files** | **−45%** |
| Dated rule evidence | 7/31 | 8/32 | ~0 |

**Concern:** the final plan will quote exact numbers from 16 proposals. **Every number that survives into the build must be re-derived by the script that will build it**, not copied from a proposal. Proposals are arguments; they are not oracles.

---

## 4. 🟠 Two "dead" things I am not sure are dead

- **`R-MGMT-07`** — 0 occurrences in the rulebook, but **cited 6 times** in the old corpus. I called it "never existed." It may be a rule that was **proposed in a session and never promoted** (hy4 found `R-TEMP-01/02/03` doing exactly that). **"Never existed" vs "existed as a temp and was dropped" are different tombstones** and I only proved the first half.
- **`chunk_writer.py` / `benchmark_subagent.py`** — 0 code callers, 0 skill refs, so I called them removable. **But a static census cannot see a shell alias, a scheduled task, or a human habit.** Removing a tool a person uses weekly is worse than keeping dead code.

**Concern:** my deletion test is *static*. It needs a **human "do you still run this?"** before the final plan deletes anything executable.

---

## 5. 🟡 The unverified-but-load-bearing claims

These were proposed and never disproved, but I also never confirmed them:

- **seaglass S2:** the ~570-line per-day file stays readable — mitigated only by a ≤25-line header rule, **not proven**
- **seaglass S2:** `day_headline` may be empty exactly on bad days — the corpus's only headline came from a **strong** day
- **hy4 S2:** the 40-line yield cap is a judgment, not a derived optimum
- **hy4 S3:** 25/31 rules composite / 18 testable — **lexical heuristics the worker itself labelled as such**
- **raccoon S3:** the "rot vs citation-discipline gap" discriminator — I proposed it, **never ran it**
- **P3_S4 §6:** promised a 79-row oracle that does not exist (48 measured). **If P3 was wrong here, P3 may be wrong elsewhere and I only spot-checked.**

**Concern:** the final plan inherits S3's biggest open question unresolved — **are the 26 uncited rules rot or an unmeasured discipline gap?** The discriminator is one query away and nobody ran it.

---

## 6. 🟡 Structural concerns about the method itself

- **Sections were built in order but S1's output was never revisited.** S1 wrote the skeleton first; S2-S5 each found something that changes it (S4's fills layer, S5's live tooling). **S1 is the oldest proposal and the least re-validated.**
- **The ban list prevents duplication but also prevents synthesis.** Four models hunting *different* ground means **no two proposals ever argue the same point**. That is why there are no winners to pick — the final pass must **compose**, not choose.
- **Every section's proposals are ~150-300 lines. The final plan cannot be the union** — 16 proposals / 3,502 lines. It must be a *reduction* with an explicit "rejected because" column.

---

## 7. What I would do first in the final pass

1. **Conflict sweep** across all six sections (the table in §1) — before merging anything.
2. **Re-derive every surviving number** with the build script, not from prose.
3. **Ask the user three questions** the corpus cannot answer:
   - Migrate the **reports** or the **fills**?
   - Which rules is the trader expected to **recall in-session** vs study?
   - Which scripts do you **actually still run**?
4. **Write S1 last, not first** — it is the only section with no later validation.

---

🦝 *That's the whole list. Six concerns, honestly ranked. If the final pass fixes only §1 and §2, the plan will hold; the rest are nice-to-haves.*
