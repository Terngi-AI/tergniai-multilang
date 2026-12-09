"""
Language validation helpers shared by the routes
"""

from fastapi import HTTPException

from config import EXPERIMENTAL_LANGUAGES, SUPPORTED_LANGUAGES
from services import aletheia
from services.translator import detect_language

AUTO = "auto"


def validate_language(code: str, role: str) -> None:
    """Raise a 400 error if `code` is not a supported language"""
    if code in EXPERIMENTAL_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"{EXPERIMENTAL_LANGUAGES[code][0]} is experimental: it can only be a translation "
                "target (/v1/translate and /v1/translate/batch). See GET /v1/languages."
            ),
        )
    if code not in SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"{role} language '{code}' not supported. "
                "See GET /v1/languages for the list of supported codes."
            ),
        )


def validate_target_language(code: str) -> None:
    """Like validate_language for a translation target, where experimental languages are allowed"""
    if code in aletheia.languages():
        return
    if code in EXPERIMENTAL_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Target language '{code}' ({EXPERIMENTAL_LANGUAGES[code][0]}) is experimental and "
                "not enabled on this server (ALETHEIA_URL). See GET /v1/languages."
            ),
        )
    validate_language(code, "Target")


async def resolve_source_language(content: str, from_language: str) -> str:
    """
    Return the source language, detecting it first when `from_language` is "auto"
    """
    if from_language == AUTO:
        detected, _ = await detect_language(content)
        if detected not in SUPPORTED_LANGUAGES:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Detected language '{detected}' is not supported. "
                    "See GET /v1/languages for the list of supported codes."
                ),
            )
        return detected

    validate_language(from_language, "Source")
    return from_language
