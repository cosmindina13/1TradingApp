# Phase 1b — FLATTEN FIRST: the pre-schema consolidation plan

**Status: PLAN ONLY. Nothing in this document has been built.**

**Why this document exists:** you are right that 285 JSON files must not become 285 tables. This
plan flattens the JSON **before** any table is designed, so the schema is a *consequence* of the
flattened shapes rather than a guess.

**Depends on:** `PHASE1_IMPLEMENTATION_PLAN.md` (the global DB design, `global_processed.duckdb`).
This document comes **before** it in execution order.

---

## 1. The measured finding — 285 files, 43 shapes

Walked every `.json` under `TradingTools/miniend/scripts/`, normalised dates to `<DATE>`:

| section | files | distinct shapes | of which per-date repeats |
|---|---|---|---|
| 07-09am | 11 | 11 | 0 |
| 09-10am | **182** | **6** | **177** |
| 10-11am | 68 | 19 | 53 |
| 11-12am | 22 | 6 | 17 |
| 12-1pm | 2 | 2 | 0 |
| **total** | **285** | **43** | **249** |

**249 of 285 files are the same shape repeated once per date.** That is the entire flattening
opportunity, and it is arithmetic, not opinion.

```
285 files  ──►  43 shapes  ──►  ~11 real tables
                    │
                    └─ 7 shapes account for 249 of the 285 files
```

**The 7 big reducers:**

| files | collapses to | where |
|---|---|---|
| **177** | 1 shape | `09-10am/event_data/normalized/<family>/<DATE>.json` — 8 families × ~20 dates |
| 17 | 1 shape | `10-11am/findings/<DATE>_event_data.json` |
| 17 | 1 shape | `10-11am/findings/<DATE>_phase.json` |
| 17 | 1 shape | `10-11am/findings/start_of_hour_<DATE>.json` |
| 17 | 1 shape | `11-12am/event_1100_*_<DATE>.json` |
| 2 | 1 shape | `start_of_hour_all.json` (duplicate pattern) |
| 2 | 1 shape | `late_hour_movement_<DATE>.json` |

**That is 249 files → 7 tables.** Everything else (36 single-instance files) is genuinely
different content and needs a human decision per file — those are the ones that could have become
your "+500 tables", and there are only 36 of them.

---

## 2. What a flattened shape looks like (measured, not drawn)

`09-10am/event_data/normalized/0900_0910/2026-07-30.json` (1,844 B) — every one of the 20 dates
has the **same 20 top-level keys**:

```
contract, result_type, module, module_version, generated_at_utc,
instrument, time_basis, session_date, resolution, aggregation_period,
coverage, windows, events, measurements, features, labels, comparisons, warnings, source, legacy
```

**9 of those 20 keys are constant across every date** (`contract="miniend.result/1.0"`,
`instrument="NQ"`, `time_basis="UTC"`, `resolution="1min"`, …). They are not data — they are
per-file boilerplate repeated 285 times.

**The flattened form keeps only what varies:**

| today (per file, ×285) | flattened (one table) |
|---|---|
| 9 constant envelope keys repeated in every file | **1 row in a `tool_runs` table** |
| `session_date` as a filename | a column |
| `measurements`, `events`, `coverage` nested dicts | columns, or child tables only if they are genuinely 1-to-many |

**Rule that prevents 500 tables:** a nested dict becomes a **column** unless it is a list whose
length varies per date. Lists → child table. Dicts → columns. Measure this per shape; do not
assume.

---

## 3. The flattening procedure (per shape, repeatable)

For each of the 43 shapes, run the same 5 steps. Nothing is deleted until step 5 passes.

