"""
Translation Request/Response Models (TASK-066)

Pydantic models for User Story 5: Translation between English and Hindi.

These models define:
- TranslationRequest: User's translation request with source/target languages
- TranslationResponse: Translation result with method and performance metrics

Safety Notes:
- Text limited to 2000 chars to prevent abuse
- Only en/hi languages supported (bilingual system)
- Translation method tracked (cache vs model) for transparency

Educational Note:
    Enum validation ensures type safety - invalid language codes
    rejected at API layer before reaching business logic.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator
from pydantic_core import ValidationInfo


class LanguageCode(str, Enum):
    """
    Supported language codes.
    
    Only English (en) and Hindi (hi) supported per spec.md requirements.
    Future expansion: Add more Indian languages (ta=Tamil, bn=Bengali, etc.)
    """
    ENGLISH = "en"
    HINDI = "hi"


class TranslationMethod(str, Enum):
    """
    Translation method indicator.
    
    - cache: Pre-translated phrase from translations.json (<10ms)
    - model: T5 model translation (~500ms)
    """
    CACHE = "cache"
    MODEL = "model"


class TranslationRequest(BaseModel):
    """
    Translation request from user.
    
    Attributes:
        text: Text to translate (1-2000 chars)
        source_language: Input language (en or hi)
        target_language: Output language (en or hi)
    
    Example:
        {
            "text": "I have fever",
            "source_language": "en",
            "target_language": "hi"
        }
    
    Validation Rules:
        - text: min 1 char, max 2000 chars
        - source_language: must be "en" or "hi"
        - target_language: must be "en" or "hi"
        - source != target (no point translating same language)
    """
    text: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Text to translate",
        example="I have fever"
    )
    
    source_language: LanguageCode = Field(
        ...,
        description="Input language code",
        example="en"
    )
    
    target_language: LanguageCode = Field(
        ...,
        description="Output language code",
        example="hi"
    )
    
    @field_validator('target_language')
    @classmethod
    def validate_different_languages(cls, target_language: str, info: ValidationInfo) -> str:
        """
        Ensure source and target languages are different.
        
        Translating en→en or hi→hi is wasteful and likely user error.
        """
        if 'source_language' in info.data:
            source_language = info.data['source_language']
            if source_language == target_language:
                raise ValueError(
                    f"Source and target languages must be different. "
                    f"Both are '{source_language}'. "
                    f"Translation not needed if languages are the same."
                )
        return target_language
    
    class Config:
        use_enum_values = True  # Serialize enums as strings


class TranslationResponse(BaseModel):
    """
    Translation result returned to user.
    
    Attributes:
        original_text: Original input text
        translated_text: Translated result
        source_language: Input language code
        target_language: Output language code
        translation_method: How translated (cache or model)
        timestamp: When translation completed (ISO 8601)
        duration_ms: Translation time in milliseconds (optional)
    
    Example:
        {
            "original_text": "I have fever",
            "translated_text": "मुझे बुखार है",
            "source_language": "en",
            "target_language": "hi",
            "translation_method": "cache",
            "timestamp": "2025-11-22T12:34:56Z",
            "duration_ms": 5
        }
    
    Performance Expectations:
        - Cache hits: <10ms (pre-translated phrases)
        - Model inference: ~500ms (T5 translation)
    """
    original_text: str = Field(
        ...,
        description="Original input text",
        example="I have fever"
    )
    
    translated_text: str = Field(
        ...,
        description="Translated result",
        example="मुझे बुखार है"
    )
    
    source_language: LanguageCode = Field(
        ...,
        description="Input language code",
        example="en"
    )
    
    target_language: LanguageCode = Field(
        ...,
        description="Output language code",
        example="hi"
    )
    
    translation_method: TranslationMethod = Field(
        ...,
        description="Translation method (cache=fast, model=slower)",
        example="cache"
    )
    
    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat() + "Z",
        description="Translation completion timestamp (ISO 8601)",
        example="2025-11-22T12:34:56Z"
    )
    
    duration_ms: Optional[int] = Field(
        None,
        description="Translation processing time in milliseconds",
        example=487,
        ge=0  # Must be non-negative
    )
    
    class Config:
        use_enum_values = True  # Serialize enums as strings
        json_schema_extra = {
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
