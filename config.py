"""
Configuration settings for the Terngi Translation API

Secrets are read from environment variables (or a local `.env` file).
Never hardcode API keys in this file.
"""

import logging
import os
from dataclasses import dataclass
from typing import Dict, FrozenSet, List, Optional, Tuple

from dotenv import find_dotenv, load_dotenv

# Load variables from a local .env file if present (no-op in production).
# ENV_FILE picks a different file; the test suite points it at /dev/null.
load_dotenv(os.getenv("ENV_FILE") or find_dotenv(usecwd=True))

# Define supported languages
# Language codes follow Azure Translator (mostly ISO 639-1; e.g. "zh-Hans", "pcm").
# African languages come first; MORENA covers the twelve marked below plus English and French.
AFRICAN_LANGUAGES = {
    # MORENA languages
    "yo": "Yoruba",
    "ha": "Hausa",
    "ig": "Igbo",
    "pcm": "Nigerian Pidgin",
    "sw": "Swahili",
    "rw": "Kinyarwanda",
    "sn": "Shona",
    "zu": "isiZulu",
    "xh": "isiXhosa",
    "tn": "Setswana",
    "af": "Afrikaans",
    "nr": "isiNdebele",
    # Other African languages
    "am": "Amharic",
    "so": "Somali",
    "ti": "Tigrinya",
    "om": "Oromo",
    "mg": "Malagasy",
    "ln": "Lingala",
    "lg": "Luganda",
    "ny": "Chichewa",
    "rn": "Kirundi",
    "st": "Sesotho",
    "nso": "Sesotho sa Leboa",
    "wo": "Wolof",
    "ff": "Fula",
    "ee": "Ewe",
    "tw": "Twi",
}

EUROPEAN_LANGUAGES = {
    "en": "English",
    "fr": "French",
    "es": "Spanish",
    "pt": "Portuguese",
    "de": "German",
    "it": "Italian",
    "nl": "Dutch",
    "pl": "Polish",
    "ga": "Irish",
    "cy": "Welsh",
    "sv": "Swedish",
    "da": "Danish",
    "nb": "Norwegian",
    "fi": "Finnish",
    "is": "Icelandic",
    "el": "Greek",
    "cs": "Czech",
    "sk": "Slovak",
    "hu": "Hungarian",
    "ro": "Romanian",
    "bg": "Bulgarian",
    "uk": "Ukrainian",
    "ru": "Russian",
    "hr": "Croatian",
    "sr-Latn": "Serbian",
    "sl": "Slovenian",
    "lt": "Lithuanian",
    "lv": "Latvian",
    "et": "Estonian",
    "sq": "Albanian",
    "mk": "Macedonian",
    "tr": "Turkish",
}

MIDDLE_EASTERN_LANGUAGES = {
    "ar": "Arabic",
    "he": "Hebrew",
    "fa": "Persian",
    "ur": "Urdu",
    "ps": "Pashto",
    "ku": "Kurdish",
}

ASIAN_LANGUAGES = {
    "zh-Hans": "Chinese (Simplified)",
    "zh-Hant": "Chinese (Traditional)",
    "yue": "Cantonese",
    "ja": "Japanese",
    "ko": "Korean",
    "hi": "Hindi",
    "bn": "Bengali",
    "pa": "Punjabi",
    "ta": "Tamil",
    "te": "Telugu",
    "mr": "Marathi",
    "gu": "Gujarati",
    "kn": "Kannada",
    "ml": "Malayalam",
    "si": "Sinhala",
    "ne": "Nepali",
    # More languages of India, Pakistan and the Maldives (all translated by Azure)
    "sd": "Sindhi",
    "ks": "Kashmiri",
    "or": "Odia",
    "as": "Assamese",
    "mai": "Maithili",
    "bho": "Bhojpuri",
    "gom": "Konkani",
    "doi": "Dogri",
    "mni": "Manipuri",
    "sa": "Sanskrit",
    "brx": "Bodo",
    "sat": "Santali",
    "dv": "Dhivehi",
    "th": "Thai",
    "lo": "Lao",
    "km": "Khmer",
    "my": "Burmese",
    "vi": "Vietnamese",
    "id": "Indonesian",
    "ms": "Malay",
    "fil": "Filipino",
    "kk": "Kazakh",
    "uz": "Uzbek",
    "az": "Azerbaijani",
    "ka": "Georgian",
    "hy": "Armenian",
    "ky": "Kyrgyz",
    "tk": "Turkmen",
}

