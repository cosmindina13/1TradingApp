# 🦝 TOOL ISSUES & FIXES — Living Log

> **Purpose:** Check this BEFORE fighting a tool for more than 2 attempts.
> **Rule:** When a tool fails twice with the same error, STOP retrying it identically. Switch mechanism, verify the result.
> **How to add:** Append a new numbered entry at the bottom. Keep each one tight: Symptom / Root cause / Fix / Prevention.

---

## 🔁 The Golden Rule

**Never re-send the same broken call a third time.** The runtime literally warns about this (`repeated_exact_failure_warning`).

**Decision table:**

| Tool that failed | Switch to | Verify by |
|---|---|---|
| `write_file` drops content (>8KB) | `chunk_writer.py --target X --from-file Y` | MD5 match |
| `patch` (non-unique / missing params) | `execute_code` Python `open(..., 'a')` or read→replace→write | count rows before/after |
| `execute_code` subprocess POSIX cmd (`cat`) | plain Python `open()` — sandbox is native Windows Python, NOT bash | print result |
| `terminal` (command dropped / NoneType) | re-issue once; if it fails again, use `execute_code` → `terminal()` from hermes_tools | exit_code == 0 |
| Script fails `ModuleNotFoundError` | venv python `E:/1TradingApp/.venv/Scripts/python.exe` | script's own output |
| `read_file` dedup trap (`KeyError: 'content'`) | check `result.get('content_returned')` first; fall back to `open()` | read-back |

---

## Issue #1 — Free-tier model drops large tool-call args

**Symptom:** `write_file` → `missing required field 'content'`; `execute_code` → `No code provided`; `terminal` → `expected string, got NoneType`. Model re-sends identical broken calls in a loop.

**Root cause:** `dots-3-note-preview:free` collapses tool-call arguments mid-emission above ~8KB. Small payloads always work; every failure is a large-payload write.

**⚠️ The ~8KB ceiling is on the JSON payload, NOT the raw file size.** When `write_file` emits, the `content` field is embedded in JSON — newlines become `\n`, quotes become `\"`, backslashes become `\\`. A 5KB markdown file with code blocks, tables, and quotes can balloon to 8–12KB in the serialized payload. The model's output pipeline starts corrupting somewhere in that pipeline, and the `content` field arrives empty or partial.

**Why the ceiling isn't a clean cutoff:**
- **JSON escaping** — special characters expand the payload 1.3–1.5×
- **Context pressure** — when the session is already at 10M+ tokens, the effective threshold drops
- **Content complexity** — nested JSON, deep markdown, and tables stress serialization more than plain text
- **Retry degradation** — after one failed attempt, the model's output fidelity diminishes, making re-emission harder

**Practical rule:** The 6KB proactive threshold in `chunk_writer.py` is a safety margin, not the failure point. A 5KB plain-text file with no special characters will almost always work. A 6KB file with code blocks, tables, and nested markdown — route through `chunk_writer.py` without testing. The 6KB rule is deliberately conservative so you never hit the failure.

**Fix:** For files ≤8KB, `write_file` is fine. For anything bigger, use `chunk_writer.py` — one call, splits at safe boundaries, verifies each chunk, reassembles byte-perfect. Tested at 22.9KB: 4 chunks, MD5 match confirmed. `z-ai/glm-5.3` handles large payloads fine — model choice matters.

**⚠️ PROACTIVE RULE — don't wait for failure:**
If the file you're about to write is **>6KB**, route through `chunk_writer.py` **immediately**. Do NOT try `write_file` first and then switch after it drops. The failure is predictable — the model collapses tool-call args above ~8KB on free/preview tiers. Every wasted attempt burns a turn and risks a repeated_exact_failure_warning loop. Check the byte size first, decide in one step, execute in one step.

**Prevention:** Never write files >8KB through `write_file` on free/preview models. Route through `chunk_writer.py` and always verify read-back. `chunk_writer.py` lives at `query-ai-scripts/chunk_writer.py` — same directory as this file.

---

## Issue #2 — `patch` loop: non-unique old_string + missing params

