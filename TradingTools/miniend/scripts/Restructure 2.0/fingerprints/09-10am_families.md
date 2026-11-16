# 09-10am evidence families — flatten / roundtrip fingerprint

**Module:** `TradingTools/miniend/scripts/09-10am_open/event_data/normalized/`
**Script:** `TradingTools/miniend/scripts/Restructure 2.0/fingerprints/09-10am_roundtrip.py`
**Run (UTC-only artifacts, no clock in the payload names):** all 157 live files, 8 families.
**Purpose:** de-risk Phase 1b — prove one file ⇄ one flat DB-shaped row is lossless, before any schema is built.

## Live counts and verdicts

| family | files | distinct payloads | verdict |
|---|---|---|---|
| `0900_0910` | 20 | 18 | duplicate |
| `0915_1000` | 20 | 18 | duplicate |
| `0919_drop` | 20 | 18 | duplicate |
| `box_flag` | 20 | 20 | unique |
| `event_length` | 20 | 20 | unique |
| `london_open` | 20 | 20 | unique |
| `outcomes` | 17 | 17 | unique |
| `phase` | 20 | 20 | unique |
| **total** | **157** | **151** | — |

All 157/157 files roundtrip: `json.dumps(unflatten(flatten(load(f))), sort_keys=True) == json.dumps(load(f), sort_keys=True)`.
Script exit code: **0**. Every file printed `ROUNDTRIP OK <n>/<n>`; no `ROUNDTRIP FAIL` line.

## Duplicate groups (why `distinct` < `files`)

Three families collapse 9 files into 3 payloads. The shared dates are exactly the
overnight-rollover days — **2026-07-31, 2026-08-05, 2026-08-11** — which carry no session:

| family | dates sharing one payload |
|---|---|
| `0900_0910` | 2026-07-31, 2026-08-05, 2026-08-11 |
| `0915_1000` | 2026-07-31, 2026-08-05, 2026-08-11 |
| `0919_drop` | 2026-07-31, 2026-08-05, 2026-08-11 |

Their post-strip payload is identical *by content*, not just by timestamp:
`events = []`, `windows = {}`, `coverage.status = "MISSING"`,
`warnings = [{"code": "MISSING_RESULT", "path": "source", ...}]`, `observed_bars = 0`.
So this is a genuine "no session" sentinel, matching the project rule that these three
days are **excluded, not missing** — the duplication is expected, not corruption.

## What this proves for the DB layer

- **One row per file is lossless.** 157/157 files survive `payload → flat map → payload` byte-identically under `sort_keys=True`. The flat map (`"a.b.c" → scalar`, lists indexed `"a.0.key"`) is therefore a valid single-row encoding of a whole evidence file — no information is lost by storing a file as one row plus columns.
- **`generated_at_utc` is the only field that had to be removed.** It is present in 140/157 files (absent in all 17 `outcomes` files) and stripping it is what makes the hashes stable. It is the sole volatile field; every other leaf is deterministic. The stripper walks the whole tree, so a nested occurrence would be caught too (measured: 0 nested occurrences today).
- **Duplicates mean N files collapse to fewer distinct rows.** 157 files → 151 distinct payloads; the store must expect `COUNT(DISTINCT payload_hash) < COUNT(*)` and must not treat that as a defect.
- **The grain is (module, date); duplicate handling is dedupe-not-error.** Each file is keyed by (family module, `session_date`), so a re-run on the same date is an upsert/replace, never a second row and never a hard failure.
- **Derived columns are safe.** Flattening yields only str/int/float/bool/None leaves, so the flat map maps cleanly onto typed columns; `{}` and `[]` are kept as explicit leaves (465 empty dicts, 218 empty lists measured) precisely so an empty container roundtrips instead of being dropped as "no value".
- **No path-encoding hazards here.** Measured across all 157 files: 0 keys containing `.` (no `a.b.c` segment collisions), 0 numeric-looking dict keys (so "next segment is an int ⇒ list" is unambiguous), max nesting depth 6, no NaN/Infinity floats.

## Edge cases exercised (negative controls, not part of the gate output)

- Roundtrip verified on synthetic payloads: empty dict/list as leaves, nested list-of-list-of-dict, negative-exponent floats, `null` inside list-of-dicts, root-level `[]` and `{}`, and `generated_at_utc` present at top level, nested in a dict, and nested inside a list element — all strip correctly.
- Failure path verified: a malformed JSON file in a scratch temp dir (never in the repo) prints `ROUNDTRIP FAIL <path>  (JSONDecodeError: ...)` and the script returns exit code 1, while the valid file in the same family still reports OK.

## Exact command and captured output

Command (from the repo root `E:\1TradingApp`):

```
python "TradingTools/miniend/scripts/Restructure 2.0/fingerprints/09-10am_roundtrip.py"
```

Captured output (exit code 0):

```
ROUNDTRIP OK 20/20  family=0900_0910  distinct=18  verdict=duplicate
ROUNDTRIP OK 20/20  family=0915_1000  distinct=18  verdict=duplicate
ROUNDTRIP OK 20/20  family=0919_drop  distinct=18  verdict=duplicate
ROUNDTRIP OK 20/20  family=box_flag  distinct=20  verdict=unique
ROUNDTRIP OK 20/20  family=event_length  distinct=20  verdict=unique
ROUNDTRIP OK 20/20  family=london_open  distinct=20  verdict=unique
ROUNDTRIP OK 17/17  family=outcomes  distinct=17  verdict=unique
ROUNDTRIP OK 20/20  family=phase  distinct=20  verdict=unique

-- duplicate payload groups (dates sharing one canonical payload) --
  0900_0910: 2026-07-31, 2026-08-05, 2026-08-11
  0915_1000: 2026-07-31, 2026-08-05, 2026-08-11
  0919_drop: 2026-07-31, 2026-08-05, 2026-08-11

-- markdown table --
| family | files | distinct payloads | verdict |
|---|---|---|---|
| `0900_0910` | 20 | 18 | duplicate |
| `0915_1000` | 20 | 18 | duplicate |
| `0919_drop` | 20 | 18 | duplicate |
| `box_flag` | 20 | 20 | unique |
| `event_length` | 20 | 20 | unique |
| `london_open` | 20 | 20 | unique |
| `outcomes` | 17 | 17 | unique |
| `phase` | 20 | 20 | unique |
```

Live count check used to confirm the file census (8 families, 157 files):

```
$ cd "TradingTools/miniend/scripts/09-10am_open/event_data/normalized" && for d in */; do printf "%s=%s\n" "${d%/}" "$(ls -1 "$d" | wc -l)"; done
0900_0910=20
0915_1000=20
0919_drop=20
box_flag=20
event_length=20
london_open=20
outcomes=17
phase=20
```
