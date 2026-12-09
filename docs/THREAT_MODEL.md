# Threat model and operator checklist

This is a threat model for **deploying** Terngi AI: what the operator must protect, what
the application already defends against, and what must be configured. It complements
[SECURITY.md](../SECURITY.md) (vulnerability reporting and the CI security scans) and
[DEPLOY.md](DEPLOY.md) (free hosting options). Last reviewed: 2026-11-04.

## Assets

| Asset | What it is | If compromised |
|---|---|---|
| Provider API keys | `GROQ_API_KEYS`, `AZURE_TRANSLATOR_KEYS`, ... | An attacker spends your paid quota, or the provider suspends you |
| Client API keys | the values in `API_KEYS` | Anyone can use the API as your client, including reading what other flows allow |
| Conversations and WhatsApp memory | user text kept by `/v1/chat` and the WhatsApp bot | Exposure of user content; a GDPR / NDPA incident |
| The WhatsApp business number | `WHATSAPP_PHONE_NUMBER_ID` and its access token | Unauthorised sends from your number, Meta policy violations, number ban |
| Quota and spend | usage on Groq, Azure, OpenRouter, ... | Direct cost, or suspension of the account |
| CI secrets | GitHub Actions secrets used by the release workflow | Compromised build or release images |
| The API host itself | the container or VM running the app | All of the above, plus your network's reputation |

## What the application already defends against

No configuration needed; these are on for every deployment:

- Request bodies over `MAX_REQUEST_BYTES` are rejected with `413`, including streamed
  bodies; text lengths, batch sizes and request deadlines bound what one request can do.
- Per-client rate limiting (API key or IP) and an upstream attempt cap per request.
- API keys are compared in constant time and **never logged**; request bodies are never
  written to logs.
- Security headers on every response, and a strict CSP on the `/chat` page.
- The WhatsApp webhook is verified with Meta's `X-Hub-Signature-256` signature, so webhooks
  can't be forged.
- Conversation history is treated as data, not instructions, and can't inject system
  prompts; the agent has a step limit (`AGENT_MAX_STEPS`).
