# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Security
- **The translation cache no longer stores personal data** (#204). With `PII_MASKING=true` it holds the masked texts (`Call me on [[P1]]`) and puts each request's own values back on a hit, so two people sending the same sentence with different phone numbers share one entry and neither number is stored. With masking off, texts containing e-mail addresses, phone numbers, URLs or ID numbers aren't cached; `CACHE_PII=true` (new) caches them as before. Texts without personal data are cached exactly as before.
- **Providers' error bodies never reach the logs, even at `LOG_LEVEL=DEBUG`** (#205). They can quote the user's text. DEBUG now logs the body's size and type; every level keeps the provider's error code, which now includes Azure's numeric codes such as `400036`.

## [1.4.0] - 2026-12-09

### Added
- **N-ATLaS as a native chat provider** (#22, #135). `natlas` is a built-in provider for NCAIR and Awarri's Hausa, Igbo, Yoruba and English model, served by you (vLLM, TGI or an endpoint) at `NATLAS_BASE_URL`. With `NATIVE_CHAT_PROVIDERS=natlas`, `/v1/converse` asks it directly for a conversation between the languages it lists and returns its reply as written, with no translation to English and back. It runs after the same moderation and under the same honesty rules, client-history note and PII masking as the usual flow; if it fails, the usual flow runs. Off unless set. See [docs/NATLAS.md](docs/NATLAS.md) for the model's licence terms.

### Changed
- **One shared HTTP connection pool** (#45, #127): Azure Translator, the language-model providers (including moderation), Aletheia and WhatsApp now reuse a single `httpx` client, opened at startup and closed at shutdown, instead of opening a new client for each request. Connections are kept alive between calls (at most 100, 20 idle), which cuts latency under load.

### Security
- `filelock` (a development dependency) updated to 4.4.1 for 30 published vulnerabilities in 4.2.4 (#215). The running service never used it.

## [1.3.0] - 2026-12-04

### Added
- **51 experimental languages, 160 in all**: with `ALETHEIA_URL` pointing at Aletheia AI's `gemma-3-270m-translate-best` (270M parameters, runs on a CPU with llama.cpp), `/v1/translate` and `/v1/translate/batch` translate into Tiv, Efik, Edo, Urhobo, Ibibio, Esan, Isoko, Okpe, Krio, Kikuyu and 41 more. English goes straight to the model; other languages go through English first. They're translation targets only (not sources, chat or WhatsApp), every result carries `"experimental": true` and `"attribution": "Translation models by Aletheia AI"` as the model's licence requires, and the number and link checks still apply. `GET /v1/languages` lists them, with their codes under `experimental`. `ALETHEIA_LANGUAGES` limits them. See `docs/ALETHEIA.md`.
- **Formality and notes for translations** (#146): `/v1/translate` and `/v1/translate/batch` accept optional `formality` (`"formal"` or `"informal"`) and `notes` (a hint of at most 200 characters, such as "hospital letter to a patient"). Language models get them in the prompt, `notes` as context only and moderated when moderation is on; Azure ignores them. Both are part of the cache key, and the agent's `translate` tool can set `formality`. Requests without them behave as before.
- **Long chats remember their beginning** (#147): with `CONVERSATION_SUMMARY=true`, turns dropped by `CONVERSATION_MAX_CHARS` or `CONVERSATION_MAX_MESSAGES` are folded into a short summary (at most `CONVERSATION_SUMMARY_MAX_CHARS`, default 1000) that the assistant sees as "Earlier in this conversation", for `/v1/chat` and the WhatsApp bot. The summary is updated as more turns are dropped, stored with the conversation (deleted with it) and labelled as written by the assistant in the export's `summary` field, never mixed into the user's messages. If the summary call fails the chat carries on as before. Off by default.

### Changed
- **The issue-assignment check runs on `pull_request`** (#198), never `pull_request_target`, which GitHub now blocks on public repositories by default. A fork's PR gets a read-only token; the explanation goes to the run summary instead of a comment.
- Docker base image `python:3.12-slim` updated to the latest patch (#192).

## [1.2.0] - 2026-12-01

### Added
- **Honesty rules for the assistant** (#145): every chat, agent and `/v1/converse` prompt now tells the model to say when it doesn't know, never to invent facts, sources, phone numbers, prices or opening hours, to give only general information on health, legal and money questions (no diagnoses or doses) and point to a qualified person, and in an emergency to first send people to `EMERGENCY_ADVICE` (new setting; name your local number). `eval/honesty/cases.jsonl` (26 cases) checks this against a real model in the weekly evaluation. See "What the assistant will and won't do" in `docs/AGENT.md`.
- **Output checks on LLM translations** (#144): numbers must not change ("2 tablets" can't become "3"; separators and other digit scripts are understood, and numbers written as words are allowed), links and e-mail addresses must survive, and added "Here is the translation:" or notes are rejected, as are translations far longer or shorter than the source. A failure moves to the next model or provider and is counted in `terngi_translation_check_failures_total`. If nothing passes, the best result is returned with `"verified": false` (new field on `/v1/translate` and `/v1/translate/batch`) and isn't cached. `TRANSLATION_CHECKS=false` turns the checks off.
- **Native-speaker evaluation set** (part of #14): 80 English sentences in 10 everyday
  domains (`data/terngi-eval`), a place for reviewed references in Yoruba, Hausa, Igbo,
  Nigerian Pidgin and Fula, and references collected ahead of provider support for Tiv,
  Efik, Kanuri and Ibibio. `scripts/eval_translation.py` scores the API with chrF++ in both
  directions, per language and domain (matching sacrebleu, with no new dependency), and the
  manual **Translation eval** workflow runs it. References are welcome from native speakers.
- **13 more languages of India, Pakistan and the Maldives**, translated by Azure: Sindhi,
  Kashmiri, Odia, Assamese, Maithili, Bhojpuri, Konkani, Dogri, Manipuri, Sanskrit, Bodo,
  Santali and Dhivehi. Terngi AI now supports 109 languages, including all 22 official
  languages of India.
- **Optional PII masking** (#142): with `PII_MASKING=true`, e-mail addresses, URLs, phone
  numbers and long ID numbers are replaced with placeholders (`[[P1]]`, `[[P2]]`…) before
  text reaches a translation, detection or `/v1/converse` chat provider, and restored in the
  reply. A provider that drops a placeholder counts as failed and the next one is tried.
  Off by default. See "If your deployment handles sensitive data" in `docs/DATA.md`.
- **`FEEDBACK_RETENTION_DAYS`** (#141): feedback records older than this are deleted the next
  time a record is stored and are never exported. Default 0 (no time limit).

### Security
- **Removed the staging deploy workflow** (`deploy_ai.yaml`). It deployed one particular server from a self-hosted runner, which doesn't belong in the open-source repository. Deploy your own instance from your own pipeline; see `docs/DEPLOY.md`.
- **Refuse to start with a plain-text remote Redis** (#167). A `REDIS_URL` using `redis://` to a remote host would send conversations, WhatsApp memory, feedback and the Redis password across the network unencrypted, so the app now refuses to start. Use `rediss://`, or set `ALLOW_INSECURE_REDIS=true` only on a private network you control. A container or private-network host (a name without dots such as the bundled compose stack's `redis`, `*.internal`, or a private IP) still starts, with a warning if it has no TLS or no password. The authenticated `/health/ready` reports `redis.network`, `redis.tls` and `redis.auth`, never the URL. **Upgrading:** check your `REDIS_URL` before deploying.
- **Dependency review on pull requests**: a PR that adds a package with a malware or
  vulnerability advisory (GitHub Advisory Database) fails. Dependabot proposes updates for
  the pinned GitHub Actions and patch updates of the `python:3.12-slim` base image.
  `SECURITY.md` lists the checks every contribution goes through.
- **Moderation reads the whole message and its English translation** (#168): texts longer
  than Prompt Guard's 512 tokens are classified in overlapping chunks
  (`MODERATION_CHUNK_CHARS`, at most `MODERATION_MAX_CHUNKS` per check), so an injection after
  long padding is no longer skipped. A non-English message's English translation is
  classified too, since Prompt Guard is weaker on many local languages.
- **`/v1/converse` is moderated and treats its history as untrusted** (#169): the message,
  its translation and the client-supplied `memory_context` are classified when moderation
  is on; the model is told client history may not be genuine; and
  `CONVERSE_ALLOW_ASSISTANT_HISTORY=false` rejects client-written assistant turns.
- **Prompt-injection regression set** (#170): 43 attacks in 8 languages
  (`eval/injection/cases.jsonl`), a runner (`scripts/eval_injection.py`) and a weekly,
  approval-gated workflow. `PROMPT_CANARY` plants a secret in the system prompts of an
  evaluation deployment so prompt leaks are detectable.
- **Feedback is redacted before it is stored** (#141): e-mail addresses, URLs, phone numbers
  and long ID numbers in `source_text`, `translated_text` and `correction` become `[EMAIL]`,
  `[URL]`, `[PHONE]` and `[ID]`, so raw personal data never reaches the JSONL file or Redis.
  The patterns moved to `services/pii.py`, shared with `scripts/redact_pii.py`. Records
  stored before this change are not rewritten; run `scripts/redact_pii.py` over existing
  feedback if you need them cleaned.

## [1.1.0] - 2026-11-17

### Changed
- **Python 3.11 or newer is now required.** Python 3.10 reaches end of life in October 2026,
  and the fixes for six `filelock` advisories (GHSA-v4x8-3wr5-3wq8 and others, a
  development-only dependency) need Python 3.11+. CI tests Python 3.11–3.13. The Python
  client in `clients/python` still supports 3.10.

### Security
- **Feedback limits per key** (#140): each API key may store `FEEDBACK_PER_KEY_PER_DAY`
  feedback records per UTC day (default 200; `429` with `Retry-After` beyond that), and the
  same rating of the same translation sent again on the same day is ignored
  (`{"status": "duplicate"}`). One key can no longer fill the shared store or flood the
  evaluation set. Records sent with a key carry a `submitter` label, a keyed one-way hash
  made only for feedback, so junk can be filtered out later.
- `filelock` upgraded to 4.2.4 (GHSA-2g95-wg33-c5x2, GHSA-567q-5qvw-pf92,
  GHSA-9vhv-jxww-xfm5, GHSA-crv4-6mhj-j5jh, GHSA-jqc4-5cvw-7w85, GHSA-v4x8-3wr5-3wq8).

### Added
- **Release images** (#16): pushing a `v*` tag builds `linux/amd64` and `linux/arm64`
  images on GHCR (`ghcr.io/terngi-ai/tergniai-multilang`) and creates a GitHub Release
  with notes from `CHANGELOG.md`.
- **WhatsApp bot** (`/v1/whatsapp/webhook`): people message your WhatsApp number in any
  supported language and get answers in that language from the agent, with memory (in
  memory or Redis). Commands: `LANGUAGE`, `RESET`, `HELP`. Webhooks are verified by Meta's
  signature, repeated deliveries are answered once, phone numbers are stored as hashes.
  `WHATSAPP_CONTEXT` gives the bot facts to answer from. See `docs/WHATSAPP.md`
- `POST /v1/whatsapp/send`: send text (optionally translated) or an approved template
- The agent accepts an optional `context` with facts from the operator

### Security
- `certifi` upgraded to 2026.10.19 (PYSEC-2026-4320).
- **Security workflow** on every PR and daily: ClamAV malware scan, Semgrep static analysis,
  pip-audit + OSV-Scanner dependency audits, Trivy image/Dockerfile scan, and an OWASP ZAP attack
  simulation against the running API. OpenSSF Scorecard runs weekly.
- Fixed a rate-limit bypass: made-up `X-API-Key` values each got their own limit (and memory).
  Only valid keys now count as a separate client, and idle clients are forgotten.
- Request bodies over `MAX_REQUEST_BYTES` (1 MiB) are rejected with `413`, including streamed ones.
- Security headers (CSP, `X-Frame-Options`, `nosniff`, `Referrer-Policy`, HSTS over HTTPS).
- All GitHub Actions pinned to commit SHAs, checkout no longer keeps the token, scanner versions pinned.
- Hash-locked dependencies (`requirements.lock`, `requirements-dev.lock`) installed with
  `--require-hashes`. This also upgrades indirect dependencies with known vulnerabilities
  (anyio 4.15.1, idna 3.20, pygments 2.21.0).

### Removed
- Dependabot. Dependency vulnerabilities are caught by the daily security scan instead.

### Added
- **Streaming chat** (#10): `POST /v1/chat/stream` sends the reply as Server-Sent Events
  (`start`, `token`, `discard`, `tool`, `done`, `error`) while it's generated; the web chat now
  shows replies word by word and which tool is running. Fallback to another model still works
  until the first token.
- **Redis backend** (#11): set `REDIS_URL` to share the translation cache, rate limits and chat
  conversations between replicas and keep conversations across restarts. Falls back to
  in-memory state when unset. If Redis is down, translation works without the cache and the
  rate limiter fails open; chat returns `503`. `/health/ready` reports `storage`.
  `docker compose up` now starts Redis too.
- Prometheus metrics at `GET /metrics`: requests by route and status, latency, upstream
  calls per provider, translation cache hits/misses and rate-limited requests (#35).
- Retries with exponential backoff and jitter for transient upstream errors, honouring
  `Retry-After` (`UPSTREAM_MAX_RETRIES`, `UPSTREAM_RETRY_BASE_DELAY`,
  `UPSTREAM_RETRY_MAX_DELAY`) (#34).
- **Conversational chat** (`POST /v1/chat`) with server-side memory (`conversation_id`),
  `GET`/`DELETE /v1/chat/{id}`, and a web chat page at `/chat`. The assistant is now a general
  AI that chats about anything, not just translation.
- **96 languages**: 27 African plus European, Middle Eastern and Asian languages
  (Arabic, Chinese, Spanish, Polish, Dutch, Irish, Hindi, Japanese, …). Providers can be
  limited to certain languages (`<NAME>_LANGUAGES`); MORENA only handles its own 14.
- When every model is rate-limited, requests wait briefly (`RATE_LIMIT_MAX_WAIT_SECONDS`)
  instead of failing. Rate limits now cool down a key only for the model that hit them.
- Detected language codes are normalised (e.g. `zh` → `zh-Hans`, `no` → `nb`).
- **Multilingual agent** (`POST /v1/agent`): a tool-calling model that understands any
  supported language, uses `translate`, `detect_language`, `list_languages` and
  `get_current_time`, and answers in the user's (or a chosen) language. Answers are
  checked to be in the reply language. Configure with `AGENT_PROVIDERS` / `AGENT_MAX_STEPS`.
- All of MORENA's languages: French, Swahili, Kinyarwanda, Shona, isiZulu, isiXhosa,
  Setswana, Afrikaans and isiNdebele. Azure is skipped for languages it doesn't offer.
- `docs/USAGE.md` (curl, Python, JavaScript examples) and `docs/AGENT.md`.
- **Multiple providers, models and keys.** Any OpenAI-compatible API (Groq, OpenRouter,
  Together, Cerebras, Hugging Face, OpenAI, Ollama, or a custom URL) via `LLM_PROVIDERS`,
  `<NAME>_API_KEYS`, `<NAME>_MODELS` and `<NAME>_BASE_URL`. Keys rotate; rejected or
  rate-limited keys are put on cooldown; failing models and providers are skipped.
- Multiple Azure Translator keys (`AZURE_TRANSLATOR_KEYS`) with the same rotation and cooldown.
- **MORENA** (Vambo AI, Apache-2.0) provider: a free African-language model run locally with
  llama.cpp, plus `docker-compose.yml` and `docs/MORENA.md`.
- Per-task provider order: `CHAT_PROVIDERS`, `TRANSLATION_PROVIDERS`, `DETECTION_PROVIDERS`.
- LLM-based translation and language detection when Azure is unavailable.
- Nigerian Pidgin (`pcm`) as a supported language.
- `ENV_FILE` to choose which env file is loaded.

### Changed
- The `groq` SDK dependency was replaced by plain HTTP calls to OpenAI-compatible APIs.
- `GROQ_SYSTEM_PROMPT` is now `SYSTEM_PROMPT`.

### Fixed
- A provider whose server can't be reached (e.g. MORENA switched off) is skipped for
  `PROVIDER_DOWN_COOLDOWN_SECONDS` (30s) instead of being retried on every request.
- Single texts are translated as plain text instead of strict JSON, which some providers
  rejected for long outputs (`Failed to validate JSON`), wasting several seconds per request.
- Translation results were cached in two places after #32 landed on top of #34/#35, so stale
  translations leaked between requests and 26 tests failed on `develop`. There is now one cache.
- Unhandled exceptions are counted as `500` in the request metrics.
- Translation endpoints no longer fail entirely when the Azure key is missing or invalid.
- The assistant identifies itself as Terngi AI instead of the underlying model.

## [1.0.0] - 2026-10-19

### Security
- Removed hardcoded Azure and Groq API keys; configuration now comes from environment variables.
- Upstream error details are logged instead of returned to clients.
- `memory_context` only accepts `user` / `assistant` roles (blocks system-prompt injection).
- Docker image runs as a non-root user; `--reload` removed from production.

### Added
- `POST /v1/detect` language detection and `"auto"` source language on translate/converse.
- `POST /v1/translate/batch` for translating up to 25 texts in one request.
- In-memory TTL/LRU translation cache.
- Optional client API-key authentication (`API_KEYS`, `X-API-Key` header).
- Per-client rate limiting with `X-RateLimit-*` and `Retry-After` headers.
- `X-Request-ID` / `X-Process-Time-Ms` headers and structured request logs.
- `/health/ready` readiness probe.
- MIT license, contributing guide, code of conduct, security policy, issue/PR templates.
- CI: lint, mypy, tests on Python 3.10–3.13, Docker smoke test, gitleaks, pip-audit, Dependabot.
- `/health` endpoint and Docker `HEALTHCHECK`.
- Test suite with mocked upstream services.
- Request size limits and optional CORS.

### Changed
- Default Groq model is now `openai/gpt-oss-120b` (`llama-3.3-70b-versatile` was retired by Groq).
- Azure and Groq calls are now async with timeouts (no longer block the event loop).
- Upstream failures return `502`, missing configuration returns `503`.
- Pinned dependency versions; removed the invalid `typing` requirement.
- Staging deploy workflow runs CI first, skips on forks, injects secrets as env vars and tags images by commit SHA.

### Removed
- Production deploy workflow (production deploys are not run from the open-source repo).