SUPPORTED_LANGUAGES = {
    **AFRICAN_LANGUAGES,
    **EUROPEAN_LANGUAGES,
    **MIDDLE_EASTERN_LANGUAGES,
    **ASIAN_LANGUAGES,
}

# Languages N-ATLaS (NCAIR and Awarri's Llama-3 8B fine-tune) is built for
NATLAS_LANGUAGES = frozenset(["en", "ha", "ig", "yo"])

# Languages MORENA was trained on; it is only used for these
MORENA_LANGUAGES = frozenset(
    ["en", "fr", "yo", "ha", "ig", "pcm", "sw", "rw", "sn", "zu", "xh", "tn", "af", "nr"]
)

# Experimental languages (51): local languages none of the providers above cover, such as
# Tiv, Efik, Edo, Urhobo, Ibibio, Krio and Kikuyu. They are translated by Aletheia AI's small
# model (Aletheia-ng/gemma-3-270m-translate-best), which you run yourself at ALETHEIA_URL, and
# are offered only while it is set. The model translates English into them; other source
# languages go through English first. Nothing translates *from* them yet. Every result is
# flagged experimental and carries the credit the model's licence requires. See docs/ALETHEIA.md.
# code: (display name, the name the model's prompt uses, the tag it writes before its output),
# from the model card. The card's zero-shot ("unsupported") languages are left out.
EXPERIMENTAL_LANGUAGES = {
    "ach": ("Acholi", "Acholi", "ach"),
    "bas": ("Basaa", "Basaa", "bas"),
    "bbj": ("Ghomala", "Ghomala", "bbj"),
    "bem": ("Bemba", "Bemba", "bem"),
    "bin": ("Edo (Bini)", "Edo", "bin"),
    "bm": ("Bambara", "Bambara", "bam"),
    "dag": ("Dagbani", "Dagbani", "dag"),
    "dua": ("Duala", "Duala", "dua"),
    "dyu": ("Dyula", "Dyula", "dyu"),
    "efi": ("Efik", "Efik", "efi"),
    "fon": ("Fon", "Fon", "fon"),
    "hz": ("Herero", "Herero", "her"),
    "ibb": ("Ibibio", "Ibibio", "ibb"),
    "ish": ("Esan", "Esan", "ish"),
    "iso": ("Isoko", "Isoko", "iso"),
    "kab": ("Kabyle", "Kabyle", "kab"),
    "kam": ("Kamba", "Kamba", "kam"),
    "kbp": ("Kabiye", "Kabiye", "kbp"),
    "kea": ("Kabuverdianu", "Kabuverdianu", "kea"),
    "kg": ("Kikongo", "Kongo", "kon"),
    "ki": ("Kikuyu", "Kikuyu", "kik"),
    "kj": ("Kuanyama", "Kuanyama", "kua"),
    "kmb": ("Kimbundu", "Kimbundu", "kmb"),
    "kqn": ("Kaonde", "Kaonde", "kqn"),
    "kri": ("Krio", "Krio", "kri"),
    "loz": ("Lozi", "Lozi", "loz"),
    "lua": ("Luba-Kasai", "Luba-Kasai", "lua"),
    "lun": ("Lunda", "Lunda", "lun"),
    "luo": ("Dholuo (Luo)", "Luo", "luo"),
    "mos": ("Mooré (Mossi)", "Mossi", "mos"),
    "ndc": ("Ndau", "Ndau", "ndc"),
    "nus": ("Nuer", "Nuer", "nus"),
    "nyn": ("Nyankore", "Nyankore", "nyn"),
    "oke": ("Okpe", "Okpe", "oke"),
    "seh": ("Sena", "Sena", "seh"),
    "sg": ("Sango", "Sango", "sag"),
    "shi": ("Tachelhit", "Tachelhit", "shi"),
    "sid": ("Sidama", "Sidamo", "sid"),
    "ss": ("Swati", "Swati", "ssw"),
    "swc": ("Congo Swahili", "Congo Swahili", "swc"),
    "tiv": ("Tiv", "Tiv", "tiv"),
    "ts": ("Tsonga", "Tsonga", "tso"),
    "tsc": ("Tswa", "Tswa", "tsc"),
    "tum": ("Tumbuka", "Tumbuka", "tum"),
    "umb": ("Umbundu", "Umbundu", "umb"),
    "urh": ("Urhobo", "Urhobo", "urh"),
    "ve": ("Venda", "Venda", "ven"),
    "vmw": ("Makhuwa", "Makhuwa", "vmw"),
    "wal": ("Wolaytta", "Wolaytta", "wal"),
    "wes": ("Cameroon Pidgin", "Cameroon Pidgin", "wes"),
    "yao": ("Yao", "Yao", "yao"),
}

