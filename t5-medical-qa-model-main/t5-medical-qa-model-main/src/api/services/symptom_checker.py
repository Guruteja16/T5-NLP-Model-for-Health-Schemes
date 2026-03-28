"""
HealthBuddy AI - Symptom Checker Service

Business logic for analyzing symptom severity based on rules from symptoms.json.
Determines severity level (MILD/MODERATE/URGENT) and provides recommendations.

User Story 3: Symptom Severity Checker (Priority P2)
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

# Global cache for symptoms data
_symptoms_data: Optional[Dict[str, Any]] = None


def load_symptoms_data(force_reload: bool = False) -> Dict[str, Any]:
    """
    Load symptoms.json from data directory.
    
    Caches the data after first load for performance.
    
    Args:
        force_reload: If True, reload from file even if cached
    
    Returns:
        dict: Symptoms data with categories, keywords, recommendations
    
    Raises:
        FileNotFoundError: If symptoms.json not found
        json.JSONDecodeError: If symptoms.json is invalid JSON
    """
    global _symptoms_data
    
    if _symptoms_data is not None and not force_reload:
        logger.debug("Using cached symptoms data")
        return _symptoms_data
    
    # Find symptoms.json in project root/data/
    project_root = Path(__file__).parent.parent.parent.parent
    symptoms_path = project_root / "data" / "symptoms.json"
    
    if not symptoms_path.exists():
        logger.error(f"symptoms.json not found at: {symptoms_path}")
        raise FileNotFoundError(f"symptoms.json not found at: {symptoms_path}")
    
    logger.info(f"Loading symptoms data from: {symptoms_path}")
    
    with open(symptoms_path, "r", encoding="utf-8") as f:
        _symptoms_data = json.load(f)
    
    logger.info(f"Loaded symptoms data: {_symptoms_data.get('metadata', {}).get('total_symptoms', 0)} total symptoms")
    
    return _symptoms_data


def normalize_symptom(symptom: str) -> str:
    """
    Normalize symptom string for case-insensitive matching.
    
    Args:
        symptom: Raw symptom string from user
    
    Returns:
        str: Normalized symptom (lowercase, trimmed)
    """
    return symptom.strip().lower()


def check_severity(symptoms: List[str]) -> Dict[str, Any]:
    """
    Analyze symptom severity based on rules from symptoms.json.
    
    **Severity Logic:**
    - URGENT: At least one symptom in "urgent" category
    - MODERATE: At least one symptom in "moderate" category (no urgent)
    - MILD: All symptoms in "mild" category
    
    **Emergency Detection:**
    - Checks for exact matches in emergency_keywords list
    - If any emergency keyword found, sets emergency_flag=True
    
    Args:
        symptoms: List of symptom names from user (e.g., ["Fever", "Cough"])
    
    Returns:
        dict: {
            "severity": str ("MILD" | "MODERATE" | "URGENT"),
            "reasoning": str (explanation of assessment),
            "recommendations": List[str] (actionable advice),
            "emergency_flag": bool (True if immediate attention needed),
            "emergency_contacts": Optional[List[str]] (["102", "108"] for URGENT)
        }
    
    Example:
        >>> check_severity(["Chest pain"])
        {
            "severity": "URGENT",
            "reasoning": "Chest pain may indicate cardiac emergency",
            "recommendations": ["🚨 Call 102 IMMEDIATELY", ...],
            "emergency_flag": True,
            "emergency_contacts": ["102", "108"]
        }
    """
    try:
        # Load symptoms data
        data = load_symptoms_data()
        
        # Normalize user symptoms for matching
        normalized_symptoms = [normalize_symptom(s) for s in symptoms]
        
        # Get symptom categories from JSON
        categories = data.get("symptom_categories", {})
        urgent_symptoms = categories.get("urgent", [])
        moderate_symptoms = categories.get("moderate", [])
        mild_symptoms = categories.get("mild", [])
        
        # Get emergency keywords
        emergency_keywords = data.get("emergency_keywords", [])
        
        # Get recommendations for each severity level
        severity_recommendations = data.get("severity_recommendations", {})
        
        # Track matched symptoms by category
        matched_urgent = []
        matched_moderate = []
        matched_mild = []
        emergency_detected = False
        
        # Check each user symptom against categories
        for user_symptom in normalized_symptoms:
            # Check emergency keywords first (exact match)
            if user_symptom in [normalize_symptom(kw) for kw in emergency_keywords]:
                emergency_detected = True
                logger.warning(f"Emergency keyword detected: {user_symptom}")
            
            # Check urgent category
            for symptom_data in urgent_symptoms:
                symptom_name = normalize_symptom(symptom_data.get("name", ""))
                keywords = [normalize_symptom(kw) for kw in symptom_data.get("keywords", [])]
                
                if user_symptom == symptom_name or user_symptom in keywords:
                    matched_urgent.append(symptom_data.get("name", user_symptom))
                    break
            
            # Check moderate category
            for symptom_data in moderate_symptoms:
                symptom_name = normalize_symptom(symptom_data.get("name", ""))
                keywords = [normalize_symptom(kw) for kw in symptom_data.get("keywords", [])]
                
                if user_symptom == symptom_name or user_symptom in keywords:
                    matched_moderate.append(symptom_data.get("name", user_symptom))
                    break
            
            # Check mild category
            for symptom_data in mild_symptoms:
                symptom_name = normalize_symptom(symptom_data.get("name", ""))
                keywords = [normalize_symptom(kw) for kw in symptom_data.get("keywords", [])]
                
                if user_symptom == symptom_name or user_symptom in keywords:
                    matched_mild.append(symptom_data.get("name", user_symptom))
                    break
        
        # Determine severity based on matches
        if matched_urgent or emergency_detected:
            severity = "URGENT"
            reasoning = _build_reasoning(matched_urgent, "urgent")
            recommendations = _get_recommendations(severity_recommendations, "urgent")
            emergency_flag = True
            emergency_contacts = ["102", "108"]
        
        elif matched_moderate:
            severity = "MODERATE"
            reasoning = _build_reasoning(matched_moderate, "moderate")
            recommendations = _get_recommendations(severity_recommendations, "moderate")
            emergency_flag = False
            emergency_contacts = None
        
        else:
            # All symptoms are mild or unrecognized
            severity = "MILD"
            reasoning = _build_reasoning(matched_mild, "mild")
            recommendations = _get_recommendations(severity_recommendations, "mild")
            emergency_flag = False
            emergency_contacts = None
        
        logger.info(f"Severity assessment: {severity} (matched: urgent={len(matched_urgent)}, moderate={len(matched_moderate)}, mild={len(matched_mild)})")
        
        return {
            "severity": severity,
            "reasoning": reasoning,
            "recommendations": recommendations,
            "emergency_flag": emergency_flag,
            "emergency_contacts": emergency_contacts
        }
    
    except FileNotFoundError as e:
        logger.error(f"symptoms.json not found: {e}")
        raise
    
    except Exception as e:
        logger.error(f"Error checking severity: {e}", exc_info=True)
        raise


def _build_reasoning(matched_symptoms: List[str], severity_level: str) -> str:
    """
    Build reasoning explanation for severity assessment.
    
    Args:
        matched_symptoms: List of symptom names that matched this category
        severity_level: "mild", "moderate", or "urgent"
    
    Returns:
        str: Human-readable reasoning explanation
    """
    if severity_level == "urgent":
        if matched_symptoms:
            symptom_list = ", ".join(matched_symptoms)
            return (
                f"{symptom_list} may indicate a serious medical emergency requiring "
                f"immediate attention. Do not delay - call emergency services now."
            )
        else:
            return (
                "Your symptoms match emergency keywords that suggest a serious condition. "
                "Immediate medical attention is required."
            )
    
    elif severity_level == "moderate":
        symptom_list = ", ".join(matched_symptoms) if matched_symptoms else "Your symptoms"
        return (
            f"{symptom_list} indicate a condition that requires medical attention. "
            f"Monitor closely and consult a healthcare provider if symptoms persist "
            f"or worsen within 2-3 days."
        )
    
    else:  # mild
        if matched_symptoms:
            symptom_list = ", ".join(matched_symptoms)
            return (
                f"{symptom_list} are common symptoms that typically resolve with "
                f"home care and rest within 5-7 days."
            )
        else:
            return (
                "Your symptoms appear to be mild and may not match our database exactly. "
                "They typically resolve with home care and rest. Consult a doctor if "
                "symptoms persist beyond 7 days or worsen."
            )


def _get_recommendations(severity_recommendations: Dict[str, Any], severity_level: str) -> List[str]:
    """
    Get recommendations for a severity level from symptoms.json.
    
    Args:
        severity_recommendations: Recommendations dict from symptoms.json
        severity_level: "mild", "moderate", or "urgent"
    
    Returns:
        List[str]: List of recommendation strings (max 5)
    """
    level_data = severity_recommendations.get(severity_level, {})
    general_advice = level_data.get("general_advice", [])
    
    # Take up to 5 recommendations
    return general_advice[:5] if general_advice else [
        "Monitor your symptoms closely",
        "Stay hydrated and get adequate rest",
        "Consult a healthcare provider if symptoms worsen",
        "Follow local health guidelines"
    ]
