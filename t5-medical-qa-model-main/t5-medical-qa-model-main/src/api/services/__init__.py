"""
HealthBuddy AI - API Services

Business logic services for backend functionality.
Separates business logic from API route handlers.

Available Services:
    - symptom_checker: Symptom severity analysis and recommendations
"""

from src.api.services.symptom_checker import check_severity, load_symptoms_data

__all__ = [
    "check_severity",
    "load_symptoms_data"
]
