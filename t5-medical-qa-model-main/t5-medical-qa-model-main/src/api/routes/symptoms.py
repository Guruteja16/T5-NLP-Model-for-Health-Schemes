"""
HealthBuddy AI - Symptom Checker Routes

API endpoints for symptom severity checking.
Analyzes user-selected symptoms and returns severity assessment.

User Story 3: Symptom Severity Checker (Priority P2)

Endpoints:
    POST /symptoms/check - Check symptom severity and get recommendations
"""

import logging
from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from src.api.models.symptoms import SymptomsRequest, SeverityResponse, SeverityLevel
from src.api.services.symptom_checker import check_severity

logger = logging.getLogger(__name__)

# Create router with /symptoms prefix (will be mounted at /symptoms in main.py)
router = APIRouter(prefix="/symptoms")


@router.post(
    "/check",
    response_model=SeverityResponse,
    status_code=status.HTTP_200_OK,
    summary="Check symptom severity",
    description=(
        "Analyze user-selected symptoms and return severity assessment "
        "(MILD, MODERATE, or URGENT) with personalized recommendations.\n\n"
        "**How it works:**\n"
        "- Compares symptoms against severity rules in symptoms.json\n"
        "- URGENT: Any symptom in urgent category triggers emergency warning\n"
        "- MODERATE: Any symptom in moderate category (no urgent symptoms)\n"
        "- MILD: All symptoms in mild category\n\n"
        "**Emergency Detection:**\n"
        "- URGENT cases include emergency_contacts: ['102', '108']\n"
        "- Emergency flag set to true for immediate attention cases\n\n"
        "⚠️ **DISCLAIMER**: This is an educational tool, not a substitute for "
        "professional medical diagnosis. Always consult healthcare professionals."
    ),
    responses={
        200: {
            "description": "Severity assessment completed successfully",
            "content": {
                "application/json": {
                    "examples": {
                        "urgent_case": {
                            "summary": "URGENT - Emergency response",
                            "value": {
                                "severity": "URGENT",
                                "reasoning": "Chest pain combined with breathing difficulty may indicate cardiac or respiratory emergency",
                                "recommendations": [
                                    "🚨 Call 102 (Ambulance) or 108 (Emergency) IMMEDIATELY",
                                    "Do not drive yourself - wait for ambulance",
                                    "Sit upright, loosen tight clothing",
                                    "Have someone stay with you until help arrives"
                                ],
                                "emergency_flag": True,
                                "emergency_contacts": ["102", "108"],
                                "timestamp": "2025-11-22T10:36:00Z"
                            }
                        },
                        "moderate_case": {
                            "summary": "MODERATE - Medical attention recommended",
                            "value": {
                                "severity": "MODERATE",
                                "reasoning": "Fever and cough indicate possible viral infection - monitor closely",
                                "recommendations": [
                                    "Rest and avoid strenuous activities",
                                    "Drink plenty of fluids (2-3 liters daily)",
                                    "Monitor temperature regularly",
                                    "Consult doctor if symptoms persist >2-3 days"
                                ],
                                "emergency_flag": False,
                                "emergency_contacts": None,
                                "timestamp": "2025-11-22T10:36:00Z"
                            }
                        },
                        "mild_case": {
                            "summary": "MILD - Home care sufficient",
                            "value": {
                                "severity": "MILD",
                                "reasoning": "Common cold symptoms - typically resolve in 5-7 days with home care",
                                "recommendations": [
                                    "Rest and get adequate sleep (7-8 hours)",
                                    "Drink warm fluids (ginger tea, warm water with honey)",
                                    "Steam inhalation 2-3 times daily",
                                    "Consult doctor if symptoms worsen or persist >7 days"
                                ],
                                "emergency_flag": False,
                                "emergency_contacts": None,
                                "timestamp": "2025-11-22T10:36:00Z"
                            }
                        }
                    }
                }
            }
        },
        400: {
            "description": "Invalid request (empty symptoms list, invalid duration)",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "symptoms list cannot be empty"
                    }
                }
            }
        },
        500: {
            "description": "Internal server error (symptoms.json not found, processing error)",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to load symptom severity rules"
                    }
                }
            }
        }
    }
)
async def check_symptoms(request: SymptomsRequest) -> SeverityResponse:
    """
    Check symptom severity and provide recommendations.
    
    Analyzes user-selected symptoms against severity rules and returns:
    - Severity level (MILD, MODERATE, URGENT)
    - Reasoning for the assessment
    - Actionable recommendations
    - Emergency contacts if URGENT
    
    Args:
        request: SymptomsRequest with symptoms list, optional duration and notes
    
    Returns:
        SeverityResponse: Severity assessment with recommendations
    
    Raises:
        HTTPException: 400 if validation fails, 500 if processing error
    
    Example:
        POST /symptoms/check
        {
            "symptoms": ["Chest pain", "Breathing difficulty"],
            "duration_days": 0,
            "additional_notes": "Sudden onset"
        }
        
        Response:
        {
            "severity": "URGENT",
            "reasoning": "Chest pain combined with breathing difficulty...",
            "recommendations": ["🚨 Call 102 IMMEDIATELY", ...],
            "emergency_flag": true,
            "emergency_contacts": ["102", "108"],
            "timestamp": "2025-11-22T10:36:00Z"
        }
    """
    try:
        logger.info(f"Checking severity for symptoms: {request.symptoms}")
        
        # Call symptom_checker service to analyze severity
        result = check_severity(request.symptoms)
        
        # Build SeverityResponse from service result
        response = SeverityResponse(
            severity=SeverityLevel(result["severity"]),
            reasoning=result["reasoning"],
            recommendations=result["recommendations"],
            emergency_flag=result["emergency_flag"],
            emergency_contacts=result.get("emergency_contacts"),
            timestamp=datetime.utcnow().isoformat() + "Z"
        )
        
        logger.info(f"Severity assessment: {response.severity} (emergency: {response.emergency_flag})")
        
        # Log emergency cases for monitoring
        if response.emergency_flag:
            logger.warning(f"URGENT case detected: {request.symptoms} - Emergency contacts: {response.emergency_contacts}")
        
        return response
    
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except Exception as e:
        logger.error(f"Error checking symptoms: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check symptom severity. Please try again later."
        )