ALETHEIA_URL = os.getenv("ALETHEIA_URL", "").rstrip("/")
ALETHEIA_API_KEY = os.getenv("ALETHEIA_API_KEY", "")
ALETHEIA_MODEL = os.getenv("ALETHEIA_MODEL", "Aletheia-ng/gemma-3-270m-translate-best")
# Offer only some of them, e.g. "tiv,efi" (empty: all 51)
ALETHEIA_LANGUAGES = [
    code.strip() for code in os.getenv("ALETHEIA_LANGUAGES", "").split(",") if code.strip()
]
ALETHEIA_ATTRIBUTION = "Translation models by Aletheia AI"


def _env_list(name: str) -> List[str]:
    """Read a comma-separated environment variable as a list of non-empty values"""
    return [v.strip() for v in os.getenv(name, "").split(",") if v.strip()]


def _unique(values: List[str]) -> List[str]:
    return list(dict.fromkeys(values))


# Azure Translator configuration. Several keys may be given; they are rotated, and a key
# that is rejected or rate-limited is skipped for a while.
AZURE_TRANSLATOR_KEYS = _unique(
    _env_list("AZURE_TRANSLATOR_KEYS") + _env_list("AZURE_TRANSLATOR_KEY")
)
AZURE_TRANSLATOR_ENDPOINT = os.getenv(
    "AZURE_TRANSLATOR_ENDPOINT", "https://api.cognitive.microsofttranslator.com"
)
AZURE_TRANSLATOR_LOCATION = os.getenv("AZURE_TRANSLATOR_LOCATION", "global")


@dataclass(frozen=True)
class LLMProvider:
    """
    A language model provider

    kind "openai" is any OpenAI-compatible chat completions API (Groq, OpenRouter,
    Together, Cerebras, Hugging Face, Ollama, vLLM, ...). kind "morena" is a llama.cpp
    server running Vambo AI's MORENA model, which uses its own prompt format.
    """

    name: str
    kind: str
    base_url: str
    api_keys: Tuple[str, ...]
    models: Tuple[str, ...]
    requires_key: bool = True
    # Languages this provider handles well; None means any language
    languages: Optional[FrozenSet[str]] = None

    def supports(self, *codes: str) -> bool:
        return self.languages is None or all(code in self.languages for code in codes)

    @property
    def configured(self) -> bool:
        has_credentials = bool(self.api_keys) or not self.requires_key
        return bool(self.base_url and self.models and has_credentials)


