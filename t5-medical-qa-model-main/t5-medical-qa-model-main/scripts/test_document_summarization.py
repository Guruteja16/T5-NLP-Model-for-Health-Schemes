#!/usr/bin/env python3
"""
Test Document Summarization Endpoint (TASK-063 to TASK-065)

Tests the POST /documents/summarize endpoint with various scenarios:
1. Valid blood test report - should extract findings and medications
2. Invalid file format (.pdf) - should return 400 error
3. File too large (>50K chars) - should return 400 error
4. Empty file - should return 400 error

Usage:
    python scripts/test_document_summarization.py
    
Prerequisites:
    - API server running on http://localhost:8000
    - Test blood report in data/test_blood_report.txt
"""

import json
import sys
from pathlib import Path

import requests

# Configuration
API_BASE_URL = "http://localhost:8000"
TEST_FILE = Path(__file__).parent.parent / "data" / "test_blood_report.txt"


def test_valid_blood_report():
    """Test 1: Valid blood test report should extract findings and medications."""
    print("\n" + "="*80)
    print("TEST 1: Valid Blood Test Report")
    print("="*80)
    
    # Read test file
    with open(TEST_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Send request
    response = requests.post(
        f"{API_BASE_URL}/documents/summarize",
        json={
            "file_name": "blood_test_report.txt",
            "file_content": content
        }
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        
        print(f"\n✅ SUCCESS - Document summarized")
        print(f"\n📊 Key Findings ({len(data['key_findings'])}):")
        for finding in data['key_findings'][:5]:  # Show first 5
            print(f"  • {finding['test_name']}: {finding['value']} "
                  f"(Range: {finding['reference_range']}) - {finding['interpretation']}")
        
        print(f"\n💊 Medications ({len(data['medications'])}):")
        for med in data['medications']:
            duration = f" for {med['duration']}" if med['duration'] else ""
            print(f"  • {med['name']} {med['dosage']} - {med['frequency']}{duration}")
        
        print(f"\n📝 Recommendations ({len(data['recommendations'])}):")
        for rec in data['recommendations'][:3]:  # Show first 3
            print(f"  • {rec}")
        
        print(f"\n📄 Summary:")
        print(f"  {data['summary_text'][:200]}...")
        
        print(f"\n📈 Confidence: {data['confidence']}")
        print(f"⏱️  Generated: {data['generation_timestamp']}")
        
        # Acceptance criteria checks
        print("\n🔍 ACCEPTANCE CRITERIA:")
        has_cholesterol = any('cholesterol' in f['test_name'].lower() for f in data['key_findings'])
        has_medication = len(data['medications']) > 0
        
        print(f"  {'✅' if has_cholesterol else '❌'} Extracts cholesterol levels")
        print(f"  {'✅' if has_medication else '❌'} Extracts prescribed medication")
        
        if has_cholesterol and has_medication:
            print("\n🎉 TEST PASSED - All acceptance criteria met!")
            return True
        else:
            print("\n❌ TEST FAILED - Some acceptance criteria not met")
            return False
    else:
        print(f"\n❌ FAILED - Status {response.status_code}")
        print(f"Error: {response.json()}")
        return False


def test_invalid_file_format():
    """Test 2: Invalid file format (.pdf) should return 400/422 error."""
    print("\n" + "="*80)
    print("TEST 2: Invalid File Format (.pdf)")
    print("="*80)
    
    response = requests.post(
        f"{API_BASE_URL}/documents/summarize",
        json={
            "file_name": "report.pdf",
            "file_content": "Some PDF content"
        }
    )
    
    print(f"Status Code: {response.status_code}")
    
    # Accept both 400 (custom error) and 422 (Pydantic validation error)
    if response.status_code in [400, 422]:
        error = response.json()
        error_text = str(error).lower()
        
        print(f"\n✅ EXPECTED ERROR - Validation failed")
        print(f"Error: {error}")
        
        # Check error message mentions .txt or file format
        if '.txt' in error_text or 'file' in error_text or 'format' in error_text:
            print("🎉 TEST PASSED - File format validation working")
            return True
        else:
            print("⚠️  TEST PASSED - Rejected but error message could be clearer")
            return True
    else:
        print(f"\n❌ TEST FAILED - Expected 400/422, got {response.status_code}")
        return False


def test_file_too_large():
    """Test 3: File >50K chars should return 400 error."""
    print("\n" + "="*80)
    print("TEST 3: File Too Large (>50K chars)")
    print("="*80)
    
    # Create 60K character content
    large_content = "A" * 60000
    
    response = requests.post(
        f"{API_BASE_URL}/documents/summarize",
        json={
            "file_name": "huge_report.txt",
            "file_content": large_content
        }
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 422 or response.status_code == 400:
        error = response.json()
        print(f"\n✅ EXPECTED ERROR - Validation failed")
        print(f"Error: {error.get('detail', 'Validation error')}")
        
        # Check error mentions size limit
        error_str = str(error)
        if '50000' in error_str or '50K' in error_str or 'large' in error_str.lower():
            print("🎉 TEST PASSED - Correct size validation")
            return True
        else:
            print("⚠️  TEST PASSED - Rejected but unclear error message")
            return True
    else:
        print(f"\n❌ TEST FAILED - Expected 400/422, got {response.status_code}")
        return False


def test_empty_file():
    """Test 4: Empty file should return 400 error."""
    print("\n" + "="*80)
    print("TEST 4: Empty File Content")
    print("="*80)
    
    response = requests.post(
        f"{API_BASE_URL}/documents/summarize",
        json={
            "file_name": "empty.txt",
            "file_content": ""
        }
    )
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 422 or response.status_code == 400:
        error = response.json()
        print(f"\n✅ EXPECTED ERROR - Validation failed")
        print(f"Error: {error.get('detail', 'Validation error')}")
        print("🎉 TEST PASSED - Empty files rejected")
        return True
    else:
        print(f"\n❌ TEST FAILED - Expected 400/422, got {response.status_code}")
        return False


def main():
    """Run all tests."""
    print("\n" + "🏥"*40)
    print("DOCUMENT SUMMARIZATION ENDPOINT TESTS")
    print("Testing POST /documents/summarize")
    print("🏥"*40)
    
    # Check if test file exists
    if not TEST_FILE.exists():
        print(f"\n❌ ERROR: Test file not found: {TEST_FILE}")
        print("Please create data/test_blood_report.txt first")
        sys.exit(1)
    
    # Check if API is running
    try:
        health_response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if health_response.status_code != 200:
            print(f"\n⚠️  WARNING: API health check returned {health_response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"\n❌ ERROR: Cannot connect to API at {API_BASE_URL}")
        print(f"Error: {e}")
        print("\nPlease start the API server first:")
        print("  uvicorn src.api.main:app --reload --host 127.0.0.1 --port 8000")
        sys.exit(1)
    
    # Run tests
    results = []
    
    try:
        results.append(("Valid Blood Report", test_valid_blood_report()))
        results.append(("Invalid File Format", test_invalid_file_format()))
        results.append(("File Too Large", test_file_too_large()))
        results.append(("Empty File", test_empty_file()))
    except Exception as e:
        print(f"\n❌ TEST SUITE ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status} - {test_name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 ALL TESTS PASSED! 🎉")
        print("\nUser Story 4 (Document Summarization) is COMPLETE!")
        print("\nTasks 063-065 are verified:")
        print("  ✅ TASK-063: Pydantic models with validation")
        print("  ✅ TASK-064: POST /documents/summarize endpoint")
        print("  ✅ TASK-065: Extraction and summarization logic")
        sys.exit(0)
    else:
        print("\n❌ SOME TESTS FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()
