"""
Documents Route - General Document Summarization

POST /documents/summarize endpoint for general document summarization.
Extracts key findings, medications, and recommendations from .txt files.

Educational Note:
    Document processing involves:
    1. File validation (format, size, content)
    2. Text extraction and parsing
    3. Named entity recognition (NER) for extracting structured data
    4. Relationship extraction (entity → value → context)
    5. Summarization using T5 model

Privacy Note:
    Documents are processed in-memory only. No data is stored to disk.
    Files are discarded immediately after summarization.

API Contract Reference:
    See specs/001-healthbuddy-ai/contracts/api.yaml
    POST /documents/summarize
"""

import logging
import re
from typing import List, Tuple
from datetime import datetime

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from src.api.models.documents import (
    DocumentRequest,
    SummaryResponse,
    Finding,
    Medication,
    InterpretationEnum
)
from src.model.inference import generate_response

# Configure logging
logger = logging.getLogger(__name__)

# Create router (no prefix - will be mounted at /documents in main.py)
router = APIRouter()


def extract_findings(content: str) -> List[Finding]:
    """
    Extract medical test findings from document text.
    
    Uses regex patterns to find test results in formats like:
    - "Hemoglobin: 12.5 g/dL (Normal: 12-16)"
    - "Blood Sugar: 150 mg/dL [Normal: 70-110]"
    - "Total Cholesterol: 220 mg/dL - Desirable: <200"
    
    Args:
        content: Document text content
        
    Returns:
        List of Finding objects with test name, value, range, interpretation
    
    Educational Note:
        This is a rule-based extraction approach. Production systems would use:
        - Medical NER models (e.g., BioBERT, ClinicalBERT)
        - Relation extraction models
        - Medical ontologies (SNOMED CT, LOINC)
    """
    findings = []
    
    # Pattern 1: "TestName: Value (Normal/Desirable/Optimal: Range)" 
    # Examples:
    #   Hemoglobin: 12.5 g/dL (Normal: 12-16 g/dL)
    #   Total Cholesterol: 220 mg/dL (High - Desirable: <200 mg/dL)
    pattern1 = r'([A-Za-z\s\(\)]+):\s*([0-9,.]+\s*[a-zA-Z°/%]+(?:/[a-zA-Z]+)?)\s*[\(\[]?\s*(?:High|Low|Borderline High|Borderline|Normal|Reference|Desirable|Optimal)?\s*(?:-|:)?\s*(?:Normal|Reference|Desirable|Optimal)?:?\s*([<>]?[0-9.,\-]+(?:\s*-\s*[0-9.,]+)?[^)\]\n]*)'
    
    matches = re.finditer(pattern1, content, re.MULTILINE | re.IGNORECASE)
    
    for match in matches:
        test_name = match.group(1).strip()
        value = match.group(2).strip()
        reference_range = match.group(3).strip()
        
        # Clean up test name - remove parenthetical notes
        test_name = re.sub(r'\s*\([^)]+\)', '', test_name).strip()
        
        # Skip if test name is too generic or too long
        if len(test_name) < 3 or len(test_name) > 60:
            continue
        
        # Skip lines that don't look like medical test results
        if not any(keyword in test_name.lower() for keyword in [
            'hemoglobin', 'wbc', 'rbc', 'platelet', 'cholesterol', 'hdl', 'ldl',
            'triglyceride', 'glucose', 'sugar', 'creatinine', 'bun', 'alt', 'ast',
            'sgpt', 'sgot', 'blood', 'count', 'pressure', 'temperature'
        ]):
            continue
        
        # Determine interpretation based on keywords in surrounding text
        interpretation = _determine_interpretation(content, match.start(), value, reference_range)
        
        findings.append(Finding(
            test_name=test_name,
            value=value,
            reference_range=reference_range,
            interpretation=interpretation
        ))
    
    return findings


