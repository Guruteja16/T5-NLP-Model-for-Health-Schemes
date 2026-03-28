"""
HealthBuddy AI - FastAPI Backend Package

This package provides the RESTful API for the HealthBuddy AI educational healthcare assistant.
It includes routes for health Q&A, symptom checking, government schemes, document summarization,
and English-Hindi translation.

Modules:
    main: FastAPI application initialization and configuration
    routes: API endpoint definitions
    models: Pydantic request/response models
    services: Business logic layer

⚠️ EDUCATIONAL PROJECT - NOT FOR REAL MEDICAL USE
"""

__version__ = "1.0.0"
__author__ = "HealthBuddy AI Team"

# Package exports
from src.api.main import app

__all__ = ["app"]
