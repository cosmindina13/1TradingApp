# OPERATIONS.md — running, regenerating and debugging the chart tool

Audience: the next editor who has to run or modify `charttools/` without re-deriving it.
Every fact below is cited to a `file:line` or a measured command (2026-12-23, Windows,
`.venv` at `E:/1TradingApp/.venv/Scripts/python.exe`).

## 1. Start & stop the server

- App: Starlette + uvicorn, `serve.py:103-120` (app), `serve.py:123-139` (`main`).
  argparse: `--port` default **8765**, `--host` default **127.0.0.1** (`serve.py:124-127`);
  `uvicorn.run(...)` at `serve.py:138`.
- Start (from `TradingTools v2/scripts/`):
  `python charttools/serve.py`  — or from anywhere:
  `python "TradingTools v2/scripts/charttools/serve.py"` (no cwd dependency: `SCRIPTS` is
  computed from `Path(__file__).resolve().parent` at `serve.py:47-48`).
- One-shot launcher (starts server detached if down, then opens browser):
  `python charttools/open_chart.py --section 07-09am_open [--port N]`.
  `DEFAULT_PORT = 8765` (`open_chart.py:21`), `DEFAULT_SECTION = "07-09am_open"`
  (`open_chart.py:22`), args `--section/--port/--any-port/--no-start/--dry-run/--json` at
  `open_chart.py:96-106`. It probes `server_up()` on `/` (`open_chart.py:36-44`), spawns
  `serve.py --port N` detached (`open_chart.py:47-68`), resolves the page path from
  `PAGE_CANDIDATES` (`open_chart.py:73-92`) and opens
  `http://127.0.0.1:<port><page>?section=<name>` (`open_chart.py:121`).
- URL: `http://127.0.0.1:8765/charttools/pages/spike_chart.html` (append
  `?section=<name>`). **Must be `http://`** — Chrome blocks ES-module imports of `file://`
  URLs (origin `null`): `serve.py:3-8`, `SERVE.md:28-41`.
- Stop: Ctrl+C in the server terminal, or kill the listener on the port — Windows:
  `netstat -ano | findstr :8765` then `taskkill /PID <pid> /F`.
- **A printed banner is NOT proof the server is up.** `serve.py:132-136` prints the banner
  BEFORE `uvicorn.run` binds (`serve.py:138`); on a port collision it prints then dies with
  `Errno 10048` (`SERVE.md:125-131`). Verify with:
  `curl -sS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8765/healthz` -> `200` = up
  (measured: `200`, body `{"ok":true}`).
- Changing the port: pass `--port N` to `serve.py` AND the same `--port N` to
  `open_chart.py` (`DEFAULT_PORT` is a literal, `open_chart.py:21`), or open the URL by
  hand. Editing `serve.py` requires a restart — `PAGES` is read at import
  (`SERVE.md:55-56`).

## 2. Endpoints (`serve.py:106-110`)

| route | behaviour | cite |
|---|---|---|
| `GET /healthz` | `{"ok": true}` | `serve.py:79-81`, route `:108` |
| `POST /api/state` | writes `charttools/state/state.json`, echoes `{ok, path, bytes}` (adds `received_at_utc`); 400 on bad JSON | `serve.py:62-76`, route `:107` |
| `GET /` | HTML index of `PAGES` (3 entries, `OK`/`--` per file) | `serve.py:84-100`, `PAGES` `:55-59` |
| `Mount("/", StaticFiles(directory=SCRIPTS, html=True))` | the ENTIRE `scripts/` tree is served at `/` — **URL path == on-disk path relative to `scripts/`** | `serve.py:110` |

CORS is open for `POST, GET` (`serve.py:112-118`).

## 3. The 6 section payloads

Source of truth = `SECTION_PAYLOADS` in `pages/spike_chart.html:320-327`. Disk paths are
relative to `TradingTools v2/scripts/`.