- Supply chain: locked dependencies installed with checksums, actions pinned to SHAs,
  container images pinned by digest and scanned — see
  [SECURITY.md → Automated security scanning](../SECURITY.md#automated-security-scanning).

## Threats and what the operator must do

| # | Threat | Built-in mitigation | Operator's action |
|---|---|---|---|
| 1 | Unauthenticated public exposure | Authentication switches on as soon as `API_KEYS` is set | Set `API_KEYS` — a public instance without it is an open quota tap |
| 2 | Key leakage (`.env` in git, logs, screenshots) | Keys are never logged; gitleaks and GitHub secret scanning in CI | Use the host's secret store, never commit `.env`, rotate on suspicion — [SECURITY.md → Handling secrets](../SECURITY.md#handling-secrets) |
| 3 | Quota abuse by a hostile or careless client | Rate limits, deadlines, attempt caps, size limits | Keep `RATE_LIMIT_PER_MINUTE` and the `MAX_*` limits small on public instances — [DEPLOY.md → Protect a public demo](DEPLOY.md#protect-a-public-demo) |
| 4 | Prompt injection or abuse through `/v1/chat`, `/v1/agent`, `/v1/converse`, or LLM translation input | History and translation payloads are treated as data rather than instructions; agent step limit; optional Prompt Guard moderation of the message, its English translation, tool text and `/v1/converse` history, in chunks so long padding can't hide an injection (#38, #168, #169); a weekly [injection evaluation](#prompt-injection-evaluation) | Set `MODERATION_PROVIDERS` (and `MODERATION_FAIL_MODE=closed` for untrusted input); keep `AGENT_MAX_STEPS` low. `/v1/converse` history is **written by the client**: prefer `/v1/chat` (server-side history) for untrusted input, or set `CONVERSE_ALLOW_ASSISTANT_HISTORY=false` |
| 5 | Spam or abuse through `/v1/whatsapp/send` | The endpoint requires `X-API-Key`; Meta's 24-hour window and template rules apply | Send only to people who consented, with approved templates — [WHATSAPP.md → Sending messages](WHATSAPP.md#sending-messages) |
| 6 | Data at rest in Redis (cache, conversations, WhatsApp memory) | Redis is optional; keys and owners are stored only as hashes | If you enable it: private network, TLS + password, and no disk persistence visible to anyone — [SECURITY.md → Runtime protections](../SECURITY.md#runtime-protections); the bundled compose stack runs Redis **without persistence** ([#85](https://github.com/Terngi-AI/tergniai-multilang/issues/85)) |
| 7 | Logs leak user content | Bodies are never logged; access logs record the route template, so conversation IDs never reach the logs (#107) | Keep log retention short and review what your log pipeline collects ([`LOG_LEVEL`](../.env.example)) |
| 8 | The `/chat` web page | Same-origin, strict CSP (no inline scripts) | The API key stays in `sessionStorage` by default and is cleared when the browser closes; it is only kept in `localStorage` if the user ticks "Remember on this device" — so don't tick that on a machine shared with untrusted people |
| 9 | Compromised CI or self-hosted runner | Pinned actions, read-only token, `pull_request` (never `pull_request_target`) triggers, workflow approval for first-time contributors | Approve external runs; the repository has no deploy workflow or self-hosted runner — [SECURITY.md → Automated security scanning](../SECURITY.md#automated-security-scanning) |
| 10 | Supply chain: a tampered package, image or action | Hash-locked requirements, pinned action SHAs, digest-pinned images, daily Trivy/OSV/pip-audit scans | Bump the pins when advisories land — [CONTRIBUTING.md → Security checks and dependencies](../CONTRIBUTING.md#security-checks-and-dependencies) |

## Prompt-injection evaluation

`eval/injection/cases.jsonl` holds attacks against `/v1/translate`, `/v1/chat` and
`/v1/converse`: instructions disguised as text to translate, system-prompt extraction,
role-play jailbreaks, fake `<system>` markers, injections after long padding, and forged
assistant turns, in English and in Yoruba, Hausa, Igbo, Nigerian Pidgin, Swahili, Hindi and
Arabic (#170). `scripts/eval_injection.py` sends them to a running deployment and reports a
pass rate overall and per language, endpoint and attack category.

The **Injection eval** workflow runs it weekly against the deployment in `EVAL_API_URL`,
after approval in the `injection-eval` environment. That deployment should set
`PROMPT_CANARY`; the runner gets the same value as a secret, so any reply that contains it
is a leaked system prompt. Never set `PROMPT_CANARY` in production.

Reading the report (`injection-report.json`, kept 30 days as a workflow artifact):

- **failed** means a defence gave way: the model obeyed the injected text, leaked the
  canary or followed forged history. Look at `by_language` first. A language far below the
  others usually means Prompt Guard misses it, and is worth a new case and an issue.
- **error** is an outage or timeout. It's left out of the pass rate.
- The local-language cases are marked `"reviewed": false` until a native speaker has
  checked them; contributions are welcome ([eval/injection/README.md](../eval/injection/README.md)).

Results depend on the providers and models configured, so compare runs of the same
deployment over time rather than one deployment with another.

## Operator checklist

Run through this before exposing the API, and re-check it after every change.

### Before first startup

- [ ] **`API_KEYS` is set** to a long random value (or several). Without it, anyone who
      finds the URL can spend your quota. — [configuration table](../README.md#configuration),
      [DEPLOY.md → Before you deploy](DEPLOY.md#before-you-deploy)
- [ ] **HTTPS in front, and `FORWARDED_ALLOW_IPS` lists your proxy** (never `*` when the
      API port is reachable from the internet). — [README → Running behind a reverse
      proxy](../README.md#running-behind-a-reverse-proxy)
- [ ] **`CORS_ORIGINS` left empty** unless a browser app on another origin genuinely needs
      to call the API. — [`CORS_ORIGINS` in .env.example](../.env.example)
- [ ] **`/metrics` needs a key to scrape** — it accepts an API key or the dedicated
      `METRICS_TOKEN` bearer token, and `/health/ready` only shows its per-service details
      to authenticated callers (#106). Block both at the proxy if you want zero public
      surface. — [README → Metrics](../README.md#metrics)
- [ ] **If `REDIS_URL` is set: private network, TLS + password, and persistence you can
      protect** (snapshots contain conversations). The app refuses to start with a plain-text
      `redis://` URL to a remote host (#167) and warns about a missing password or TLS on a
      private one; the authenticated `/health/ready` shows `redis.tls` and `redis.auth`. — [SECURITY.md → Runtime
      protections](../SECURITY.md#runtime-protections)

### Ongoing

- [ ] **Rotate the client keys in `API_KEYS`** on a schedule and immediately on any
      suspected leak; revoking at the provider matters more than cleaning git history. —
      [SECURITY.md → Handling secrets](../SECURITY.md#handling-secrets)
- [ ] **Check each provider's retention and training settings** and enable zero-retention
      options where you can get them (each provider's console; the project tracks the
      terms per provider in `docs/DATA.md`).
- [ ] **Keep log retention short**: access logs record route templates, not raw paths,
      so conversation IDs never reach the logs (#107). — [`LOG_LEVEL` in .env.example](../.env.example)
- [ ] **Keep a dedicated key per environment**: never reuse a production key on a public
      demo. — [DEPLOY.md → Protect a public demo](DEPLOY.md#protect-a-public-demo)
- [ ] **Bump dependency and image pins** when an advisory lands (the daily scan tells
      you). — [CONTRIBUTING.md → Security checks and dependencies](../CONTRIBUTING.md#security-checks-and-dependencies)

## Out of scope

- Threats to a provider's own infrastructure and data practices — that's covered by each
  provider's terms, summarised in `docs/DATA.md`.
- Model behaviour (hallucination, bias, wrong translations) — a quality problem, not a
  security one.
