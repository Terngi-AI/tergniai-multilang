"""
Aletheia: Aletheia AI's small translation model for local languages none of the other
providers cover (Tiv, Efik, Edo, Urhobo, Krio, Kikuyu and 45 more), served by an
OpenAI-compatible server (llama.cpp or vLLM) that you run at ALETHEIA_URL.

English into the language only, with the model's training prompt and no system message. It is
trained on single sentences and short paragraphs, so text is sent line by line and long lines
sentence by sentence. Results are experimental: the API flags them and credits Aletheia AI,
as the model's licence requires. See docs/ALETHEIA.md.
"""

import re
from typing import Dict, List

import httpx

import config
from services import deadline

# A line longer than this is split into sentences; more pieces than this is refused
MAX_CHARS = 400
MAX_PIECES = 60
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")

# Spaces the model hasn't learned (non-breaking, narrow no-break, thin...) and invisible
# characters: it writes them back as raw byte tokens such as <0xE2><0x80><0xAF>
UNUSUAL_SPACES = re.compile("[  -   　]")
INVISIBLE = re.compile("[​-‍⁠﻿]")
# Raw byte tokens, which llama.cpp can pass through as text when a GGUF's tokenizer has them
BYTE_TOKENS = re.compile(r"(?:<0x[0-9A-Fa-f]{2}>)+")


class AletheiaError(Exception):
    """Aletheia couldn't translate (the message is safe to log)"""


def plain(text: str) -> str:
    """Ordinary spaces for unusual ones, and no invisible characters"""
    return INVISIBLE.sub("", UNUSUAL_SPACES.sub(" ", text))


def decode_byte_tokens(text: str) -> str:
    """Raw byte tokens back to the characters they spell (e.g. <0xC3><0xA9> is é)"""

    def to_text(match: re.Match) -> str:
        data = bytes(int(code, 16) for code in re.findall(r"<0x([0-9A-Fa-f]{2})>", match[0]))
        return data.decode("utf-8", errors="ignore")

    return plain(BYTE_TOKENS.sub(to_text, text))


def configured() -> bool:
    return bool(config.ALETHEIA_URL)


def languages() -> Dict[str, str]:
    """The experimental languages on offer (code -> name): none unless ALETHEIA_URL is set"""
    if not configured():
        return {}
    wanted = set(config.ALETHEIA_LANGUAGES)
    return {
        code: names[0]
        for code, names in config.EXPERIMENTAL_LANGUAGES.items()
        if not wanted or code in wanted
    }


def is_experimental(code: str) -> bool:
    return code in config.EXPERIMENTAL_LANGUAGES


def prompt(text: str, language: str) -> str:
    # Exactly the model's training prompt, including the two spaces after the colon
    return f"Translate the text to {config.EXPERIMENTAL_LANGUAGES[language][1]}:  {text}"


def pieces(content: str) -> List[List[str]]:
    """Each line as the units sent to the model (an empty list keeps a blank line)"""
    lines: List[List[str]] = []
    for line in content.split("\n"):
        line = line.strip()
        if not line:
            lines.append([])
        elif len(line) <= MAX_CHARS:
            lines.append([line])
        else:
            lines.append([s for s in SENTENCE_END.split(line) if s])
    return lines


async def _one(client: httpx.AsyncClient, text: str, language: str) -> str:
    deadline.check()
    headers = (
        {"Authorization": f"Bearer {config.ALETHEIA_API_KEY}"} if config.ALETHEIA_API_KEY else {}
    )
    try:
        response = await client.post(
            f"{config.ALETHEIA_URL}/chat/completions",
            json={
                "model": config.ALETHEIA_MODEL,
                "messages": [{"role": "user", "content": prompt(plain(text), language)}],
                "temperature": 0,
                "max_tokens": 512,
            },
            headers=headers,
        )
    except httpx.HTTPError as e:
        raise AletheiaError(f"can't reach Aletheia: {type(e).__name__}") from e
    if response.status_code != 200:
        raise AletheiaError(f"Aletheia answered {response.status_code}")
    try:
        output = str(response.json()["choices"][0]["message"]["content"] or "")
    except (ValueError, KeyError, IndexError, TypeError) as e:
        raise AletheiaError("Aletheia returned no translation") from e
    output = re.sub(r"[ \t]{2,}", " ", decode_byte_tokens(output)).strip()
    # The model writes its language tag first, e.g. "tiv Mhen u ..."
    tag = config.EXPERIMENTAL_LANGUAGES[language][2]
    if output.startswith(tag + " "):
        output = output[len(tag) + 1 :].strip()
    if not output:
        raise AletheiaError("Aletheia returned an empty translation")
    return output


async def translate(texts: List[str], language: str) -> List[str]:
    """English texts in the experimental language, in order"""
    split = [pieces(text) for text in texts]
    if sum(len(units) for lines in split for units in lines) > MAX_PIECES:
        raise AletheiaError(f"more than {MAX_PIECES} sentences")
    results: List[str] = []
    async with httpx.AsyncClient(timeout=config.REQUEST_TIMEOUT) as client:
        for lines in split:
            out = []
            for units in lines:
                out.append(" ".join([await _one(client, unit, language) for unit in units]))
            results.append("\n".join(out))
    return results
