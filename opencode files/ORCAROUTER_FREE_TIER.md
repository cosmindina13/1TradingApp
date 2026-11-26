# OrcaRouter free tier — KNOWN LIMITS

**Status:** living log, measured 2026-11-22 23:00–23:55 UTC. Sits beside
[`KNOWN_ISSUES.md`](./KNOWN_ISSUES.md) and [`MODEL_LIMITS.md`](./MODEL_LIMITS.md) for the
same reason: these are provider-side ceilings that look like bugs when you hit them mid-task.

**Method:** direct HTTP probes against `https://api.orcarouter.ai/v1` with the workspace key,
response headers captured, plus the authenticated console read through Playwriter.
Everything in §8 is a transcription of a real response. Anything not in §8 is marked.

---

## 0 · Rules of thumb

1. **Branch on `error.metadata.reason`, never on the message text** (it is localized and
   carries no numbers) and never on `Retry-After` alone.
2. **Never exponential-backoff a free rejection.** A free window refills *completely at its
   boundary* — wait exactly `retry_after_seconds` and retry once.
3. **Free traffic sends no `X-RateLimit-*` headers.** There is no read path for "how much is
   left". Build for the rejection; do not try to poll your quota.
4. **`/api/free-package/public` is a rate card, not your account** (§4). It cannot tell you
   your tier or your remaining requests.
5. **Free ids never rescue a failure and never fall back to paid** (§6). A saturated free
   model fails; the paid base model is the escape hatch.

---

## 1 · What a `-free` id is

Ordinary catalog models priced at `$0` — same weights and capabilities as the paid model they
shadow. **Calling one never touches the wallet.** You pay in *volume* instead: rate limits,
and on the lowest tier a per-request prompt cap.

The free lineup **rotates**. This file deliberately does not pin ids; read
`GET /api/free-package/public` at the time you need it.

---

## 2 · The four caps

| cap | how it is counted | surfaced as |
|---|---|---|
| **requests/minute** | fixed minute bucket | `429` `err_free_rate` + `retry_after_seconds` |
| **requests/day** | day bucket, **rolls at 00:00 UTC** | `429` `err_free_rate` + `retry_after_seconds` |
| **upstream saturation** | not your window; the free channel is out of capacity | `429` `err_free_rate`, **no** `retry_after_seconds` |
| **per-request prompt cap** | low tier only; **number is not published** | `400` `err_free_prompt_cap`, `retryable: false` |
| **workspace gate** | owner has no aged GitHub account *and* has not paid enough to be exempt | `429` `err_free_access_denied`, `retryable: false` |

The prompt cap is the one that fools people: a script that works on short prompts and fails on
long ones, with no time pattern, hit this — not a rate limit. **It comes back as `400`, not
`429`, and retrying it unchanged fails forever.**

---

## 3 · The tier ladder — "where are my 800 requests?"

Straight from the docs:

> *"each row gives the **lifetime spend** that unlocks it (`min_paid_usd`) and its `rpm` / `rpd`…
> **Tiered by what you have paid, ever.** … **this is lifetime spend, not a subscription, so a
> single top-up keeps you there.**"*

| model family | lifetime paid | rpm | rpd |
|---|---|---|---|
| **free tier (all `-free` ids)** | `$0` | 10 | **50** |
| | `≥ $20` | 20 | **800** |
| **`tencent/hy4-preview-free`** | `$0` | 50 | 250 |
| | `≥ $20` | 100 | **4,000** |

**Consequences that are easy to get wrong:**

- The threshold reads **lifetime paid**, so **wallet balance is irrelevant**. Spending your
  balance down from $20 to $18 does **not** demote you.
- Therefore "you are $1.40 short of $20" is a **wrong** diagnosis. Do not repeat it.
- The 800 is **requests/day**, not a one-off grant, and not a total.

---

## 4 · `/api/free-package/public` is a RATE CARD, not your account state