**Symptom:** `patch` fails 3× — once missing `path`, twice on non-unique `old_string` (matches multiple agents' sections in shared files).

**Root cause:** (1) Dropped args (same free-tier disease), (2) `old_string` isn't anchored uniquely — fuzzy matching can't disambiguate structurally identical blocks.

**Fix:** `execute_code` with Python `open(..., 'a')` — pure append, no matching needed. Or read→replace→write with line-anchored regex.

**Prevention:** In shared multi-agent files, never patch on a string that could exist in another agent's section. If the goal is "add to end of file", use append, not patch.

---

## Issue #3 — `execute_code` is NOT bash

**Symptom:** `subprocess.run(['cat', path])` → `FileNotFoundError: [WinError 2]`.

**Root cause:** The `execute_code` sandbox runs native Windows Python (uv-managed, no MSYS PATH). POSIX binaries (`cat`, `grep`, `ls`) don't exist there. `cat` only works in the `terminal` tool, which goes through git-bash.

**Fix:** Plain Python — `with open(path, encoding='utf-8') as f: lines = f.readlines()`.

**Prevention:** Inside `execute_code`, use pure Python stdlib file-ops. Reserve POSIX commands for the `terminal` tool. Pass `encoding='utf-8'` explicitly for files with emoji/special chars.

---

## Issue #4 — System python lacks project deps

**Symptom:** `python session_startup.py` → `ModuleNotFoundError: No module named 'duckdb'`.

**Root cause:** Bare `python` resolves to system 3.11 install, which doesn't have project packages. All TradingTools scripts depend on the project venv.

**Fix:** `"E:/1TradingApp/.venv/Scripts/python.exe" script.py` — works immediately.

**Prevention:** NEVER run TradingTools scripts with bare `python`. Always the venv interpreter.

---

## Issue #5 — `read_file` dedup trap

**Symptom:** `KeyError: 'content'` — dict has `status: unchanged`, `content_returned: false`, no content key.

**Root cause:** Hermes dedupes unchanged reads and returns a pointer instead of content. Code that blindly does `result['content']` crashes; the model then retries the same call.

**Fix:** Check `result.get('content_returned')` first. If false, use earlier in-chat content or read directly with Python `open()`.

**Prevention:** In any `execute_code` file-read helper, fall back to `open()` when `content_returned` is false. Never index `.content` without checking.

---

## Issue #6 — Stale path in skill doc

**Symptom:** `File not found` for `TradingWorkflow/market-feedback.md`.

**Root cause:** Doc drift — playbook files were consolidated; the skill reference wasn't updated.

**Fix:** Read `trading-reference.md` and `trade-analysis.md` instead. Session feedback lives in `Feedback/`.

**Prevention:** When a playbook read 404s, search the folder for the closest match instead of assuming the skill's path is right. Verify paths against the actual tree.

---

## Issue #7 — `chunk_writer.py`: automate chunked writes

**Context:** Manual chunking burns 4+ tool calls per file — split, write chunk 1, write chunk 2, verify, stitch. Error-prone: chunks drift, mid-sentence cuts, order mixups.

**Fix:** `chunk_writer.py` at `query-ai-scripts/chunk_writer.py`. One call does it all:

```bash
python chunk_writer.py --target file.md --from-file source.md   # write + auto-reassemble
python chunk_writer.py --target file.md --reassemble            # reassemble existing chunks
cat big_file.md | python chunk_writer.py --target file.md      # pipe via stdin
```

**How it works:** Splits at paragraph breaks first, then table-row boundaries, never mid-row. Each chunk verified on write (byte count + content equality). Reassembly sorted by chunk index with gap detection. Chunks auto-cleaned after reassemble. Tested: 22.9KB → 4 chunks → byte-perfect MD5 match.

**Prevention:** Use this instead of manual chunking for any file >8KB. The script itself is small enough for `write_file` to deploy directly.

---

---

## Issue #10 — `execute_code` with empty `code` param is silently dropped

**Symptom:** `execute_code` → `No code provided. execute_code requires a non-empty 'code' parameter`. Model re-sends identical broken calls in a loop (3+ times), each returning the same error, triggering `repeated_exact_failure_warning`.

**Root cause:** Same free-tier payload-collapse as Issue #1, but for `execute_code`'s `code` field. When the model's output pipeline is under context pressure, the `code` argument arrives empty or partial. The tool returns a clean error instead of executing, so the model doesn't know the arg was dropped — it just sees "I need to send code" and re-sends the same broken call.

**Fix:** Before any `execute_code` call, verify the `code` parameter is non-empty and syntactically complete. If a call returns `No code provided`, do NOT re-send the same call — the payload was dropped. Instead:
1. Reduce the code size (smaller, focused snippets)
2. Use `terminal` for simple commands instead
3. For file writes, use `write_file` with small payloads or `chunk_writer.py`

**Prevention:** The `execute_code` tool is reliable for small, focused code snippets (<2KB). For larger code blocks, split into multiple smaller calls or write to a file first via `write_file` then execute the file. Never send a large `execute_code` payload when context pressure is high.

---

## Issue #11 — `python3` in bash resolves to the broken WindowsApps stub

**Symptom:** `python3 -c "..."` in the `terminal` tool (git-bash) → `/usr/bin/bash: line N: /c/Users/cosmin/AppData/Local/Microsoft/WindowsApps/python3: Invalid request code` (exit 126).

**Root cause:** git-bash's PATH puts the WindowsApps `python3.exe` stub first. This stub is broken — it's a redirector that fails with "Invalid request code" instead of executing Python. The real Python is at `E:/1TradingApp/.venv/Scripts/python.exe` (or the uv-managed interpreter).

**Fix:** Never use bare `python3` or `python` in the `terminal` tool. Always use the full path to the venv interpreter:
bash
"E:/1TradingApp/.venv/Scripts/python.exe" -c "..."

Or for scripts:
bash
"E:/1TradingApp/.venv/Scripts/python.exe" script.py

**Prevention:** The `terminal` tool runs through git-bash, which inherits the Windows PATH. The WindowsApps stub always wins. If a `python3` command fails with "Invalid request code" or "command not found", switch to the venv interpreter immediately — don't retry with `python` (same problem).

---

*Created: 2026-09-02 · Updated: 2026-09-10 (Issue #10 execute_code empty-code drop, Issue #11 python3 WindowsApps stub, headroom launcher verification trap)* (threshold confirmed, chunk_writer.py verified)* ✨
