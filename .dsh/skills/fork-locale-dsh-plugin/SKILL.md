---
name: "fork-locale-dsh-plugin"
description: "Fork a third-party DSH plugin to translate its model-facing strings into English and keep the change through npm/pnpm updates, without breaking its plugin id, tags or bundled data."
---

# Fork-locale-dsh-plugin — make a third-party DSH plugin speak English without losing it on update

A DSH plugin (dsh-emoji, dsh-meme, …) hardcodes Chinese in model-facing strings, so the
model starts replying in Chinese to an English user. Translating it in place is a trap:
`dsh plugin` runs pnpm, which re-materialises `node_modules` from the registry. Fork instead.

## When to Use
- A plugin's *UI* is English but the model answers in another language, or meme/emoji/tag
  values come back Chinese.
- You want to change a plugin's JS or bundled data and have it survive updates.

## First: split the problem into three buckets (do not translate blindly)
1. **Model-facing prompt + search index** — system-prompt contributions, tool schemas,
   mood/tag dictionaries, keyword/alias arrays. This is what changes the model's language.
2. **Web UI copy** — client bundle literals. Cosmetic; invisible to the model.
3. **Bundled data** — e.g. `<pkg>/memes/<pack>/index.db` (SQLite `caption`/`keywords`).
   Even with (1) and (2) done, the model copies Chinese captions into reply markers.

## Procedure
1. **Stage a copy, never edit `node_modules`:**
   `dsh plugin --profile <p> why <pkg>` → `npm pack`/`npm view` → extract to `<tmp>/work/<pkg>-staging`.
2. **Patch model-facing strings first.** Keep package `name` and plugin `id` (e.g. `dsh-expression`)
   so the fork *replaces* the stock row instead of mounting twice.
3. **Sweep the UI copy** with a scripted old→new table; re-run until `node --check` is clean and
   only comments hold non-ASCII.
4. **Never translate a locale-neutral field that feeds a search index** (e.g. `labels.zh` is
   indexed alongside `labels.en`; translating it double-scores hits). Delete or leave it.
5. **Translate bundled SQLite packs in place in the copy:** update `caption`/`keywords` only.
   `tag`, `path`, `file_name` are protocol — directories and mood buckets depend on them.
6. **Install as a fork:**
   - copy staging → `~/.dsh/plugins/<pkg>-en/`
   - rewrite its `cordis.patch.yml` (same id/name) and add `"private": true` to `package.json`
   - in `~/.dsh/profiles/<p>/package.json` set `"<pkg>": "file:../../plugins/<pkg>-en"`
7. **Install and verify.**

## Pitfalls
- **`file:` paths resolve against the pnpm *workspace root*, not the profile dir.** Profiles are
  pnpm workspace members of `~/.dsh`, so from `~/.dsh/profiles/<p>` the correct path is
  `file:../../plugins/<x>` — `../plugins/...` silently becomes `~/.dsh/profiles/plugins/<x>` and
  fails `ERR_PNPM_LINKED_PKG_DIR_NOT_FOUND`.
- `dsh plugin --profile <p> install` can exit 1 with `ERR_PNPM_IGNORED_BUILDS` (onnxruntime,
  protobufjs) while the install actually succeeded. Check `node_modules/<pkg>` before reacting.
- The `desktop` profile is owned by the Electron app: `dsh --profile desktop --dump-config` refuses
  ("managed exclusively by the Electron application"). To test composition safely, copy the profile
  (patch + package.json + vendor) to a throwaway name, `dsh plugin --profile <copy> install`,
  `dsh --profile <copy> --dump-config`, then delete the copy.
- A malformed profile patch breaks *every* new session. Back up `cordis.patch.yml` first and
  validate YAML parses, with `!!js` tags tolerated (`TAG_RESOLVE_FAILED` warnings are normal).
- The preset persona row's `suffix:` must sit at the SAME indent as `prefix:` (10 spaces under
  `config:`). Inserting it inside the `|-` block silently appends it to the prefix — harmless but
  not what you asked for.
- A hand-rolled asar reader that trusts header ints drifts: `app.asar` stores
  `{pickle:4, headerSize:4, stringSize:4, jsonLen:4}`; `jsonLen` can differ from `headerSize-4`.
  Don't compute data offsets from it — use absolute entry offsets from a freshly parsed header.

## Verification
- `node --check` on every edited `.js`; `python -c` for `.db` rows (`caption`/`keywords` free of CJK,
  `tag`s unchanged).
- Through the *linked* path, not staging: read `profiles/<p>/node_modules/<pkg>/...` and assert the
  English markers exist.
- Composition test: `dsh --profile <copy> --dump-config` must show no "skipping profile bundle",
  no "Cannot find package", and the plugin rows present.
- Restart the app; the running process keeps the old modules in memory.
