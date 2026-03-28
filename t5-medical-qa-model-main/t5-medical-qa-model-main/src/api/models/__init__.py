"""
API Models Package

Pydantic models for request/response validation across all API endpoints.
Each module corresponds to a user story or feature domain.

Modules:
    - chat: ChatRequest, ChatResponse (User Story 1)
    - symptoms: SymptomsRequest, SeverityResponse (User Story 3)
    - schemes: EligibilityRequest, EligibilityResponse, SchemeDetails (User Story 2)
    - documents: DocumentRequest, SummaryResponse (User Story 4)
    - translation: TranslationRequest, TranslationResponse (User Story 5)

Educational Note:
    Pydantic provides automatic validation, serialization, and documentation
    generation for FastAPI. Models define the "contract" between frontend
    and backend, ensuring type safety and data integrity.
"""

from .chat import ChatRequest, ChatResponse

__all__ = ["ChatRequest", "ChatResponse"]