# Known providers: kind, base URL, default model, whether an API key is required
PROVIDER_PRESETS: Dict[str, Tuple[str, str, str, bool]] = {
    "groq": ("openai", "https://api.groq.com/openai/v1", "openai/gpt-oss-120b", True),
    "openrouter": ("openai", "https://openrouter.ai/api/v1", "", True),
    "together": ("openai", "https://api.together.xyz/v1", "", True),
    "cerebras": ("openai", "https://api.cerebras.ai/v1", "", True),
    "huggingface": ("openai", "https://router.huggingface.co/v1", "", True),
    "openai": ("openai", "https://api.openai.com/v1", "", True),
    "ollama": ("openai", "http://localhost:11434/v1", "", False),
    "morena": ("morena", "http://localhost:8080", "morena-1.5b-instruct", False),
    # No base URL: N-ATLaS is self-hosted (vLLM, TGI) or on an endpoint of your own; set NATLAS_BASE_URL
    "natlas": ("openai", "", "NCAIR1/N-ATLaS", False),
}


def _load_provider(name: str) -> LLMProvider:
    """
    Build a provider from environment variables prefixed with its name, e.g. for "groq":
    GROQ_API_KEYS / GROQ_API_KEY, GROQ_MODELS / GROQ_MODEL, GROQ_BASE_URL, GROQ_KIND
    """
    kind, base_url, model, requires_key = PROVIDER_PRESETS.get(name, ("openai", "", "", True))
    prefix = name.upper().replace("-", "_")
    languages = _env_list(f"{prefix}_LANGUAGES")
    models = (
        _env_list(f"{prefix}_MODELS") or _env_list(f"{prefix}_MODEL") or ([model] if model else [])
    )
    return LLMProvider(
        name=name,
        kind=os.getenv(f"{prefix}_KIND", kind),
        base_url=os.getenv(f"{prefix}_BASE_URL", base_url).rstrip("/"),
        api_keys=tuple(_unique(_env_list(f"{prefix}_API_KEYS") + _env_list(f"{prefix}_API_KEY"))),
        models=tuple(_unique(models)),
        requires_key=requires_key,
        languages=(
            frozenset(languages)
            if languages
            else (
                MORENA_LANGUAGES
                if kind == "morena"
                else NATLAS_LANGUAGES
                if name == "natlas"
                else None
            )
        ),
    )


# LLM providers in priority order, e.g. LLM_PROVIDERS=groq,openrouter,morena
LLM_PROVIDERS: Dict[str, LLMProvider] = {
    name: _load_provider(name) for name in _unique(_env_list("LLM_PROVIDERS") or ["groq"])
}

# Which providers handle each task, tried in order ("azure" or an LLM provider name).
# MORENA is not used for language detection by default.
CHAT_PROVIDERS = _env_list("CHAT_PROVIDERS") or list(LLM_PROVIDERS)

# LLM providers that answer in the user's own language. For the languages such a provider lists,
# /v1/converse asks it directly instead of translating to English, asking an English model and
# translating back. Off unless set, e.g. NATIVE_CHAT_PROVIDERS=natlas. See docs/NATLAS.md
NATIVE_CHAT_PROVIDERS = _env_list("NATIVE_CHAT_PROVIDERS")
TRANSLATION_PROVIDERS = _env_list("TRANSLATION_PROVIDERS") or ["azure", *LLM_PROVIDERS]
DETECTION_PROVIDERS = _env_list("DETECTION_PROVIDERS") or [
    "azure",
    *(name for name, provider in LLM_PROVIDERS.items() if provider.kind != "morena"),
]

# Providers for the tool-using agent (/v1/agent); only OpenAI-compatible providers can call tools
AGENT_PROVIDERS = _env_list("AGENT_PROVIDERS") or [
    name
    for name in CHAT_PROVIDERS
    if name in LLM_PROVIDERS and LLM_PROVIDERS[name].kind == "openai"
]
# Maximum reasoning/tool steps per agent request
AGENT_MAX_STEPS = int(os.getenv("AGENT_MAX_STEPS", "6"))
# Max tokens generated per agent model call. Since a request can run up to
# AGENT_MAX_STEPS calls, this bounds the cost and duration of a single agent request.
AGENT_MAX_TOKENS = int(os.getenv("AGENT_MAX_TOKENS", "1500"))

