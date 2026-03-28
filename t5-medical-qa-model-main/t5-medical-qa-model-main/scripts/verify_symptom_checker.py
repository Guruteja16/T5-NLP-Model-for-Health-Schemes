#!/usr/bin/env python3
"""
Verification script for User Story 3: Symptom Checker

Tests all acceptance criteria for TASK-059 through TASK-062.
"""

import json
import requests
from typing import Dict, Any

BASE_URL = "http://127.0.0.1:8000"

def test_endpoint(symptoms: list, expected_severity: str, description: str) -> bool:
    """Test symptom checker endpoint."""
    print(f"\n{'='*80}")
    print(f"TEST: {description}")
    print(f"Symptoms: {symptoms}")
    print(f"Expected Severity: {expected_severity}")
    print('='*80)
    
    try:
        response = requests.post(
            f"{BASE_URL}/symptoms/check",
            json={"symptoms": symptoms},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ FAILED: Expected 200, got {response.status_code}")
            print(f"Response: {response.text}")
            return False
        
        data = response.json()
        
        # Check severity
        actual_severity = data.get("severity")
        if actual_severity != expected_severity:
            print(f"❌ FAILED: Expected severity '{expected_severity}', got '{actual_severity}'")
            return False
        
        print(f"✅ Severity: {actual_severity}")
        
        # Check required fields
        required_fields = ["severity", "reasoning", "recommendations", "emergency_flag", "timestamp"]
        for field in required_fields:
            if field not in data:
                print(f"❌ FAILED: Missing required field '{field}'")
                return False
        
        # Check emergency contacts for URGENT
        if expected_severity == "URGENT":
            if data.get("emergency_flag") != True:
                print(f"❌ FAILED: emergency_flag should be True for URGENT")
                return False
            
            emergency_contacts = data.get("emergency_contacts")
            if not emergency_contacts or set(emergency_contacts) != {"102", "108"}:
                print(f"❌ FAILED: emergency_contacts should be ['102', '108'] for URGENT, got {emergency_contacts}")
                return False
            
            print(f"✅ Emergency Contacts: {emergency_contacts}")
            print(f"✅ Emergency Flag: {data['emergency_flag']}")
        
        else:
            if data.get("emergency_flag") != False:
                print(f"❌ FAILED: emergency_flag should be False for {expected_severity}")
                return False
            
            if data.get("emergency_contacts") is not None:
                print(f"❌ FAILED: emergency_contacts should be null for {expected_severity}")
                return False
        
        print(f"✅ Reasoning: {data['reasoning'][:80]}...")
        print(f"✅ Recommendations ({len(data['recommendations'])} items):")
        for i, rec in enumerate(data['recommendations'][:3], 1):
            print(f"   {i}. {rec[:70]}...")
        
        print(f"\n✅ PASSED: {description}")
        return True
    
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def test_validation() -> bool:
    """Test input validation."""
    print(f"\n{'='*80}")
    print(f"TEST: Validation - Empty symptoms list")
    print('='*80)
    
    try:
        response = requests.post(
            f"{BASE_URL}/symptoms/check",
            json={"symptoms": []},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 422:  # FastAPI uses 422 for validation errors
            print(f"❌ FAILED: Expected 422, got {response.status_code}")
            return False
        
        print(f"✅ PASSED: Validation correctly rejects empty symptoms list")
        return True
    
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False


def main():
    """Run all verification tests."""
    print("\n" + "="*80)
    print("USER STORY 3 VERIFICATION: Symptom Checker")
    print("="*80)
    
    tests = [
        # Acceptance Criterion 1: MODERATE for ["Fever", "Cough"]
        (["Fever", "Cough"], "MODERATE", "AC1: Fever and Cough → MODERATE"),
        
        # Acceptance Criterion 2: URGENT for ["Chest pain"]
        (["Chest pain"], "URGENT", "AC2: Chest pain → URGENT with emergency contacts"),
        
        # Acceptance Criterion 3: MILD for ["Mild headache"]
        (["Mild headache"], "MILD", "AC3: Mild headache → MILD"),
        
        # Additional test: Mixed symptoms (URGENT overrides)
        (["Mild headache", "Chest pain"], "URGENT", "Mixed symptoms (URGENT overrides)"),
        
        # Additional test: Pure MILD
        (["Fatigue", "Common cold"], "MILD", "Multiple MILD symptoms"),
    ]
    
    passed = 0
    failed = 0
    
    for symptoms, expected_severity, description in tests:
        if test_endpoint(symptoms, expected_severity, description):
            passed += 1
        else:
            failed += 1
    
    # Test validation
    if test_validation():
        passed += 1
    else:
        failed += 1
    
    # Summary
    print("\n" + "="*80)
    print("VERIFICATION SUMMARY")
    print("="*80)
    print(f"Total Tests: {passed + failed}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! User Story 3 implementation is complete.")
        print("\nAcceptance Criteria Status:")
        print("  ✅ AC1: POST /symptoms/check with ['Fever', 'Cough'] returns MODERATE")
        print("  ✅ AC2: POST with ['Chest pain'] returns URGENT with emergency contacts ['102', '108']")
        print("  ✅ AC3: POST with ['Mild headache'] returns MILD")
        return 0
    else:
        print(f"\n❌ {failed} test(s) failed. Please review the implementation.")
        return 1


if __name__ == "__main__":
    exit(main())