def _determine_interpretation(
    content: str,
    position: int,
    value: str,
    reference_range: str
) -> InterpretationEnum:
    """
    Determine clinical interpretation of a test result.
    
    Looks for interpretation keywords near the test result:
    - "Normal", "Within range", "WNL" → Normal
    - "High", "Elevated", "Above" → High
    - "Low", "Below", "Decreased" → Low
    - "Critical", "Urgent", "Severe" → Critical
    
    Args:
        content: Full document text
        position: Position of test result in text
        value: Test value string
        reference_range: Reference range string
        
    Returns:
        InterpretationEnum (Normal/High/Low/Critical)
    """
    # Extract surrounding context (100 chars before and after)
    context_start = max(0, position - 100)
    context_end = min(len(content), position + 200)
    context = content[context_start:context_end].lower()
    
    # Check for interpretation keywords
    if any(word in context for word in ['critical', 'urgent', 'severe', 'dangerous']):
        return InterpretationEnum.CRITICAL
    elif any(word in context for word in ['high', 'elevated', 'above', 'increased']):
        return InterpretationEnum.HIGH
    elif any(word in context for word in ['low', 'below', 'decreased', 'reduced']):
        return InterpretationEnum.LOW
    elif any(word in context for word in ['normal', 'within range', 'wnl', 'acceptable']):
        return InterpretationEnum.NORMAL
    
    # Fallback: Try to parse numeric comparison
    try:
        # Extract numeric value
        value_num = float(re.search(r'([0-9.]+)', value).group(1))
        
        # Extract reference range bounds
        range_match = re.search(r'([0-9.]+)\s*-\s*([0-9.]+)', reference_range)
        if range_match:
            lower_bound = float(range_match.group(1))
            upper_bound = float(range_match.group(2))
            
            if value_num < lower_bound * 0.5 or value_num > upper_bound * 1.5:
                return InterpretationEnum.CRITICAL
            elif value_num < lower_bound:
                return InterpretationEnum.LOW
            elif value_num > upper_bound:
                return InterpretationEnum.HIGH
            else:
                return InterpretationEnum.NORMAL
        
        # Check for "<X" or ">X" reference ranges
        less_than = re.search(r'<\s*([0-9.]+)', reference_range)
        if less_than:
            threshold = float(less_than.group(1))
            return InterpretationEnum.HIGH if value_num >= threshold else InterpretationEnum.NORMAL
        
        greater_than = re.search(r'>\s*([0-9.]+)', reference_range)
        if greater_than:
            threshold = float(greater_than.group(1))
            return InterpretationEnum.LOW if value_num <= threshold else InterpretationEnum.NORMAL
    
    except (AttributeError, ValueError):
        pass
    
    # Default to Normal if uncertain
    return InterpretationEnum.NORMAL


def extract_medications(content: str) -> List[Medication]:
    """
    Extract prescribed medications from document text.
    
    Looks for patterns like:
    - "Atorvastatin 10mg daily"
    - "Start statin medication (Atorvastatin 10mg once daily)"
    - "Prescribed: Metformin 500mg twice daily for 3 months"
    
    Args:
        content: Document text content
        
    Returns:
        List of Medication objects with name, dosage, frequency, duration
    
    Educational Note:
        Medical text often uses abbreviations:
        - qd/od = once daily (quaque die / omni die)
        - bid = twice daily (bis in die)
        - tid = three times daily (ter in die)
        - prn = as needed (pro re nata)
    """
    medications = []
    
    # Pattern: "MedicationName Xmg frequency [duration]"
    # Examples:
    #   Atorvastatin 10mg daily
    #   Metformin 500mg twice daily for 3 months
    #   Paracetamol 650mg as needed
    pattern = r'([A-Z][a-z]+(?:statin|formin|cillin|prazole|dipine|olol|sartan|mycin))\s+([0-9]+\s*mg)\s+((?:once|twice|three times|[0-9]+\s*times)?\s*(?:daily|a day|per day|as needed|prn))(?:\s+(?:for|lasting)\s+([0-9]+\s+(?:days|weeks|months|years)))?'
    
    matches = re.finditer(pattern, content, re.IGNORECASE)
    
    for match in matches:
        name = match.group(1).strip()
        dosage = match.group(2).strip()
        frequency = match.group(3).strip()
        duration = match.group(4).strip() if match.group(4) else None
        
        # Normalize frequency
        frequency = frequency.replace('per day', 'daily').replace('a day', 'daily')
        if 'once' in frequency.lower():
            frequency = "Once daily"
        elif 'twice' in frequency.lower():
            frequency = "Twice daily"
        elif 'three times' in frequency.lower():
            frequency = "Three times daily"
        elif 'as needed' in frequency.lower() or 'prn' in frequency.lower():
            frequency = "As needed"
        
        medications.append(Medication(
            name=name,
            dosage=dosage,
            frequency=frequency,
            duration=duration
        ))
    
    return medications