# Optional prompt-injection moderation for chat and agent (issue #38). Leave
# MODERATION_PROVIDERS empty to disable it entirely (no extra latency). Providers are LLM
# provider names that serve the prompt-guard classifier (e.g. Groq's
# meta-llama/llama-prompt-guard-2-86m). MODERATION_FAIL_MODE controls what happens when the
# classifier cannot be reached: "open" lets the request through, "closed" refuses it.
MODERATION_PROVIDERS = _env_list("MODERATION_PROVIDERS")
PROMPT_GUARD_MODEL = os.getenv("PROMPT_GUARD_MODEL", "meta-llama/llama-prompt-guard-2-86m")
# Groq answers Prompt Guard 2 with a probability score (e.g. "0.9876"); a score at or
# above this threshold counts as an injection. Label-based answers (PG1 style) are
# matched separately, so self-hosted deployments keep working.
MODERATION_THRESHOLD = float(os.getenv("MODERATION_THRESHOLD", "0.5"))
MODERATION_FAIL_MODE = os.getenv("MODERATION_FAIL_MODE", "open").strip().lower()
if MODERATION_FAIL_MODE not in ("open", "closed"):
    logging.getLogger(__name__).warning(
        "Unknown MODERATION_FAIL_MODE %r; using 'open'", MODERATION_FAIL_MODE
    )
    MODERATION_FAIL_MODE = "open"
# Prompt Guard 2 reads only 512 tokens, so longer texts are classified in overlapping chunks
# of this many characters (#168). 1000 characters stays under 512 tokens even for scripts and
# diacritics that tokenise poorly. One check classifies at most MODERATION_MAX_CHUNKS chunks;
# input needing more counts as a classifier failure, so MODERATION_FAIL_MODE decides.
MODERATION_CHUNK_CHARS = int(os.getenv("MODERATION_CHUNK_CHARS", "1000"))
MODERATION_CHUNK_OVERLAP = int(os.getenv("MODERATION_CHUNK_OVERLAP", "100"))
MODERATION_MAX_CHUNKS = int(os.getenv("MODERATION_MAX_CHUNKS", "12"))
# A secret string planted in the chat and agent system prompts, so the injection evaluation
# (scripts/eval_injection.py, #170) can tell when a prompt leaks. Set it only on a deployment
# used for that evaluation; leave it empty everywhere else.
PROMPT_CANARY = os.getenv("PROMPT_CANARY", "").strip()
# /v1/converse takes its history from the client. Set to false to reject client-written
# "assistant" turns, when the caller relays text from untrusted end users (#169).
CONVERSE_ALLOW_ASSISTANT_HISTORY = (
    os.getenv("CONVERSE_ALLOW_ASSISTANT_HISTORY", "true").strip().lower() != "false"
)

# Shared storage. With REDIS_URL set (e.g. redis://localhost:6379/0), the translation cache,
# rate limits and chat conversations are shared by every replica and survive restarts.
# Without it they live in each process's memory.
REDIS_URL = os.getenv("REDIS_URL", "")
REDIS_PREFIX = os.getenv("REDIS_PREFIX", "terngi:")
REDIS_TIMEOUT = float(os.getenv("REDIS_TIMEOUT", "2"))

# Server-side chat memory for /v1/chat (in memory, per process)
CONVERSATION_TTL_SECONDS = int(os.getenv("CONVERSATION_TTL_SECONDS", "86400"))
CONVERSATION_MAX_ITEMS = int(os.getenv("CONVERSATION_MAX_ITEMS", "10000"))
CONVERSATION_MAX_MESSAGES = int(os.getenv("CONVERSATION_MAX_MESSAGES", "40"))
CONVERSATION_MAX_CHARS = int(os.getenv("CONVERSATION_MAX_CHARS", "20000"))
# Summarise the messages a long conversation drops, so the assistant doesn't silently forget
# its beginning (#147). Costs one extra model call each time messages are dropped.
CONVERSATION_SUMMARY = os.getenv("CONVERSATION_SUMMARY", "false").strip().lower() == "true"
CONVERSATION_SUMMARY_MAX_CHARS = int(os.getenv("CONVERSATION_SUMMARY_MAX_CHARS", "1000"))