### Step 1 — fingerprint
Hash every file in the shape (`sha256` of the parsed JSON with `generated_at_utc` removed, so
timestamps don't create false differences). Output: `N files, M distinct payloads`.

**Gate:** if `M == 1`, the files are pure duplicates — collapse to one row, no schema question.

### Step 2 — extract the varying set
Union of all keys, and for each key: how many files have it, and how many *distinct values*.
A key with 1 distinct value across all dates is **envelope**, not data.

**Gate:** write `flattening/<shape>.report.md` with the table: `key | present in N | distinct values | verdict (envelope|column|child-table)`.

### Step 3 — propose the flattened form
One row per date. Envelope keys → a single `tool_runs` row. Columns for scalars. Child table only
where the value is a variable-length list.

**Gate:** the flattened row count must equal the file count for that shape (no data lost), and
every value must be reconstructible: `unflatten(row) == original file` (modulo `generated_at_utc`).

### Step 4 — round-trip proof
Write the flattener's inverse. Load all files → flatten → unflatten → **byte-compare** against the
originals (ignoring `generated_at_utc`).

**Gate: `ROUNDTRIP OK <n>/<n>`.** This is the only proof that flattening is lossless. No gate, no
flatten.

### Step 5 — cutover, one shape at a time
Only after step 4 passes for that shape: the section's writer emits the flattened form, the old
files stay on disk untouched, and a `deprecated.json` marks them. **Deletion is a separate commit,
after every section passes.**

---

## 4. Order — flatten the biggest, most regular shapes first

| step | target | files → rows | why first |
|---|---|---|---|
| **1** | `09-10am/event_data/normalized/*` (8 families) | **177 → 8 tables** | biggest win, perfectly regular (identical 20 keys), one writer (`build_event_data.py`, 432 lines) |
| **2** | `10-11am/findings/` | 53 → 3 tables | regular `<DATE>_*.json` pattern |
| **3** | `11-12am/event_1100_*` | 17 → 1–2 tables | regular |
| **4** | `07-09am` (11 files) + `12-1pm` (2) | 13 → 2 tables | small; 07-09am has the only real readers (`docs/Tutorials/`) — do last among the per-date ones |
| **5** | the **36 single-instance files** | 36 → decide per file | **this is where table-count discipline lives** — each needs a human verdict: table, or leave as a file |

**Do NOT flatten step 5 mechanically.** A file that exists once, has a bespoke shape, and is read
by nobody is not a table — it is a document. Those stay as files, or get deleted after their
consumer is gone.

---

## 5. The schema, derived from the flattening (not guessed)

After steps 1–4, the shape of the DB is **known**, not designed:

| table | source shape | rows at 20 dates | rows at 50 dates |
|---|---|---|---|
| `tool_runs` | the 9 constant envelope keys | 43 (one per shape) | 43 |
| `spike_events` | 09-10am `0900_0910`, `0915_1000`, `0919_drop` | ~20 × events/day | ~50 × events/day |
| `phase` | 09-10am `phase`, 10-11am `<DATE>_phase` | ~20 | ~50 |
| `consumption` | 09-10am `outcomes` | 17 | ~50 |
| `event_length` | 09-10am `event_length` | 20 | 50 |
| `start_of_hour` | 10-11am, 07-09am | 17 | 50 |
| `event_1100_*` | 11-12am families | 17 | 50 |

**~11 tables, not 285.** And every one of them is justified by a measured shape, not by a hunch.

**Key design rule that survives flattening:** store per **(tool, session_date, config_hash)**.
Two sections running the same tool with different thresholds produce **different rows**, not
silently merged ones — that is what makes the config differences visible instead of erasing them.

---

## 6. Acceptance for this phase (nothing built yet — these are the gates to build against)

```bash
# per shape, steps 1-4:
python -m flatten.fingerprint  --shape <name>     # "N files, M distinct payloads"
python -m flatten.report       --shape <name>     # writes flattening/<name>.report.md
python -m flatten.roundtrip    --shape <name>     # "ROUNDTRIP OK n/n"   <-- hard gate

# whole phase:
python -m flatten.audit                            # "285 files -> 43 shapes, 0 unpaired"
```

**Exit criteria:** every one of the 43 shapes has a report and a passing round-trip, OR is
explicitly classified as "leave as a file" with a reason.

---

## 7. Risks and kill tests

1. **A shape may not be regular.** 09-10am's 20 keys look uniform, but `measurements` has 11
   sub-keys in one date and possibly a different set in another. *Kill test:* step 2's distinct-value
   count per key. If a key has >1 sub-key set, it is a child table, not a column.
2. **`generated_at_utc` makes every file unique.** Fingerprinting must exclude it, or `M == N`
   always and the duplicate detection is useless.
3. **Some files are inputs, not outputs.** `10-11am/context/` (6 files) and `volume_filter_09_11.json`
   look like hand-made inputs, not tool output. *Do not flatten inputs into tables* — they are
   config, and config belongs in a versioned file, not a row.
4. **The 36 single-instance files are the real risk.** If each gets a table, you get exactly the
   "+500 tables" you want to avoid. *Rule: a table needs ≥1 consumer today and a repeated shape.
   No repeat, no table.*
5. **Nothing here is allowed to break a report.** Every shape's round-trip must pass before its
   section's writer is touched.

---

## 8. What this plan deliberately does not do

- **No tables created.** This phase produces flattening reports + round-trip proofs only.
- **No JSON deleted.** Deletion waits until all sections read from the flattened form.
- **No section scripts edited.** The writer change is a separate step, per section, after its
  shapes pass round-trip.
- **No DB file created.** `global_processed.duckdb` is built in the next phase, from shapes that
  are already proven.

**One line:** flatten to prove the shape, then let the schema fall out of the proof. 285 → 43 → ~11,
and every table earns its place by being a repeated shape with a consumer.