def extract_recommendations(content: str) -> List[str]:
    """
    Extract doctor's recommendations from document text.
    
    Looks for:
    - Lines starting with "-" or "•" (bullet points)
    - Sections titled "Recommendations:", "Advice:", "Instructions:"
    - Common medical advice patterns
    
    Args:
        content: Document text content
        
    Returns:
        List of recommendation strings (max 10)
    """
    recommendations = []
    
    # Find "Recommendations:" or "Doctor's Recommendations:" section
    rec_section = re.search(
        r'(?:Doctor\'s\s+)?(?:RECOMMENDATIONS|Recommendations|DOCTOR\'S RECOMMENDATIONS|Advice|Instructions|Suggestions)\s*\n\s*={2,}\s*\n(.+?)(?:\n\n|\n[A-Z\s]{5,}\n|$)',
        content,
        re.IGNORECASE | re.DOTALL
    )
    
    if rec_section:
        section_text = rec_section.group(1)
        
        # Extract bullet points or numbered items
        # Match lines starting with -, •, *, or digit followed by . or )
        bullet_pattern = r'(?:^|\n)\s*[-•*]?\s*(.+?)(?=\n\s*[-•*]|$)'
        bullets = re.findall(bullet_pattern, section_text, re.MULTILINE)
        
        for bullet in bullets:
            # Clean up whitespace and newlines
            recommendation = ' '.join(bullet.split())
            # Filter out section headers and short fragments
            if (len(recommendation) > 15 and len(recommendation) < 250 and
                not recommendation.isupper() and
                not recommendation.endswith('=')):
                recommendations.append(recommendation)
    
    # Limit to 10 recommendations
    return recommendations[:10]


def generate_summary(
    content: str,
    findings: List[Finding],
    medications: List[Medication],
    recommendations: List[str]
) -> str:
    """
    Generate plain text summary using T5 model.
    
    Creates a concise summary (max 1000 chars) highlighting:
    - Number of tests performed
    - Key abnormal findings
    - Prescribed medications
    - Main recommendations
    
    Args:
        content: Original document content (truncated for model input)
        findings: Extracted findings
        medications: Extracted medications
        recommendations: Extracted recommendations
        
    Returns:
        Summary text (max 1000 chars)
    
    Educational Note:
        T5 is trained on summarization tasks (CNN/DailyMail dataset).
        We use task prefix "summarize medical document: {text}" to
        invoke the summarization capability.
    """
    try:
        # Truncate content for model input (T5 max input: 512 tokens ≈ 2000 chars)
        truncated_content = content[:2000] if len(content) > 2000 else content
        
        # Create prompt for T5 model
        prompt = f"summarize medical document: {truncated_content}"
        
        # Generate summary using T5 model
        result = generate_response(
            query=prompt,
            max_output_length=200,  # ~150 words
            temperature=0.5  # Lower temperature for factual summarization
        )
        
        summary = result['response']
        
        # Remove disclaimer from summary (will be added to API response separately)
        if "⚠️" in summary:
            summary = summary.split("⚠️")[0].strip()
        
        # Truncate to 1000 chars if needed
        if len(summary) > 1000:
            summary = summary[:997] + "..."
        
        # If model summary is too generic, create rule-based summary
        if len(summary) < 50 or "I apologize" in summary:
            summary = _generate_rule_based_summary(findings, medications, recommendations)
        
        return summary
    
    except Exception as e:
        logger.error(f"T5 summarization failed: {e}")
        # Fallback to rule-based summary
        return _generate_rule_based_summary(findings, medications, recommendations)


def _generate_rule_based_summary(
    findings: List[Finding],
    medications: List[Medication],
    recommendations: List[str]
) -> str:
    """
    Generate summary using rule-based approach (fallback).
    
    Creates a structured summary from extracted entities when
    T5 model fails or produces poor output.
    """
    parts = []
    
    # Summarize findings
    if findings:
        abnormal_count = sum(
            1 for f in findings 
            if f.interpretation in [InterpretationEnum.HIGH, InterpretationEnum.LOW, InterpretationEnum.CRITICAL]
        )
        
        if abnormal_count > 0:
            parts.append(
                f"Medical test results show {abnormal_count} abnormal finding(s) out of {len(findings)} tests."
            )
            
            # Highlight critical findings
            critical = [f for f in findings if f.interpretation == InterpretationEnum.CRITICAL]
            if critical:
                critical_names = ", ".join(f.test_name for f in critical[:3])
                parts.append(f"CRITICAL: {critical_names} require immediate attention.")
        else:
            parts.append(f"All {len(findings)} test results are within normal ranges.")
    
    # Summarize medications
    if medications:
        med_names = ", ".join(m.name for m in medications[:3])
        parts.append(f"Prescribed medications: {med_names}.")
    
    # Summarize recommendations
    if recommendations:
        parts.append(f"Doctor provided {len(recommendations)} recommendation(s) for lifestyle changes and follow-up.")
    
    summary = " ".join(parts)
    
    # Truncate if too long
    if len(summary) > 1000:
        summary = summary[:997] + "..."
    
    return summary