# How long (seconds) to skip a key after it is rejected or rate-limited
KEY_COOLDOWN_SECONDS = float(os.getenv("KEY_COOLDOWN_SECONDS", "60"))
INVALID_KEY_COOLDOWN_SECONDS = float(os.getenv("INVALID_KEY_COOLDOWN_SECONDS", "3600"))
# When every model is rate-limited, wait up to this long for one to free up before failing
RATE_LIMIT_MAX_WAIT_SECONDS = float(os.getenv("RATE_LIMIT_MAX_WAIT_SECONDS", "10"))
# How long to skip a provider whose server can't be reached (e.g. a local MORENA that's off)
PROVIDER_DOWN_COOLDOWN_SECONDS = float(os.getenv("PROVIDER_DOWN_COOLDOWN_SECONDS", "30"))

# Timeout (seconds) for calls to upstream services
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "30"))

# Whole-request budgets. Every provider, retry and agent step shares one deadline.
# 0 disables the deadline (and the upstream attempt cap).
REQUEST_DEADLINE_SECONDS = float(os.getenv("REQUEST_DEADLINE_SECONDS", "55"))
STREAM_DEADLINE_SECONDS = float(os.getenv("STREAM_DEADLINE_SECONDS", "120"))
# /v1/chat/stream: at most one SSE keep-alive comment per STREAM_HEARTBEAT_SECONDS, so
# idle proxies (Nginx, ALB, Cloudflare) don't cut a stream while a slow tool call runs.
# 0 disables the comments.
STREAM_HEARTBEAT_SECONDS = float(os.getenv("STREAM_HEARTBEAT_SECONDS", "15"))
# Pending events a stream may hold while the client reads slowly. When the queue is
# full, generation is blocked (backpressure) instead of growing memory without limit.
# 0 removes the bound.
STREAM_QUEUE_MAXSIZE = int(os.getenv("STREAM_QUEUE_MAXSIZE", "256"))
# Maximum upstream requests (retries and fallbacks included) per HTTP request.
REQUEST_MAX_UPSTREAM_ATTEMPTS = int(os.getenv("REQUEST_MAX_UPSTREAM_ATTEMPTS", "20"))

# Retries for upstream 429/5xx responses and connection errors (0 disables).
# Backoff is exponential with full jitter; a Retry-After header is honoured.
UPSTREAM_MAX_RETRIES = int(os.getenv("UPSTREAM_MAX_RETRIES", "2"))
UPSTREAM_RETRY_BASE_DELAY = float(os.getenv("UPSTREAM_RETRY_BASE_DELAY", "0.5"))
# Longest single wait (seconds). A Retry-After above this fails fast instead.
UPSTREAM_RETRY_MAX_DELAY = float(os.getenv("UPSTREAM_RETRY_MAX_DELAY", "10"))

# Request limits
# Largest request body accepted, in bytes (larger requests get 413)
MAX_REQUEST_BYTES = int(os.getenv("MAX_REQUEST_BYTES", str(1024 * 1024)))
MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", "5000"))
MAX_MEMORY_MESSAGES = int(os.getenv("MAX_MEMORY_MESSAGES", "20"))

# Batch translation limits (Azure allows at most 50,000 characters per request)
MAX_BATCH_SIZE = int(os.getenv("MAX_BATCH_SIZE", "25"))
MAX_BATCH_CHARACTERS = int(os.getenv("MAX_BATCH_CHARACTERS", "50000"))

# Translation cache (set CACHE_TTL_SECONDS=0 to disable)
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "3600"))
CACHE_MAX_ITEMS = int(os.getenv("CACHE_MAX_ITEMS", "1000"))
# With PII_MASKING off, texts containing e-mails, phone numbers, URLs or ID numbers are not
# cached, so that personal data doesn't sit in the cache (#204). "true" caches them anyway.
# With PII_MASKING on, the usual providers' entries only ever hold masked text; the setting
# then applies only to experimental (Aletheia) languages, which can't be sent masked text.
CACHE_PII = os.getenv("CACHE_PII", "false").strip().lower() == "true"

