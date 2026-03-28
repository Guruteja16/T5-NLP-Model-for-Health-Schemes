"""
HealthBuddy AI - Symptom Checker Models

Pydantic models for symptom severity checking endpoints.
Validates symptom input and structures severity assessment responses.

User Story 3: Symptom Severity Checker (Priority P2)
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class SeverityLevel(str, Enum):
    """Severity levels for symptom assessment."""
    MILD = "MILD"
    MODERATE = "MODERATE"
    URGENT = "URGENT"


class SymptomsRequest(BaseModel):
    """
    Request model for symptom severity checking.
    
    User selects 1-10 symptoms and optionally provides duration and notes.
    
    Attributes:
        symptoms: List of symptom names (e.g., ["Fever", "Cough"])
        duration_days: How long symptoms have lasted (0-365 days)
        additional_notes: Optional extra details from user
    
    Example:
        {
            "symptoms": ["Fever", "Cough", "Headache"],
            "duration_days": 2,
            "additional_notes": "Started after getting wet in rain"
        }
    """
    symptoms: List[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="List of symptoms (1-10 items required)",
        examples=[["Fever", "Cough"], ["Chest pain"]]
    )
    
    duration_days: Optional[int] = Field(
        None,
        ge=0,
        le=365,
        description="How long symptoms lasted (0-365 days)",
        examples=[2, 7, 0]
    )
    
    additional_notes: Optional[str] = Field(
        None,
        max_length=500,
        description="Optional extra details (max 500 characters)",
        examples=["Started yesterday evening", "Getting worse"]
    )
    
    @field_validator("symptoms")
    @classmethod
    def validate_symptoms_not_empty(cls, v: List[str]) -> List[str]:
        """Ensure all symptom strings are non-empty."""
        if not v:
            raise ValueError("symptoms list cannot be empty")
        
        non_empty = [s.strip() for s in v if s.strip()]
        if not non_empty:
            raise ValueError("symptoms list contains only empty strings")
        
        if len(non_empty) > 10:
            raise ValueError("maximum 10 symptoms allowed")
        
        return non_empty
    
    @field_validator("additional_notes")
    @classmethod
    def validate_notes_length(cls, v: Optional[str]) -> Optional[str]:
        """Validate additional notes length."""
        if v is not None and len(v) > 500:
            raise ValueError("additional_notes must be 500 characters or less")
        return v


class SeverityResponse(BaseModel):
    """
    Response model for symptom severity assessment.
    
    Returns severity level, reasoning, recommendations, and emergency flag.
    If URGENT, includes emergency contact numbers.
    
    Attributes:
        severity: Classification (MILD, MODERATE, URGENT)
        reasoning: Explanation of severity assessment
        recommendations: List of actionable advice (1-5 items)
        emergency_flag: True if immediate medical attention required
        emergency_contacts: Phone numbers for emergencies (only if URGENT)
        timestamp: When assessment was performed (ISO 8601 format)
    
    Example (URGENT):
        {
            "severity": "URGENT",
            "reasoning": "Chest pain combined with breathing difficulty...",
            "recommendations": [
                "🚨 Call 102 (Ambulance) or 108 (Emergency) IMMEDIATELY",
                "Do not drive yourself - wait for ambulance",
                "Sit upright, loosen tight clothing"
            ],
            "emergency_flag": true,
            "emergency_contacts": ["102", "108"],
            "timestamp": "2025-11-22T10:36:00Z"
        }
    
    Example (MILD):
        {
            "severity": "MILD",
            "reasoning": "Common cold symptoms - typically resolve in 5-7 days",
            "recommendations": [
                "Rest and get adequate sleep (7-8 hours)",
                "Drink warm fluids (ginger tea, warm water with honey)",
                "Steam inhalation 2-3 times daily"
            ],
            "emergency_flag": false,
            "emergency_contacts": null,
            "timestamp": "2025-11-22T10:36:00Z"
        }
    """
    severity: SeverityLevel = Field(
        ...,
        description="Severity classification (MILD, MODERATE, URGENT)"
    )
    
    reasoning: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Explanation of why this severity was assigned"
    )
    
    recommendations: List[str] = Field(
        ...,
        min_length=1,
        max_length=5,
        description="Actionable advice (1-5 items)"
    )
    
    emergency_flag: bool = Field(
        ...,
        description="True if immediate medical attention required"
    )
    
    emergency_contacts: Optional[List[str]] = Field(
        None,
        description="Emergency phone numbers (only if URGENT)",
        examples=[["102", "108"]]
    )
    
    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat() + "Z",
        description="Assessment timestamp (ISO 8601 format)"
    )
    
    @field_validator("emergency_contacts")
    @classmethod
    def validate_emergency_contacts_consistency(cls, v: Optional[List[str]], info) -> Optional[List[str]]:
        """
        Ensure emergency_contacts is provided only for URGENT cases.
        
        Note: This validator runs before severity field is set, so we can't
        enforce strict consistency here. The business logic in the route
        should handle this.
        """
        return v
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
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
                },
                {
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
            ]
        }
    }