```json
{"data":{"active":true,"name":"","claim_end":0,
  "models":[{"free_alias":"deepseek/deepseek-v4.1-flash-free",
             "initial_calls":0,"daily_limit":0,"minute_limit":0,"is_free_tier":true}, …],
  "free_tier":{"tiers":[{"min_paid_usd":0,"rpm":10,"rpd":50},
                        {"min_paid_usd":20,"rpm":20,"rpd":800}]}}}
```

Why it **cannot** answer "which tier am I on":

- **Every per-model budget field is `0`** across all five ids. If that were account state the
  workspace would have zero allowance — contradicted by 1,045 requests in the console.
- The endpoint is named `public`, and it returns the same payload for the `www` and `api`
  hosts. The account-scoped sibling `GET /api/free-package` (no `/public`) rejects an API key
  with `"Unauthorized, invalid access token"` — it wants a **console session cookie**, not the
  workspace key.
- The docs describe it as a published table that is *"tuned live"*.

**So:** use it to learn the ladder's numbers. Never to infer your own tier, usage, or headroom.

---

## 5 · Rejection taxonomy

| HTTP | `metadata.reason` | meaning | action |
|---|---|---|---|
| 429 | `err_free_rate` **with** `retry_after_seconds` | a rate window is full; value = seconds to next minute or to 00:00 UTC | wait exactly that long, retry once |
| 429 | `err_free_rate` **without** `retry_after_seconds` | free capacity saturated upstream | short pause, or use the paid base model |
| 400 | `err_free_prompt_cap` (`retryable:false`) | prompt too long for this tier | shorten the prompt; retrying identical always fails |
| 429 | `err_free_access_denied` (`retryable:false`) | workspace owner has no aged GitHub link and has not paid enough to be exempt | link an aged GitHub account, or add credits |

### UNDOCUMENTED — `402 err_free_used`  [OPEN]

Measured 2026-11-22 23:40 UTC on the **`orcarouter/free` router**:

```
HTTP 402  your orcarouter/free allowance is used up — top up your balance and call a
specific model with wallet billing to keep going … err_free_used
```

This code is **not in the documented rejection table**. It does not say *which* allowance, nor
when it refills, and it arrived while the workspace's lifetime spend was already ≥ $20 — which
by §3 should have been the 800 rung. Treat as unresolved (§9).

---

## 6 · Behavioural rules that bite

- **Free never falls back to paid.** A saturated free model is not rolled over; an
  `extra_body.models` chain will not rescue it.
- **A free id cannot be a fallback target.** It works as the *primary*, but a `-free` entry
  lower down a fallback chain is **silently dropped** — the request proceeds on the remaining
  paid entries and nothing in the response says so.
- **Free limits are independent of paid traffic.** Exhausting the free daily budget does not
  affect paid calls to the same model.
- **`orcarouter/free` is a router, not a slug.** It scores request difficulty and picks among
  the free pool; the same free limits apply, and it never escapes to paid. Like every router
  alias it authorizes **as a unit** — if the key has a model allow-list, add
  `orcarouter/free` itself; whitelisting the pool members does not unlock it.

---

## 7 · Session affinity and prompt cache (measured)

Three identical requests, 642 prompt tokens, model `orcarouter/auto`:

```
run 1  resolved=deepseek/deepseek-v4.1-flash  by=balanced       pin=prefix-fingerprint  cached=0
run 2  resolved=deepseek/deepseek-v4.1-flash  by=balanced       pin=orca-session        cached=640/642
run 3  resolved=deepseek/deepseek-v4.1-flash  by=session_sticky pin=orca-session        cached=640/642
```

- The cache is **provider-side and per model**. OrcaRouter passes directives through and runs
  no cache of its own. **Switching models cold-starts the prefix.**
- Affinity needs no header: OrcaRouter falls back to `prompt_cache_key`, `conversation.id`,
  Anthropic `metadata.user_id`, then a **prefix fingerprint** of the conversation head.