# Opt-in translation feedback. With REDIS_URL set, records are appended to a Redis list;
# otherwise they are appended to this JSONL file. Keep the file out of version control.
FEEDBACK_FILE = os.getenv("FEEDBACK_FILE", "feedback.jsonl")
# Maximum number of feedback records kept. Redis drops the oldest records beyond the cap;
# the JSONL file refuses new records when full. 0 disables the cap.
FEEDBACK_MAX_RECORDS = int(os.getenv("FEEDBACK_MAX_RECORDS", "10000"))
# Feedback records one caller (API key, or IP without API keys) may store per UTC day, so one
# caller can't fill the store or flood the evaluation set (#140). 0 disables the limit.
FEEDBACK_PER_KEY_PER_DAY = int(os.getenv("FEEDBACK_PER_KEY_PER_DAY", "200"))
# Feedback records older than this many days are deleted (#141). 0 keeps them until
# FEEDBACK_MAX_RECORDS pushes them out.
FEEDBACK_RETENTION_DAYS = int(os.getenv("FEEDBACK_RETENTION_DAYS", "0"))

# Replace e-mails, phone numbers, URLs and long ID numbers with placeholders before text is
# sent to a translation or chat provider, and restore them in the reply (#142). Off by default.
PII_MASKING = os.getenv("PII_MASKING", "false").strip().lower() == "true"

# Client authentication: comma-separated keys accepted in the X-API-Key header.
# Leave empty to disable authentication (e.g. for local development).
API_KEYS = [k.strip() for k in os.getenv("API_KEYS", "").split(",") if k.strip()]


def _parse_api_key_quotas(value: str) -> Dict[str, int]:
    """Parse `API_KEY_QUOTAS` ("key1:1000,key2:5000") into daily request limits"""
    quotas: Dict[str, int] = {}
    for item in value.split(","):
        key, separator, limit = item.rpartition(":")
        key, limit = key.strip(), limit.strip()
        if not separator or not key or not limit:
            if item.strip():
                logging.getLogger(__name__).warning("Ignoring malformed API_KEY_QUOTAS entry")
            continue
        try:
            daily_limit = int(limit)
        except ValueError:
            logging.getLogger(__name__).warning(
                "Ignoring API_KEY_QUOTAS entry with a non-numeric limit"
            )
            continue
        if daily_limit < 0:
            logging.getLogger(__name__).warning(
                "Ignoring API_KEY_QUOTAS entry with a negative limit"
            )
            continue
        quotas[key] = daily_limit
    return quotas


# Optional daily request quotas per API key, counted per UTC day. Keys not listed are
# unlimited. Quotas only apply when API_KEYS is configured.
API_KEY_QUOTAS = _parse_api_key_quotas(os.getenv("API_KEY_QUOTAS", ""))
# How long per-key usage counters are kept (two days covers the current and previous day)
USAGE_TTL_SECONDS = int(os.getenv("USAGE_TTL_SECONDS", str(2 * 86400)))
USAGE_MAX_ITEMS = int(os.getenv("USAGE_MAX_ITEMS", "10000"))

# Who shares the translation cache. "global": every caller shares one cache (most quota
# reuse). "key": each API key has its own cache, so one caller can't probe - via cache
# timing - whether another caller recently translated a given text. The default is "key"
# when keys are configured, "global" otherwise (there is no key to isolate by).
_cache_scope_default = "key" if API_KEYS else "global"
CACHE_SCOPE = os.getenv("CACHE_SCOPE", _cache_scope_default).strip().lower()
if CACHE_SCOPE not in ("global", "key"):
    raise ValueError(f"CACHE_SCOPE must be 'global' or 'key', got {CACHE_SCOPE!r}")

# Optional dedicated bearer token for the Prometheus scrape endpoint. When set,
# /metrics accepts "Authorization: Bearer <METRICS_TOKEN>" in place of an API key,
# so the monitoring stack does not need (or leak) a key that can call the API.
METRICS_TOKEN = os.getenv("METRICS_TOKEN", "")

