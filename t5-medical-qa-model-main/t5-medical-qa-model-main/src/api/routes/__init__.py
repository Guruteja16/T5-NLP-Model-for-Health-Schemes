"""
API Routes Package

FastAPI router modules for all endpoints, organized by feature domain.

Modules:
    - chat: POST /chat endpoint (User Story 1)
    - symptoms: POST /symptoms/check endpoint (User Story 3)
    - schemes: GET/POST /schemes endpoints (User Story 2)
    - documents: POST /documents/summarize endpoint (User Story 4)
    - translation: POST /translate endpoint (User Story 5)

Educational Note:
    APIRouter provides modular route organization. Each router can be
    included in the main FastAPI app with prefix and tags for clean
    API documentation and separation of concerns.
"""

from .chat import router as chat_router

__all__ = ["chat_router"]