- Send `X-OrcaRouter-Session-Id: <stable string>` to force it. You then get model stickiness,
  cache stickiness, and *deliberate* escalation when a conversation gets harder.
- **The pin drops when the head changes between turns** — a timestamp, today's date, or a
  per-request id written into the system prompt is the usual culprit. Hermes' `--pass-session-id`
  does exactly this; if `cached_tokens` stays 0 across turns, check that first.

---

## 8 · Measured evidence log

| when (UTC) | what | result |
|---|---|---|
| 2026-11-22 23:02 | four free slugs, one minute | `429 err_free_rate` ×4 (**deepseek-v4.1-flash-free** ×4 tries, `glm-5.3-flash-free`, `v4-flash-free`, `hy3-free`) — fail **as a group**, not per-slug |
| 23:02 | `tencent/hy4-preview-free` | `200` — exempt from that pool |
| 23:02 | `deepseek-v4.1-flash-1017` (paid) | `200 PROBE_OK` in ~1 s |
| 23:02 | free-slug 429 body | `retry_after_seconds: 2773` (≈46 min), `reason: err_free_rate` |
| 23:16 | catalog, free cards | `FREE rate-limited · model usage at $0`; paid cards carry **`Peak ×2`** (01:00–04:00 and 06:00–10:00 UTC, weekdays) |
| 23:40 | `hermes chat -m orca-free` | **`402 err_free_used`** (§5) |
| 23:40 | `hermes chat -m orca-auto` | `200` — `AUTO_ALIAS_OK` |
| 23:47 | console billing | balance `$18.60`; used this month `$1.40`; `1,045 requests / 7 days`; rows `$20.00 Paid` and `$20.00 Failed`; `No payment method` |
| 23:52 | quota-counter test | **cancelled by user** before it issued a single request (would have spent the allowance to measure it) |

**hy4-preview quirk:** it spends its `max_tokens` on `reasoning_content` first. With
`max_tokens: 16` it returns `finish_reason: length` and **empty content** — looks broken, isn't.
Use `max_tokens ≥ 1024`.

---

## 9 · OPEN — do not assume

1. **Which rung this workspace is actually on.** Unproven. The only instrument is empirical
   (count calls after the 00:00 UTC roll until rejection); that test was cancelled.
2. **Why `402 err_free_used` fires** when lifetime spend is already ≥ $20. Undocumented state.
3. **The failed `$20.00` transaction** on the billing page — does a failed top-up count toward
   `min_paid_usd`? Does it block the tier?
4. **Whether the GitHub-link gate** (`err_free_access_denied`) is in play independently of payment.

Resolving #1 costs one night's free allowance. Cheaper: ask support to read the workspace's
tier, or watch whether free traffic starts failing at ~50 calls in a day.

---

## 10 · Hermes wiring

Aliases live under **`model.aliases`** in `config.yaml` — **not** `model_aliases:` (that key
parses as an empty dict and silently does nothing):

```yaml
model:
  aliases:
    orca-auto: orcarouter/orcarouter/auto     # paid, adaptive router (doubled prefix is correct)
    orca-free: orcarouter/orcarouter/free     # free tier, difficulty-scores across the pool
```

`orcarouter/auto` resolves to 6 models: **Mundane** → `z-ai/glm-5.3-flash`,
`deepseek-v4.1-flash`; **Hard** → `kimi/kimi-k3`, `anthropic/claude-opus-5.5`,
`openai/gpt-6.1-sol`. A misclassified "hard" turn bills opus prices, and *"Adaptive" behaves
like Balanced during its warm-up*. Restrict the pattern and set `default_model` in
console → **Routing** before trusting it with anything expensive.

---

## 11 · Hard rule — data retention

Free-tier traffic is logged/trained upstream. **No positions, account data, or proprietary
trading logic through `-free` ids or `orcarouter/free`.** Cheap bulk work only.

---

*Living log — add a row to §8 when a new rejection or tier behaviour is measured.*