| section | disk path | URL the page fetches |
|---|---|---|
| `07-09am_open` | `sections/07-09am_open/chart/0700_chart_payload.json` | `/sections/07-09am_open/chart/0700_chart_payload.json` |
| `09-10am_open` | `charttools/sections/09-10am_open/0910_chart_payload.json` | `/charttools/sections/09-10am_open/0910_chart_payload.json` **WART** |
| `10-11am_open` | `sections/10-11am_open/chart/1010_chart_payload.json` | `/sections/10-11am_open/chart/1010_chart_payload.json` |
| `11-12am_open` | `sections/11-12am_open/chart/1110_chart_payload.json` | `/sections/11-12am_open/chart/1110_chart_payload.json` |
| `12-1pm_open` | `sections/12-1pm_open/chart/1200_chart_payload.json` | `/sections/12-1pm_open/chart/1200_chart_payload.json` |
| `1-230pm_open` | `sections/1-230pm_open/chart/1230_chart_payload.json` | `/sections/1-230pm_open/chart/1230_chart_payload.json` |

### The 09-10am wart

`sections/09-10am_open/` exists as a section folder (findings, pipelines, reports) but has
no `chart/` folder and no payload; the payload lives inside
`charttools/sections/09-10am_open/` and the page fetches `/charttools/sections/...`
(`spike_chart.html:322`, `registry.json:87-91`). The "normal" path
`/sections/09-10am_open/chart/0910_chart_payload.json` returns **404**.

Measured 2026-12-23 (server on `:8765`, `curl -o /dev/null -w "%{http_code}"`):
`/charttools/sections/09-10am_open/0910_chart_payload.json` = **200**;
`/sections/09-10am_open/chart/0910_chart_payload.json` = **404**; the other five
`/sections/<sec>/chart/<payload>.json` URLs = **200**.

Related duplicates / stubs (not bugs, do not chase):
- `charttools/sections/10-11am_open/1010_chart_payload.json` (21,228 B) is a byte-identical
  side copy of `sections/10-11am_open/chart/1010_chart_payload.json` — verified
  `sha256sum`: both `c1b66573d44a7ea20b634420a269893fdf3567a5b398f20e934138ebc4d9636c`.
  The page fetches the `/sections/` one (`spike_chart.html:323`).
- `charttools/sections/_out_of_scope/` holds 4 stub JSONs
  (`10-11am_open/11-12am_open/12-1pm_open/1-230pm_open`, ~170 B each, `buffer_min: null`) —
  metadata stubs, not payloads; ignore them when debugging 404s.

Fetch behaviour (`spike_chart.html:328-357`):
- `?section=<name>` selects the payload; no `?section` -> FIRST key of `SECTION_PAYLOADS`
  = `07-09am_open` (`spike_chart.html:329-330`).
- If `want === payload.section` (the inlined payload) no fetch happens (`:331`).
- Unknown name -> WARN `unknown ... keeping inline` (`:333-335`); `file://` -> WARN (`:336-338`);
  non-200 / bad JSON / fetch error -> WARN `unavailable ... keeping inline` (`:351-354`).
  Every failure keeps the INLINE payload (the page still renders the inlined section).

## 4. Regenerate a payload

Emitters (verified `grep -n "PAYLOAD ="`; each uses `HERE = Path(__file__).resolve().parent`
so cwd does not matter):

| section | emitter | PAYLOAD target |
|---|---|---|
| `07-09am_open` | `sections/07-09am_open/chart/build_0700_payload.py` | `HERE/"0700_chart_payload.json"` (`:45`, HERE `:34`) |
| `09-10am_open` | `charttools/sections/09-10am_open/build_0910_payload.py` | `HERE/"0910_chart_payload.json"` (`:75`, HERE `:61`) |
| `10-11am_open` | `charttools/sections/10-11am_open/build_1010_payload.py` | `HERE/"1010_chart_payload.json"` (`:80`, HERE `:64`) |
| `11-12am_open` | `sections/11-12am_open/chart/build_1110_payload.py` | `HERE/"1110_chart_payload.json"` (`:73`, HERE `:61`) |
| `12-1pm_open` | `sections/12-1pm_open/chart/build_1200_payload.py` | `HERE/"1200_chart_payload.json"` (`:62`, HERE `:50`) |
| `1-230pm_open` | `sections/1-230pm_open/chart/build_1230_payload.py` | `HERE/"1230_chart_payload.json"` (`:38`, HERE `:36`) |
| `1-230pm_open` (legacy) | `sections/1-230pm_open/chart/build_1230_chart.py` | `HERE/"1230_chart_payload.json"` (`:48`, HERE `:34`); also builds the plotly HTML into `reports/` |
| `07-09am_open` (not emitter) | `sections/07-09am_open/chart/build_section_chart.py` | legacy/library figure builder; source of `NAMED_WINDOWS`/`KIND_STYLE`, not a payload emitter (`build_0700_payload.py:13,67,294` uses it) |
| `1-230pm_open` (not emitter) | `sections/1-230pm_open/chart/build_section_chart.py` | pure chart builder that writes nothing; imported by `build_1230_chart.py:42,188` |

