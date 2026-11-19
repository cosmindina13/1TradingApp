# OpenCode Free-Tier Usage Tracking

**How to measure your daily free-tier budget, and what it actually is.**

---

## TL;DR — the budget

| Metric | Measured value |
|---|---|
| **Tool-calling turns per day** | **~250–320** |
| **Billed tokens per day** | **~950K – 1.15M** |
| Cache-read per day (cheap, not billed the same) | ~8–10M |
| Cost | **$0.00** |
| Supervisor-sized runs per window | **~3–4** |
| Refill window | **multi-hour** (7h15m observed) |
| Account-wide, not per-model | ✅ hits every `*-free` slug at once |

---

## Measured buckets

| Date | Calls | Billed tokens | Input | Output | Reasoning | Cache read | Drained at |
|---|---:|---:|---:|---:|---:|---:|---|
| 2026-11-12 | 321 | 1,156,830 | 970,305 | 186,525 | — | 7,746,368 | 03:20 UTC |
| 2026-11-16 | 287 | 949,477 | 702,689 | 131,663 | 115,125 | 9,572,608 | 03:17 UTC |

**Read:** budget ~300 turns or ~1M billed tokens. Plan ~4 supervisor runs; expect the 3rd–4th to die mid-task.

### Per-agent split (2026-11-16)

| Agent | Sessions | Input | Output | Reasoning |
|---|---:|---:|---:|---:|
| `dex` | 7 | 283,123 | 32,004 | 40,355 |
| `deepseek` | 4 | 181,174 | 22,243 | 23,254 |
| `supervisor` | 3 | 125,805 | 43,378 | 18,937 |
| `traderwork` | 3 | 103,201 | 33,989 | 32,567 |

**Read:** `dex` is cheap per turn but burns input fast on big file reads. `supervisor` costs the most per turn (43K output — it writes plans/specs). Reasoning is ~12% of billed — complex tasks cost more.

---

## How to measure it (the recipe)

DB: `C:/Users/cosmin/.local/share/opencode/opencode.db` (SQLite)

**Critical gotcha:** `session_message.data` JSON has **NO tokens field** — only `time`, `agent`, `model`, `content`, `snapshot`, `finish`, `error`. Tokens live in the **`session_v2` aggregate table**.

**Second gotcha:** `time_created` is **epoch MILLISECONDS** in both tables. Do not multiply or divide.

### One-shot script

Save as `opencode files/usage_report.py`:

```python
"""Daily OpenCode free-tier usage report.

Run:  python "opencode files/usage_report.py"            # today
      python "opencode files/usage_report.py" 2026-11-12  # a specific date
"""
import sqlite3, sys, datetime

DB = "C:/Users/cosmin/.local/share/opencode/opencode.db"

def main():
    day = sys.argv[1] if len(sys.argv) > 1 else None
    if day:
        d = datetime.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
    else:
        d = datetime.datetime.now(datetime.timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0)
    start = int(d.timestamp() * 1000)

    db = sqlite3.connect(DB)
    c = db.cursor()

    c.execute("""
        SELECT COUNT(*), SUM(tokens_input), SUM(tokens_output),
               SUM(tokens_reasoning), SUM(tokens_cache_read), SUM(cost)
        FROM session_v2 WHERE time_created >= ?
    """, (start,))
    sessions, inp, outp, reas, cache, cost = c.fetchone()
    inp, outp, reas, cache = inp or 0, outp or 0, reas or 0, cache or 0

    c.execute("""SELECT COUNT(*) FROM session_message
                 WHERE type='assistant' AND time_created >= ?""", (start,))
    calls = c.fetchone()[0]

    c.execute("""SELECT COUNT(*) FROM session_message
                 WHERE type='assistant' AND json_extract(data,'$.finish')='tool-calls'
                   AND time_created >= ?""", (start,))
    tool_turns = c.fetchone()[0]

    c.execute("""SELECT COUNT(*) FROM session_message
                 WHERE type='assistant' AND json_extract(data,'$.finish')='error'
                   AND time_created >= ?""", (start,))
    errors = c.fetchone()[0]

    print(f"Date:            {d.date()}")
    print(f"Sessions:        {sessions}")
    print(f"Assistant calls: {calls}")
    print(f"Tool-calling:    {tool_turns}")
    print(f"Errors (quota):  {errors}")
    print(f"Billed tokens:   {inp + outp + reas:,}")
    print(f"  input:         {inp:,}")
    print(f"  output:        {outp:,}")
    print(f"  reasoning:     {reas:,}")
    print(f"Cache read:      {cache:,}")
    print(f"Cost:            ${cost or 0:.4f}")
    print()
    c.execute("""
        SELECT agent, COUNT(*), SUM(tokens_input), SUM(tokens_output), SUM(tokens_reasoning)
        FROM session_v2 WHERE time_created >= ?
        GROUP BY agent ORDER BY SUM(tokens_input) DESC
    """, (start,))
    print(f"{'agent':<20}{'sess':>5}{'input':>11}{'output':>10}{'reason':>10}")
    print("-" * 56)
    for a, s, i, o, r in c.fetchall():
        print(f"{str(a):<20}{s:>5}{(i or 0):>11,}{(o or 0):>10,}{(r or 0):>10,}")

if __name__ == "__main__":
    main()
```

### Quick one-liner (no file needed)

```bash
cd /e/1TradingApp && python -c "
import sqlite3,datetime
db=sqlite3.connect('C:/Users/cosmin/.local/share/opencode/opencode.db');c=db.cursor()
s=int(datetime.datetime.now(datetime.timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0).timestamp()*1000)
c.execute('SELECT COUNT(*),SUM(tokens_input),SUM(tokens_output),SUM(tokens_reasoning),SUM(tokens_cache_read) FROM session_v2 WHERE time_created>=?',(s,))
n,i,o,r,ca=c.fetchone()
print(f'calls={n} billed={(i or 0)+(o or 0)+(r or 0):,} cache={(ca or 0):,}')
"
```

---

## Diagnosing a stall

| Symptom | Query | Meaning |
|---|---|---|
| Quota hit | `SELECT COUNT(*) FROM session_message WHERE json_extract(data,'$.finish')='error'` | Account-wide free-tier exhausted |
| Which model died | `SELECT json_extract(data,'$.model.id') FROM session_message WHERE type='assistant' LIMIT 1` | The banner lies; the DB doesn't |
| Worker did nothing | Check the deliverable file exists | Step cap (12), not a token limit |
| Refill check | One-line prompt on any `*-free` slug | Multi-hour window |

**Quota error signature** (from `session_message.data`):
```json
{"type":"provider.quota","status":429,
 "message":"Free usage limit reached. Free models work in OpenCode ..."}
```

---

## Rules of thumb

1. **Stagger dispatches** — parallel workers burn the same shared bucket.
2. **Probe before a big run** — a supervisor-sized run started blind just wastes the attempt.
3. **Cheapest-first ordering** — mechanical chunks first, so a cutoff leaves a clean resume point.
4. **Never resume a stuck session** — spawn a fresh worker with `progress.md` as context.
5. **Reasoning is billed** — ~12% of total. Hard tasks cost more per turn.
6. **Cache-read is ~10× input but cheap** — don't optimize for it.