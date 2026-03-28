"""
Document Models - General Document Summarization

Pydantic models for general document summarization endpoint.
Validates file format (.txt only), size (<50K chars), and content.

Educational Note:
    Documents may contain sensitive information.
    This implementation processes documents in-memory and discards them
    immediately after summarization to minimize privacy risks.

API Contract Reference:
    See specs/001-healthbuddy-ai/contracts/api.yaml
    POST /documents/summarize endpoint
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class DocumentRequest(BaseModel):
    """
    Document upload request for general-purpose summarization.
    
    Attributes:
        file_name: Original filename (must be .txt)
        file_content: Text content of document (10-50K chars)
    
    Validation:
        - file_name must end with ".txt"
        - file_content must be between 10 and 50,000 characters
        - file_content must contain valid text (not binary)
    
    Example:
        {
            "file_name": "test_report.txt",
            "file_content": "Test Results\\nDate: 2025-11-15\\n..."
        }
    """
    
    file_name: str = Field(
        ...,
        min_length=5,
        max_length=255,
        description="Original filename with .txt extension",
        examples=["blood_test_report.txt", "lab_results.txt"]
    )
    
    file_content: str = Field(
        ...,
        min_length=10,
        max_length=50000,
        description="Text content of the medical document (max 5MB text)",
        examples=["Patient Name: John Doe\nTest Date: 2025-11-15\nHemoglobin: 12.5 g/dL..."]
    )
    
    @field_validator('file_name')
    @classmethod
    def validate_file_extension(cls, v: str) -> str:
        """
        Validate that file_name ends with .txt.
        
        This prevents users from uploading unsupported formats like .pdf, .docx, .jpg.
        
        Args:
            v: File name string
            
        Returns:
            Validated file name
            
        Raises:
            ValueError: If file extension is not .txt
        """
        if not v.lower().endswith('.txt'):
            raise ValueError(
                "Only .txt files are supported. "
                "PDF, DOCX, and image files cannot be processed. "
                "Please convert your document to plain text format."
            )
        return v
    
    @field_validator('file_content')
    @classmethod
    def validate_text_content(cls, v: str) -> str:
        """
        Validate that file_content is valid text (not binary).
        
        Detects binary files by checking for null bytes and excessive
        non-printable characters.
        
        Args:
            v: File content string
            
        Returns:
            Validated content
            
        Raises:
            ValueError: If content appears to be binary
        """
        # Check for null bytes (binary file indicator)
        if '\x00' in v:
            raise ValueError(
                "File appears to be binary. Only plain text files are supported."
            )
        
        # Check for excessive non-printable characters (>10% is suspicious)
        printable_count = sum(1 for c in v if c.isprintable() or c in '\n\r\t ')
        if len(v) > 0 and (printable_count / len(v)) < 0.9:
            raise ValueError(
                "File contains invalid characters. Please ensure it's plain text."
            )
        
        return v


class InterpretationEnum(str, Enum):
    """
    Medical test result interpretation categories.
    
    Values:
        Normal: Within reference range
        High: Above reference range
        Low: Below reference range
        Critical: Dangerously high/low, requires immediate attention
    """
    NORMAL = "Normal"
    HIGH = "High"
    LOW = "Low"
    CRITICAL = "Critical"


class Finding(BaseModel):
    """
    Single test finding or metric from document.
    
    Represents a test result or measurement with its value, reference range,
    and interpretation.
    
    Attributes:
        test_name: Name of the test or metric (e.g., "Hemoglobin", "Blood Sugar")
        value: Measured value with unit (e.g., "12.5 g/dL", "150 mg/dL")
        reference_range: Normal/expected range for this metric (e.g., "12-16 g/dL")
        interpretation: Significance level (Normal/High/Low/Critical)
    
    Example:
        {
            "test_name": "Hemoglobin",
            "value": "12.5 g/dL",
            "reference_range": "12-16 g/dL",
            "interpretation": "Normal"
        }
    """
    
    test_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Name of the medical test",
        examples=["Hemoglobin", "Total Cholesterol", "Blood Sugar"]
    )
    
    value: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Test result value with unit",
        examples=["12.5 g/dL", "220 mg/dL", "98.6°F"]
    )
    
    reference_range: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Normal reference range for this test",
        examples=["12-16 g/dL", "<200 mg/dL", "97-99°F"]
    )
    
    interpretation: InterpretationEnum = Field(
        ...,
        description="Clinical interpretation of the result"
    )


class Medication(BaseModel):
    """
    Prescribed medication information from document.
    
    Extracts medication name, dosage, frequency, and duration
    from doctor's prescriptions or recommendations.
    
    Attributes:
        name: Medication name (generic or brand)
        dosage: Amount per dose (e.g., "10mg", "500mg")
        frequency: How often to take (e.g., "Once daily", "Twice daily")
        duration: Treatment duration (e.g., "3 months", "Until symptoms resolve")
    
    Example:
        {
            "name": "Atorvastatin",
            "dosage": "10mg",
            "frequency": "Once daily",
            "duration": "3 months"
        }
    """
    
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Medication name (generic or brand)",
        examples=["Atorvastatin", "Paracetamol", "Metformin"]
    )
    
    dosage: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Dosage amount (e.g., '10mg', '2 tablets')",
        examples=["10mg", "500mg", "2 tablets"]
    )
    
    frequency: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Frequency of administration",
        examples=["Once daily", "Twice daily", "Every 8 hours", "As needed"]
    )
    
    duration: Optional[str] = Field(
        None,
        max_length=100,
        description="Duration of treatment (optional)",
        examples=["3 months", "Until symptoms resolve", "Ongoing"]
    )


class SummaryResponse(BaseModel):
    """
    Document summarization result with extracted information.
    
    Contains extracted key findings, medications, recommendations,
    and a plain text summary of the document.
    
    Attributes:
        key_findings: List of test results or metrics with interpretations
        medications: List of prescribed medications or treatments
        recommendations: Advice and recommendations from the document
        summary_text: Plain text summary of the document (max 1000 chars)
        generation_timestamp: When summary was generated (ISO 8601)
        confidence: Model confidence score (0-1, optional)
    
    Example:
        {
            "key_findings": [
                {
                    "test_name": "Hemoglobin",
                    "value": "12.5 g/dL",
                    "reference_range": "12-16 g/dL",
                    "interpretation": "Normal"
                }
            ],
            "medications": [
                {
                    "name": "Atorvastatin",
                    "dosage": "10mg",
                    "frequency": "Once daily",
                    "duration": "3 months"
                }
            ],
            "recommendations": [
                "Follow recommended dietary guidelines",
                "Exercise 30 minutes daily"
            ],
            "summary_text": "Test results show normal metrics with some recommendations...",
            "generation_timestamp": "2025-11-22T10:45:03Z",
            "confidence": 0.92
        }
    """
    
    key_findings: List[Finding] = Field(
        ...,
        min_length=1,
        description="List of test findings or metrics extracted from document"
    )
    
    medications: List[Medication] = Field(
        default_factory=list,
        description="List of prescribed medications or treatments (empty if none found)"
    )
    
    recommendations: List[str] = Field(
        default_factory=list,
        max_length=10,
        description="Recommendations and advice from the document"
    )
    
    summary_text: str = Field(
        ...,
        min_length=10,
        max_length=1000,
        description="Plain text summary of the document"
    )
    
    generation_timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat() + "Z",
        description="ISO 8601 timestamp when summary was generated"
    )
    
    confidence: Optional[float] = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Model confidence score (0-1) for extraction accuracy"
    )
    
    class Config:
        """Pydantic model configuration."""
        json_schema_extra = {
            "example": {
                "key_findings": [
                    {
                        "test_name": "Hemoglobin",
                        "value": "12.5 g/dL",
                        "reference_range": "12-16 g/dL",
                        "interpretation": "Normal"
                    },
                    {
                        "test_name": "Total Cholesterol",
                        "value": "220 mg/dL",
                        "reference_range": "<200 mg/dL",
                        "interpretation": "High"
                    }
                ],
                "medications": [
                    {
                        "name": "Atorvastatin",
                        "dosage": "10mg",
                        "frequency": "Once daily",
                        "duration": "3 months"
                    }
                ],
                "recommendations": [
                    "Follow low-fat diet and reduce saturated fats",
                    "Exercise 30 minutes daily",
                    "Recheck lipid panel after 3 months"
                ],
                "summary_text": (
                    "Blood test shows normal blood count but elevated cholesterol levels. "
                    "Total cholesterol (220 mg/dL) and LDL (145 mg/dL) are above optimal range. "
                    "Doctor prescribed Atorvastatin 10mg daily and recommends lifestyle changes."
                ),
                "generation_timestamp": "2025-11-22T10:45:03Z",
                "confidence": 0.92
            }
        }