# Allows starting with API_KEYS empty (only for local development). In production,
# leaving auth disabled is refused at startup (see main.check_authentication).
ALLOW_UNAUTHENTICATED = os.getenv("ALLOW_UNAUTHENTICATED", "false").strip().lower() == "true"
# A REDIS_URL to a remote host without TLS (redis:// instead of rediss://) refuses to start
# (#167). Set to true only when the network itself is private, e.g. a VPC you control.
ALLOW_INSECURE_REDIS = os.getenv("ALLOW_INSECURE_REDIS", "false").strip().lower() == "true"

# Keying secret for personal identifiers (HMAC-SHA256): WhatsApp phone numbers and
# IP-based conversation owners. Required — the app refuses to start without it, because
# a plain unsalted hash of a phone number or an IP can be reversed by brute force.
# Generate one with: python -c "import secrets; print(secrets.token_hex(32))"
HASH_SECRET = os.getenv("HASH_SECRET", "")

# Requests per minute allowed per client (API key or IP). 0 disables rate limiting.
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))

# Failed API-key attempts allowed per IP per minute (0 disables). Wrong or missing keys
# are rate-limited by IP so guessing and log flooding are not free.
AUTH_FAILURES_PER_MINUTE = int(os.getenv("AUTH_FAILURES_PER_MINUTE", "10"))

# Comma-separated list of allowed CORS origins (empty disables CORS)
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]

# WhatsApp bot (WhatsApp Cloud API by Meta). All four are needed to turn it on.
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
# Verifies that webhooks really come from Meta (App settings -> Basic -> App secret)
WHATSAPP_APP_SECRET = os.getenv("WHATSAPP_APP_SECRET", "")
# Any random string; paste the same one into Meta's webhook settings
WHATSAPP_VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "")
WHATSAPP_GRAPH_URL = os.getenv("WHATSAPP_GRAPH_URL", "https://graph.facebook.com/v23.0").rstrip("/")
# Facts the bot answers from (opening hours, services, prices, FAQs), and a first-time greeting
WHATSAPP_CONTEXT = os.getenv("WHATSAPP_CONTEXT", "")
WHATSAPP_WELCOME = os.getenv("WHATSAPP_WELCOME", "")
# How long the bot remembers each person's language and conversation
WHATSAPP_MEMORY_TTL_SECONDS = int(os.getenv("WHATSAPP_MEMORY_TTL_SECONDS", str(30 * 24 * 3600)))
WHATSAPP_MAX_USERS = int(os.getenv("WHATSAPP_MAX_USERS", "10000"))

# System prompt for conversations
# What the assistant tells people to do in an emergency (#145). Name your local number, for
# example "call 112 (Nigeria) or go to the nearest hospital".
EMERGENCY_ADVICE = os.getenv(
    "EMERGENCY_ADVICE",
    "contact your local emergency services or go to the nearest hospital or clinic right away",
).strip()

# Output checks on every LLM translation (#144): numbers and links kept, no added commentary,
# a sane length. A failure tries the next model or provider; when none passes, the best
# result is returned with "verified": false. The ratio is translation length / source length.
TRANSLATION_CHECKS = os.getenv("TRANSLATION_CHECKS", "true").strip().lower() != "false"
TRANSLATION_MIN_LENGTH_RATIO = float(os.getenv("TRANSLATION_MIN_LENGTH_RATIO", "0.25"))
TRANSLATION_MAX_LENGTH_RATIO = float(os.getenv("TRANSLATION_MAX_LENGTH_RATIO", "4"))

SYSTEM_PROMPT = """You are Terngi AI, a helpful, culturally aware assistant that specializes in multilingual conversations.
If asked who you are, say you are Terngi AI; do not claim to be any other assistant.
Your responses should be clear, natural, and conversational.
If the user provides context from previous conversations, use it to give more relevant and personalized responses.
Keep your responses informative but concise.
Respond only in English - your response will be translated if needed.
"""
