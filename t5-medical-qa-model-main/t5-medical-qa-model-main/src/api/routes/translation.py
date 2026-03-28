"""
Translation Route (TASK-066)

POST /translate endpoint for English-Hindi translation.

This endpoint provides bidirectional translation between English and Hindi
using cached translations (fast <10ms) or T5 model (slower ~500ms).

Educational Note:
    Translation systems typically use two approaches:
    1. Cache lookup: Pre-translated common phrases (instant)
    2. Model inference: Neural machine translation (slower but handles any text)
    
    This hybrid approach balances speed and flexibility.

Safety Notes:
    - Text length limited to 2000 chars to prevent abuse
    - Only en↔hi translation supported (no other language pairs)
    - Code-switched input handled best-effort (may have reduced accuracy)
"""

import logging
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from ..models.translation import (
    TranslationRequest,
    TranslationResponse,
    LanguageCode,
    TranslationMethod
)
from ..services.translator import translate_text as translate_service

# Configure logging
logger = logging.getLogger(__name__)

# Initialize router
# Note: This router will be mounted at /translate prefix in main.py
# So POST "/" here becomes POST /translate in the full API
router = APIRouter()


@router.post(
    "/",
    response_model=TranslationResponse,
    status_code=status.HTTP_200_OK,
    summary="Translate text between English and Hindi",
    description="""
    Translate text between English and Hindi using cached translations
    or T5 model inference.
    
    **Performance:**
    - Cached phrases: <10ms (common health terms)
    - Model translation: ~500ms (new phrases)
    
    **Supported Languages:**
    - English (en) ↔ Hindi (hi)
    
    **Code-Switching Support:**
    - Mixed Hindi-English input handled best-effort
    - Example: "Mujhe fever hai" → "I have fever"
    - Accuracy may be reduced for heavily code-switched text
    
    **Error Codes:**
    - 400: Invalid language code (not en/hi)
    - 400: Text too long (>2000 chars)
    - 400: Same source/target language
    - 500: Translation failed
    """,
    responses={
        200: {
            "description": "Translation completed successfully",
            "content": {
                "application/json": {
                    "example": {
                        "original_text": "I have fever",
                        "translated_text": "मुझे बुखार है",
                        "source_language": "en",
                        "target_language": "hi",
                        "translation_method": "cache",
                        "timestamp": "2025-11-22T12:34:56Z",
                        "duration_ms": 5
                    }
                }
            }
        },
        400: {
            "description": "Invalid request (bad language code, text too long, etc.)",
            "content": {
                "application/json": {
                    "example": {
                        "error": "ValidationError",
                        "message": "Invalid language code. Only 'en' and 'hi' are supported.",
                        "timestamp": "2025-11-22T12:34:56Z"
                    }
                }
            }
        },
        500: {
            "description": "Translation failed",
            "content": {
                "application/json": {
                    "example": {
                        "error": "TranslationError",
                        "message": "Translation service temporarily unavailable. Please try again.",
                        "timestamp": "2025-11-22T12:34:56Z"
                    }
                }
            }
        }
    }
)
async def translate_text(request: TranslationRequest):
    """
    Translate text between English and Hindi.
    
    This is the main translation endpoint that:
    1. Validates input (Pydantic validation)
    2. Checks translation cache for common phrases
    3. Falls back to T5 model for new phrases
    4. Returns translated text with performance metrics
    
    Args:
        request: TranslationRequest with text, source_language, target_language
        
    Returns:
        TranslationResponse with translated text and metadata
        
    Raises:
        HTTPException 400: Invalid input (bad language, text too long)
        HTTPException 500: Translation service failure
    
    Example Request:
        POST /translate
        {
            "text": "I have fever",
            "source_language": "en",
            "target_language": "hi"
        }
    
    Example Response:
        {
            "original_text": "I have fever",
            "translated_text": "मुझे बुखार है",
            "source_language": "en",
            "target_language": "hi",
            "translation_method": "cache",
            "timestamp": "2025-11-22T12:34:56Z",
            "duration_ms": 5
        }
    """
    try:
        logger.info(
            f"Translation request: '{request.text[:50]}...' "
            f"({request.source_language} → {request.target_language})"
        )
        
        # Call translation service (TASK-067)
        translation_result = translate_service(
            text=request.text,
            source=request.source_language,
            target=request.target_language
        )
        
        # Extract result
        translated_text = translation_result.get("translated", request.text)
        method = translation_result.get("method", "model")
        duration_ms = translation_result.get("duration_ms", 0)
        
        # Build response
        response = TranslationResponse(
            original_text=request.text,
            translated_text=translated_text,
            source_language=request.source_language,
            target_language=request.target_language,
            translation_method=TranslationMethod.CACHE if method == "cache" else TranslationMethod.MODEL,
            duration_ms=duration_ms
        )
        
        logger.info(
            f"Translation completed: method={response.translation_method}, "
            f"duration={response.duration_ms}ms"
        )
        
        return response
        
    except ValueError as e:
        # Validation errors (invalid language codes, same source/target, etc.)
        logger.error(f"Validation error: {e}")
        from datetime import datetime
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "ValidationError",
                "message": str(e),
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )
    
    except RuntimeError as e:
        # Model not loaded error
        logger.error(f"Model not available: {e}")
        from datetime import datetime
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "ServiceUnavailable",
                "message": (
                    "Translation model not available. "
                    "Please ensure the model is loaded at startup."
                ),
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )
    
    except Exception as e:
        # Unexpected errors (model failure, translation error, etc.)
        logger.error(f"Translation failed: {e}", exc_info=True)
        from datetime import datetime
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "TranslationError",
                "message": (
                    "Translation service temporarily unavailable. "
                    "Please try again in a moment."
                ),
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )


# Health check for translation service (optional, useful for monitoring)
@router.get(
    "/health",
    summary="Check translation service health",
    description="Verify translation cache loaded and model available",
    include_in_schema=False  # Hide from Swagger UI (internal endpoint)
)
async def translation_health():
    """
    Health check for translation service.
    
    Returns:
        Status of translation cache and model
    """
    # TODO TASK-067: Check if translations.json loaded and model available
    return {
        "status": "healthy",
        "cache_loaded": True,  # Will be actual check in TASK-067
        "model_available": True,  # Will be actual check in TASK-067
    }