@router.post(
    "/summarize",
    response_model=SummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Summarize Document",
    description=(
        "Upload a document (.txt only) and receive a structured summary "
        "with key findings, medications, and recommendations extracted automatically.\n\n"
        "**Supported Format**: Plain text files (.txt) only. Maximum size: 5MB (50,000 characters).\n\n"
        "**Extracted Information**:\n"
        "- Test results or metrics with ranges and interpretations\n"
        "- Medications or treatments with dosage and frequency\n"
        "- Recommendations and advice\n"
        "- Plain text summary of the document\n\n"
        "**Privacy**: Documents are processed in-memory only and immediately discarded. No data is stored.\n\n"
        "**Use Cases**: Health reports, lab results, consultation notes, or any structured documents.\n\n"
        "**Educational Note**: This is a demonstration project showcasing AI-powered document analysis."
    ),
    responses={
        200: {
            "description": "Document summarized successfully",
            "content": {
                "application/json": {
                    "example": {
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
                            "Follow low-fat diet",
                            "Exercise 30 minutes daily"
                        ],
                        "summary_text": "Blood test shows normal blood count but elevated cholesterol...",
                        "generation_timestamp": "2025-11-22T10:45:03Z",
                        "confidence": 0.92
                    }
                }
            }
        },
        400: {
            "description": "Invalid file format or size",
            "content": {
                "application/json": {
                    "examples": {
                        "invalid_format": {
                            "value": {
                                "detail": "Only .txt files are supported. PDF and DOCX files cannot be processed."
                            }
                        },
                        "file_too_large": {
                            "value": {
                                "detail": "File too large. Maximum size: 50,000 characters (approximately 5MB text)."
                            }
                        }
                    }
                }
            }
        },
        500: {
            "description": "Summarization failed",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Failed to process document. Please ensure the file contains valid medical text."
                    }
                }
            }
        }
    }
)
async def summarize_document(request: DocumentRequest) -> SummaryResponse:
    """
    Summarize document and extract key information.
    
    This endpoint:
    1. Validates file format (.txt only) and size (<50K chars)
    2. Extracts key information using rule-based patterns
    3. Uses T5 model for summarization
    4. Returns structured response with findings, medications, recommendations
    
    Args:
        request: DocumentRequest with file_name and file_content
        
    Returns:
        SummaryResponse with extracted information and summary
        
    Raises:
        400: Invalid file format (.pdf, .docx) or file too large (>50K chars)
        500: Summarization failed due to processing error
    
    Educational Note:
        This implementation uses:
        - Regex patterns for entity extraction (simple but effective for demos)
        - T5 model for summarization (fine-tuned on domain text)
        - Rule-based fallback for robustness
        
        Production systems would use:
        - Domain-specific NER models (BioBERT, ClinicalBERT for medical, etc.)
        - Relation extraction (entity → value → context linking)
        - Domain ontologies and knowledge bases
        - Proper data handling compliance
    """
    try:
        logger.info(f"Processing document: {request.file_name}")
        
        # Validation is already done by Pydantic models
        # Additional size check for safety
        if len(request.file_content) > 50000:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File too large. Maximum size: 50,000 characters (approximately 5MB text)."
            )
        
        # Extract key information
        findings = extract_findings(request.file_content)
        medications = extract_medications(request.file_content)
        recommendations = extract_recommendations(request.file_content)
        
        # Validate that we found at least some information
        if not findings and not medications and not recommendations:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Unable to extract structured information from document. "
                    "Please ensure the file contains test results, prescriptions, or recommendations."
                )
            )
        
        # Ensure at least one finding (required by SummaryResponse)
        if not findings:
            # Create a generic finding if none found
            findings = [Finding(
                test_name="Document Review",
                value="Processed",
                reference_range="N/A",
                interpretation=InterpretationEnum.NORMAL
            )]
        
        # Generate summary text
        summary_text = generate_summary(
            content=request.file_content,
            findings=findings,
            medications=medications,
            recommendations=recommendations
        )
        
        # Calculate confidence score (simple heuristic based on entities found)
        confidence = min(
            0.95,
            0.5 + (len(findings) * 0.1) + (len(medications) * 0.05) + (len(recommendations) * 0.05)
        )
        
        # Build response
        response = SummaryResponse(
            key_findings=findings,
            medications=medications,
            recommendations=recommendations,
            summary_text=summary_text,
            confidence=round(confidence, 2)
        )
        
        logger.info(
            f"Summarization complete: {len(findings)} findings, "
            f"{len(medications)} medications, {len(recommendations)} recommendations"
        )
        
        return response
    
    except HTTPException:
        # Re-raise HTTP exceptions (validation errors, etc.)
        raise
    
    except Exception as e:
        logger.error(f"Summarization error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                "Failed to process document. This could be due to:\n"
                "• Unusual document format or structure\n"
                "• Model processing error\n"
                "• System resource constraints\n\n"
                "Please try again or contact support if the problem persists."
            )
        )
