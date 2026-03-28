"""
Chat API Models (User Story 1: Basic Health Q&A)

Pydantic models for the /chat endpoint implementing request/response validation
per contracts/api.yaml specification.

Models:
    - ChatRequest: User's health question with language and context
    - ChatResponse: AI-generated health advice with metadata

Validation Rules:
    - message: 3-2000 characters, not empty/whitespace
    - language: Must be "en" or "hi"
    - context: Optional, max 500 characters
    
Educational Note:
    Pydantic validators run automatically before endpoint handler execution.
    Invalid requests return 422 Unprocessable Entity with validation details.
"""

from datetime import datetime
from typing import Optional
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class LanguageEnum(str, Enum):
    """Supported languages for chat interface."""
    ENGLISH = "en"
    HINDI = "hi"


class ChatRequest(BaseModel):
    """
    Request model for POST /chat endpoint.
    
    Attributes:
        message: User's health question (required)
        language: Input/output language - "en" or "hi" (default: "en")
        context: Previous conversation context for follow-up questions (optional)
    
    Example:
        {
            "message": "I have fever and headache for 2 days",
            "language": "en",
            "context": null
        }
    
    Validation:
        - message: min 3 chars, max 2000 chars, not empty/whitespace
        - language: must be "en" or "hi"
        - context: max 500 chars if provided
    """
    
    message: str = Field(
        ...,
        min_length=3,
        max_length=2000,
        description="User's health question",
        examples=["I have fever and headache for 2 days"]
    )
    
    language: LanguageEnum = Field(
        default=LanguageEnum.ENGLISH,
        description="Input/output language code"
    )
    
    context: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Previous conversation context for follow-up questions",
        examples=["Previous discussion about fever symptoms"]
    )
    
    @field_validator('message')
    @classmethod
    def validate_message_not_empty(cls, v: str) -> str:
        """
        Validate message is not empty or whitespace-only.
        
        Args:
            v: Message string to validate
            
        Returns:
            Stripped message string
            
        Raises:
            ValueError: If message is empty after stripping whitespace
        """
        stripped = v.strip()
        if not stripped:
            raise ValueError("Message cannot be empty or whitespace-only")
        return stripped
    
    @field_validator('context')
    @classmethod
    def validate_context(cls, v: Optional[str]) -> Optional[str]:
        """
        Validate context if provided.
        
        Args:
            v: Context string to validate
            
        Returns:
            Stripped context string or None
        """
        if v is not None:
            stripped = v.strip()
            return stripped if stripped else None
        return None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "message": "I have fever and headache for 2 days",
                    "language": "en",
                    "context": None
                },
                {
                    "message": "Should I take medicine?",
                    "language": "en",
                    "context": "Previous: fever and headache discussion"
                },
                {
                    "message": "मुझे बुखार है",
                    "language": "hi",
                    "context": None
                }
            ]
        }
    }


class ChatResponse(BaseModel):
    """
    Response model for POST /chat endpoint.
    
    Attributes:
        response: AI-generated health advice with medical disclaimer
        language: Response language matching request
        timestamp: ISO 8601 timestamp of response generation
        generation_time_ms: Model inference duration in milliseconds (optional)
        confidence: Model confidence score 0.0-1.0 (optional)
    
    Example:
        {
            "response": "Fever and headache may indicate viral infection. Rest, hydration, paracetamol if needed. ⚠️ Consult healthcare professionals.",
            "language": "en",
            "timestamp": "2025-11-21T10:30:02Z",
            "generation_time_ms": 1847,
            "confidence": 0.87
        }
    
    Guaranteed:
        - response: Always includes medical disclaimer (enforced in inference.py)
        - timestamp: Always present, UTC timezone
        - language: Always matches request language
    """
    
    response: str = Field(
        ...,
        description="AI-generated health advice with medical disclaimer",
        examples=[
            "Fever and headache may indicate viral infection. Rest, hydration, paracetamol if needed. ⚠️ Consult healthcare professionals."
        ]
    )
    
    language: LanguageEnum = Field(
        ...,
        description="Response language"
    )
    
    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat() + "Z",
        description="Response generation time in ISO 8601 format",
        examples=["2025-11-21T10:30:02Z"]
    )
    
    generation_time_ms: Optional[int] = Field(
        default=None,
        ge=0,
        description="Model inference duration in milliseconds",
        examples=[1847]
    )
    
    confidence: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Model confidence score (0.0 to 1.0)",
        examples=[0.87]
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "response": "Fever and headache for 2 days may indicate viral infection. Recommendations: Rest in quiet room, drink 2-3L water daily, take paracetamol 500mg if temperature >100°F. Monitor for worsening symptoms. ⚠️ This is AI advice, not diagnosis - consult healthcare professionals if symptoms persist >3 days.",
                    "language": "en",
                    "timestamp": "2025-11-21T10:30:02Z",
                    "generation_time_ms": 1847,
                    "confidence": 0.87
                }
            ]
        }
    }