Run: `E:/1TradingApp/.venv/Scripts/python.exe <emitter path>` from any cwd (e.g. from
`scripts/`: `python charttools/sections/09-10am_open/build_0910_payload.py`).
Note the 10-11am emitter writes `charttools/sections/10-11am_open/1010_chart_payload.json`
while the page reads `sections/10-11am_open/chart/...` — after a regen, copy the file to
the `/sections/` path if the chart must show the new data.

Payload size gate: **WARN 250 KB / FAIL 400 KB** — constants `PAYLOAD_WARN_KB = 250.0`,
`PAYLOAD_FAIL_KB = 400.0` at `contract/payload_contract.py:24-25` (also re-declared in
`build_0910_payload.py:100-101`, `build_1230_chart.py:59-60`); enforce at
`build_1010_payload.py:484-489` / `build_0910_payload.py:714-719` etc.
Validation gate: `python charttools/tools/payload_audit.py --all` (from `scripts/`,
exists at `charttools/tools/payload_audit.py`, searches `SEARCH_ROOTS` `:24`). Measured
2026-12-23: `5/6 sections clean` — `09-10am_open` FAILs (`GOLDEN sessions want 17, got 18`,
GOLDEN at `payload_audit.py:28-32`), and `10-11am_open` is audited at its
`charttools/sections/` path.

Side data (`charttools/tools/`):
- `build_leg_events.py` -> default `charttools/state/leg_events.json`
  (`OUT` `:37`, `--out` `:80`); the 09-10am variant is produced by hand:
  `python build_leg_events.py --lo 525 --hi 615 --out state/leg_events_0910.json`
  (documented `charttools/sections/09-10am_open/README.md:53`).
- `build_band_lookup.py` -> `charttools/state/band_lookup.json`
  (`DEFAULT_OUT` `:78`); 09-10am payload reads `charttools/state/band_lookup_0910.json`
  (`build_0910_payload.py:488`).
- `gen_registry.py` exists (`charttools/tools/gen_registry.py`); `cdp_probe.py` /
  `cdp_eval.py` drive a visible Chrome (`SERVE.md:87-113`).

## 5. Tests & checks

- Charttools tests — from repo root: `cd E:/1TradingApp && .venv/Scripts/python.exe -m pytest "TradingTools v2/scripts/charttools/tests"`
  -> **58 passed** (measured 2026-12-23; `test_measure.py` 45 + `test_payload_contract.py` 13). They import
  `contract`/`payload_contract`, so charttools must be on `sys.path`; each test module inserts it itself
  (`test_measure.py:45-46`, `test_payload_contract.py:33-36`), which is why the repo-root command works.
  Same from the charttools dir: `cd "TradingTools v2/scripts/charttools" && python -m pytest tests -q`.
- Foundation tests are a separate suite (`python -m pytest "TradingTools v2/tests"`);
  the charttools gate is the command above. Running that foundation suite is what
  triggers the rewrite below.
- **Mystery diff warning:** running `TradingTools v2/tests` rewrites
  `TradingTools v2/miniend/rules/rulebook-index-v1.md` — `tests/test_rule_index_generation.py`
  re-runs `scripts/core/gen_rule_index.py` (`GEN` `:14`, `INDEX` `:15`, `subprocess.run`
  `:35-37`). Only that test does it; the charttools-only run does NOT touch it.
