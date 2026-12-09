"""
Translation routes for the Terngi Translation API
"""

import logging
from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException

from config import ALETHEIA_ATTRIBUTION, MAX_BATCH_CHARACTERS, SUPPORTED_LANGUAGES
from models import (
    BatchTranslationRequest,
    BatchTranslationResponse,
    DetectionRequest,
    DetectionResponse,
    TranslationRequest,
    TranslationResponse,
)
from services import aletheia, moderation
from services.languages import resolve_source_language, validate_target_language
from services.translator import detect_language, last_unverified, translate_batch, translate_text

logger = logging.getLogger(__name__)


async def _screen_notes(notes: Optional[str]) -> None:
    """The free-text hint reaches the model's prompt, so it is moderated like chat text"""
    if notes and await moderation.screen([("translation_notes", notes)]):
        raise HTTPException(status_code=400, detail="The notes were blocked by moderation")


router = APIRouter(tags=["translation"])


def _experimental(to_language: str) -> Dict[str, Any]:
    """The flag and the credit Aletheia's licence requires, for an experimental language"""
    if not aletheia.is_experimental(to_language):
        return {}
    return {"experimental": True, "attribution": ALETHEIA_ATTRIBUTION}


@router.post("/v1/translate", response_model=TranslationResponse)
async def translate_text_route(request: TranslationRequest):
    """
    Translate text between supported languages (use from_language "auto" to detect the source)
    """
    validate_target_language(request.to_language)
    await _screen_notes(request.notes)

    try:
        from_language = await resolve_source_language(request.content, request.from_language)

        # Translate through the configured provider chain
        translated_text = await translate_text(
            request.content,
            from_language,
            request.to_language,
            request.glossary,
            request.formality,
            request.notes,
        )

        return TranslationResponse(
            translated_text=translated_text,
            from_language=from_language,
            to_language=request.to_language,
            original_text=request.content,
            verified=not last_unverified(),
            **_experimental(request.to_language),
        )

    except HTTPException as e:
        raise e  # Re-raise HTTPExceptions
    except Exception as e:
        logger.exception("Unexpected translation error")
        raise HTTPException(status_code=500, detail="Translation error") from e


@router.post("/v1/translate/batch", response_model=BatchTranslationResponse)
async def translate_batch_route(request: BatchTranslationRequest):
    """
    Translate several texts in one request. With "auto", the source language
    is detected from the first text and applied to the whole batch.
    """
    validate_target_language(request.to_language)

    if sum(len(text) for text in request.texts) > MAX_BATCH_CHARACTERS:
        raise HTTPException(
            status_code=400,
            detail=f"Batch exceeds {MAX_BATCH_CHARACTERS} characters in total",
        )
    await _screen_notes(request.notes)

    try:
        from_language = await resolve_source_language(request.texts[0], request.from_language)
        translations = await translate_batch(
            request.texts,
            from_language,
            request.to_language,
            request.glossary,
            request.formality,
            request.notes,
        )

        return BatchTranslationResponse(
            translations=translations,
            from_language=from_language,
            to_language=request.to_language,
            verified=not last_unverified(),
            **_experimental(request.to_language),
        )

    except HTTPException as e:
        raise e  # Re-raise HTTPExceptions
    except Exception as e:
        logger.exception("Unexpected batch translation error")
        raise HTTPException(status_code=500, detail="Translation error") from e


@router.post("/v1/detect", response_model=DetectionResponse)
async def detect_language_route(request: DetectionRequest):
    """
    Detect the language of a piece of text
    """
    language, score = await detect_language(request.content)

    return DetectionResponse(
        language=language,
        language_name=SUPPORTED_LANGUAGES.get(language),
        score=score,
        is_supported=language in SUPPORTED_LANGUAGES,
    )