- Node module checks (`charttools/dev/`): `node charttools/dev/check_core.mjs` (measured:
  `OK: core (ids + sync-x) verified, 13 checks, 0 failures`), plus `check_features.mjs`,
  `check_panes.mjs`, `check_remaining.mjs`, `check_band_hover.mjs` — all 5 exist.

## 6. `sections/registry.json`

`charttools/sections/registry.json` — `"schema": "miniend.sections/1"` (`:2`): per-section
capability registry: `window_min`, `bars_per_date`, `chart.status`/`chart.source`,
`features[]` with a `port` note (how it maps into the global tool), `buffer_min`.
`inheritance_rule` (`registry.json:4`): *"The global tool is one page. A section
contributes a PAYLOAD and a FEATURE LIST, never a page."* Do not add per-section HTML.
`spike_rule_of_record` (`:5-10`) records the D15 cross-day rule (2.0) vs legacy 1.3.

Checked by `charttools/sections/check_registry.py`; run from
`TradingTools v2/scripts/charttools/sections` with `python check_registry.py` (also works via
`python charttools/sections/check_registry.py` from `scripts/`). It resolves section dirs under
`scripts/sections/*_open` (`check_registry.py:38-39,50-51`) and accepts `chart.source` relative to
either `scripts/sections/` or `scripts/` because 09-10/10-11 sources are `charttools/sections/...`
(`:122-125`). Measured 2026-12-23 exact output:
`REGISTRY OK — 6 sections, windows contiguous 07:00-14:30`.

## 7. Symptom -> cause -> fix

| symptom | cause | fix |
|---|---|---|
| payload 404 | wrong path mash: 09-10am lives at `/charttools/sections/09-10am_open/...`, the other five at `/sections/<sec>/chart/...`; or you hit an `_out_of_scope/` stub | check `SECTION_PAYLOADS` (`spike_chart.html:320-327`); ignore `charttools/sections/_out_of_scope/` |
| pytest collection/import error `No module named contract` | `TradingTools v2/scripts/charttools` not on `sys.path` when invoking tests directly (the pytest modules insert it at `test_measure.py:45-46` / `test_payload_contract.py:33-36`) | run the pytest command from repo root or charttools dir, or put charttools on `PYTHONPATH` |
| page blank / console `Cross origin requests are only supported for protocol schemes` | opened via `file://`; Chrome blocks ESM over `file://` (`serve.py:3-8`) | open `http://127.0.0.1:8765/charttools/pages/spike_chart.html` |
| banner printed but nothing listening (`Errno 10048`) | port already bound; banner prints before `uvicorn.run` binds (`serve.py:132-138`) | kill the old PID or use `--port N` on both scripts; verify `/healthz` = 200 |
| panes blank, no console errors | headless / hidden tab: rAF never runs (`SERVE.md:60-83`) | open a real visible browser window |
| WARN `keeping inline` (payload fetch failed) | fetch error / non-200 / bad JSON / `file://` / unknown section (spike_chart.html:333-354) | check URL + 200 in curl; page silently uses the inlined payload |
| templates 404 on `../templates/` | `charttools/templates/` does not exist on disk (measured 2026-12-23); `TEMPLATE_DIR = '../templates/'` at `spike_chart.html:304` resolves to `/charttools/templates/` | `templates()`/`loadTemplate` will be empty — templates are currently not shipped on disk |
| `check_registry.py` reports missing section/source | section dirs are `scripts/sections/*_open` and 09-10/10-11 sources use `charttools/sections/...` | checker resolves `SECTIONS` and tries both roots (`check_registry.py:38-39,122-125`); expect `REGISTRY OK` |
| `git status` shows a diff on `miniend/rules/rulebook-index-v1.md` after pytest | `tests/test_rule_index_generation.py` reran `scripts/core/gen_rule_index.py` (`:14-15,:35-37`) | expected side effect of the full `TradingTools v2/tests` run |
