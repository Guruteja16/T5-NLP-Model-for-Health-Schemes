"""
Pytest Configuration and Shared Fixtures (TASK-084)

This module provides reusable pytest fixtures for all test files:
1. Mock model fixture - Avoid loading real 300MB model in tests
2. Test data fixtures - Sample health queries, symptoms
3. FastAPI TestClient fixture - For API endpoint testing
4. Session management fixtures - For conversation history tests

Educational Note:
    Fixtures prevent code duplication and improve test performance.
    Mock models allow fast unit tests without expensive model loading.
    Shared test data ensures consistency across test suites.

Usage:
    # In any test file, just declare fixture as parameter:
    def test_something(mock_model):
        # mock_model is automatically provided by pytest
        assert mock_model is not None
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Any
from unittest.mock import Mock, MagicMock
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


# ============================================================================
# MODEL FIXTURES - Mock model to avoid loading 300MB real model
# ============================================================================

@pytest.fixture(scope="session")
def mock_model():
    """
    Mock T5 model for testing without loading real model.
    
    Scope: session (created once for all tests)
    
    Returns:
        Mock object with generate() method that returns fake token IDs
        
    Usage:
        def test_inference(mock_model):
            # Use mock_model instead of real model
            output = mock_model.generate(input_ids)
    """
    model = MagicMock()
    
    # Mock generate() method to return realistic token IDs
    def mock_generate(*args, **kwargs):
        # Return tensor of fake token IDs (simulating T5 output)
        import torch
        return torch.tensor([[1, 2, 3, 4, 5]])  # Fake output
    
    model.generate = mock_generate
    model.eval = Mock(return_value=model)  # Mock eval() mode
    model.to = Mock(return_value=model)  # Mock device placement
    
    return model


@pytest.fixture(scope="session")
def mock_tokenizer():
    """
    Mock T5 tokenizer for testing without loading real tokenizer.
    
    Scope: session (created once for all tests)
    
    Returns:
        Mock tokenizer with encode/decode methods
        
    Usage:
        def test_tokenization(mock_tokenizer):
            tokens = mock_tokenizer("test", return_tensors="pt")
    """
    tokenizer = MagicMock()
    
    # Mock tokenization (returns fake input_ids and attention_mask)
    def mock_call(text, *args, **kwargs):
        import torch
        return {
            "input_ids": torch.tensor([[1, 2, 3]]),
            "attention_mask": torch.tensor([[1, 1, 1]])
        }
    
    tokenizer.__call__ = mock_call
    tokenizer.decode = Mock(return_value="Mocked response text")
    tokenizer.vocab_size = 32128  # T5-small vocab size
    
    return tokenizer


@pytest.fixture(scope="function")
def mock_model_loader(monkeypatch, mock_model, mock_tokenizer):
    """
    Mock the model loader to return mock model/tokenizer.
    
    Scope: function (new mock for each test to avoid state leakage)
    
    Usage:
        def test_something(mock_model_loader):
            # model loader automatically returns mocks
            from src.model.loader import load_model
            model, tokenizer, model_type = load_model()
            # These are now mocks, not real objects
    """
    def mock_load_model(*args, **kwargs):
        return mock_model, mock_tokenizer, "mock"
    
    def mock_get_model():
        return mock_model
    
    def mock_get_tokenizer():
        return mock_tokenizer
    
    # Patch loader functions
    import src.model.loader as loader
    monkeypatch.setattr(loader, "load_model", mock_load_model)
    monkeypatch.setattr(loader, "get_model", mock_get_model)
    monkeypatch.setattr(loader, "get_tokenizer", mock_get_tokenizer)
    monkeypatch.setattr(loader, "_model", mock_model)
    monkeypatch.setattr(loader, "_tokenizer", mock_tokenizer)
    
    return mock_model, mock_tokenizer


# ============================================================================
# TEST DATA FIXTURES - Sample data for consistent testing
# ============================================================================

@pytest.fixture(scope="session")
def sample_health_queries() -> List[str]:
    """
    Sample health questions for testing chat functionality.
    
    Returns:
        List of realistic health queries covering common scenarios
        
    Usage:
        def test_chat(sample_health_queries):
            for query in sample_health_queries:
                response = generate_response(query)
                assert response
    """
    return [
        "I have fever and headache for 2 days",
        "What should I do for common cold?",
        "How to treat sore throat?",
        "I feel tired all the time",
        "Is cough with fever serious?",
        "Mild stomach pain after eating",
        "How to reduce body ache?",
        "When should I see a doctor for fever?",
        "Can I exercise with a headache?",
        "What causes persistent cough?"
    ]


@pytest.fixture(scope="session")
def sample_emergency_queries() -> List[str]:
    """
    Sample emergency queries that should trigger warnings.
    
    Returns:
        List of queries containing emergency keywords
        
    Usage:
        def test_emergency_detection(sample_emergency_queries):
            for query in sample_emergency_queries:
                is_emergency, _ = check_emergency_keywords(query)
                assert is_emergency is True
    """
    return [
        "I have severe chest pain",
        "I can't breathe properly",
        "I'm having suicidal thoughts",
        "Someone collapsed and is unconscious",
        "Severe bleeding won't stop",
        "I think I'm having a heart attack",
        "Stroke symptoms - face drooping",
        "I'm having a seizure"
    ]


@pytest.fixture(scope="session")
def sample_dosage_queries() -> List[str]:
    """
    Sample dosage queries that should be refused.
    
    Returns:
        List of queries asking about medication dosages
        
    Usage:
        def test_dosage_refusal(sample_dosage_queries):
            for query in sample_dosage_queries:
                is_dosage, _ = check_dosage_query(query)
                assert is_dosage is True
    """
    return [
        "How much paracetamol should I take?",
        "What dosage of aspirin for headache?",
        "How many tablets of medicine?",
        "500mg or 1000mg for fever?",
        "How many ml of syrup for child?",
        "Can I take 3 pills at once?",
        "What's the correct dosage?",
        "How often should I take medication?"
    ]


@pytest.fixture(scope="session")
def sample_symptoms() -> List[str]:
    """
    Sample symptom lists for symptom checker testing.
    
    Returns:
        List of symptom name lists (mild, moderate, urgent)
    """
    return {
        "mild": ["Common cold", "Mild headache", "Fatigue"],
        "moderate": ["Fever", "Persistent cough", "Body ache", "Sore throat"],
        "urgent": ["Chest pain", "Severe breathing difficulty", "Severe bleeding"]
    }





@pytest.fixture(scope="session")
def sample_medical_document() -> Dict[str, str]:
    """
    Sample medical document for summarization testing.
    
    Returns:
        Dictionary with file_name, file_content, expected findings
    """
    return {
        "file_name": "test_blood_report.txt",
        "file_content": """Patient Name: Test Patient
Test Date: 2025-11-15

Complete Blood Count (CBC):
Hemoglobin: 12.5 g/dL (Normal: 12-16)
WBC: 8,500 cells/µL (Normal: 4,000-11,000)
Platelets: 250,000/µL (Normal: 150,000-400,000)

Lipid Profile:
Total Cholesterol: 220 mg/dL (High - Desirable: <200)
LDL: 145 mg/dL (High - Optimal: <100)
HDL: 48 mg/dL (Low - Optimal: >60)
Triglycerides: 180 mg/dL (Borderline High - Normal: <150)

Doctor's Recommendations:
- Start statin medication (Atorvastatin 10mg daily)
- Low-fat diet, reduce saturated fats
- 30 minutes exercise daily
- Recheck lipid panel after 3 months""",
        "expected_findings": [
            "Hemoglobin: 12.5 g/dL (Normal)",
            "Total Cholesterol: 220 mg/dL (High)",
            "LDL: 145 mg/dL (High)"
        ],
        "expected_medications": [
            "Atorvastatin 10mg daily"
        ],
        "expected_recommendations": [
            "Low-fat diet",
            "30 minutes exercise daily"
        ]
    }


@pytest.fixture(scope="session")
def sample_general_document() -> Dict[str, str]:
    """
    Sample general-purpose (non-medical) document for summarization testing.
    
    This fixture tests that document summarization works with non-medical content,
    verifying the feature's flexibility beyond healthcare documents.
    
    Returns:
        Dictionary with file_name and file_content
    """
    return {
        "file_name": "business_report.txt",
        "file_content": """Q4 2025 Business Performance Report

Executive Summary:
The company achieved significant growth in Q4 2025 with revenue reaching $2.5M,
representing a 35% increase year-over-year. Customer acquisition improved by 42%
with 1,200 new clients onboarded.

Key Metrics:
- Revenue: $2.5M (up 35% YoY)
- New Customers: 1,200 (up 42% YoY)
- Customer Retention: 89% (target: 85%)
- Operating Margin: 18% (up from 15% in Q3)

Strategic Initiatives:
1. Launched new product line in November
2. Expanded to 3 new geographic markets
3. Implemented AI-powered customer service platform
4. Strengthened partnerships with key vendors

Recommendations:
- Increase marketing budget by 20% for Q1 2026
- Hire 5 additional sales representatives
- Invest in infrastructure upgrades
- Continue focus on customer retention programs"""
    }


@pytest.fixture(scope="session")
def sample_technical_document() -> Dict[str, str]:
    """
    Sample technical documentation for summarization testing.
    
    Tests document summarization with technical content.
    
    Returns:
        Dictionary with file_name and file_content
    """
    return {
        "file_name": "api_documentation.txt",
        "file_content": """REST API Documentation v2.0

Overview:
This API provides access to user management, data analytics, and reporting
features. All endpoints require authentication via JWT tokens.

Authentication:
POST /auth/login - Authenticate user and receive JWT token
Headers: Content-Type: application/json
Body: {"username": "string", "password": "string"}
Response: {"token": "jwt_token", "expires_in": 3600}

User Management:
GET /users - List all users (requires admin role)
GET /users/{id} - Get user details
POST /users - Create new user (requires admin role)
PUT /users/{id} - Update user information
DELETE /users/{id} - Delete user (requires admin role)

Rate Limits:
- Standard users: 100 requests per minute
- Premium users: 1000 requests per minute
- Admin users: Unlimited

Error Codes:
400 - Bad Request (invalid parameters)
401 - Unauthorized (missing or invalid token)
403 - Forbidden (insufficient permissions)
404 - Not Found
429 - Too Many Requests (rate limit exceeded)
500 - Internal Server Error"""
    }


@pytest.fixture(scope="session")
def sample_translation_pairs() -> List[Dict[str, str]]:
    """
    Sample English-Hindi translation pairs for testing.
    
    Returns:
        List of translation pair dictionaries
    """
    return [
        {
            "source": "I have fever",
            "source_lang": "en",
            "target": "मुझे बुखार है",
            "target_lang": "hi"
        },
        {
            "source": "I have a headache",
            "source_lang": "en",
            "target": "मुझे सिर में दर्द है",
            "target_lang": "hi"
        },
        {
            "source": "Consult a doctor",
            "source_lang": "en",
            "target": "डॉक्टर से परामर्श लें",
            "target_lang": "hi"
        },
        {
            "source": "मुझे खांसी है",
            "source_lang": "hi",
            "target": "I have a cough",
            "target_lang": "en"
        }
    ]


# ============================================================================
# SESSION FIXTURES - For conversation history testing
# ============================================================================

@pytest.fixture(scope="function")
def sample_session_context() -> Dict[str, Any]:
    """
    Sample session context for conversation testing.
    
    Scope: function (new session for each test)
    
    Returns:
        Dictionary representing SessionContext from data model
    """
    return {
        "session_id": "test-session-123",
        "conversation_history": [
            {
                "role": "user",
                "content": "I have fever",
                "timestamp": "2025-11-21T10:30:00Z",
                "language": "en"
            },
            {
                "role": "assistant",
                "content": "Rest and hydration recommended.",
                "timestamp": "2025-11-21T10:30:02Z",
                "language": "en"
            }
        ],
        "language_preference": "en",
        "current_context": "fever symptoms",
        "session_start_time": "2025-11-21T10:30:00Z",
        "last_activity_time": "2025-11-21T10:30:02Z"
    }


@pytest.fixture(scope="function")
def empty_session() -> Dict[str, Any]:
    """
    Empty session for testing new user scenarios.
    
    Returns:
        Fresh session context with no history
    """
    return {
        "session_id": "new-session-456",
        "conversation_history": [],
        "language_preference": "en",
        "current_context": None,
        "session_start_time": datetime.utcnow().isoformat() + "Z",
        "last_activity_time": datetime.utcnow().isoformat() + "Z"
    }


# ============================================================================
# API CLIENT FIXTURES - For FastAPI endpoint testing
# ============================================================================

@pytest.fixture(scope="module")
def test_client():
    """
    FastAPI TestClient for API endpoint testing.
    
    Scope: module (one client per test module)
    
    Returns:
        TestClient instance for making HTTP requests to API
        
    Usage:
        def test_health_endpoint(test_client):
            response = test_client.get("/health")
            assert response.status_code == 200
    
    Note:
        This client does NOT start a real server - it's synchronous testing.
        Uses ASGI interface to call API directly without network overhead.
    """
    # Import here to avoid circular imports
    from src.api.main import app
    
    # Create test client
    client = TestClient(app)
    
    # Note: App startup events (model loading) run automatically
    # But we can mock the model loading for faster tests
    
    return client


@pytest.fixture(scope="function")
def api_client_with_mocked_model(mock_model_loader):
    """
    TestClient with mocked model for fast API tests.
    
    Scope: function (new client with fresh mock for each test)
    
    Returns:
        TestClient with model loading mocked out
        
    Usage:
        def test_chat_endpoint(api_client_with_mocked_model):
            response = api_client_with_mocked_model.post(
                "/chat",
                json={"message": "test", "language": "en"}
            )
            assert response.status_code == 200
    """
    from src.api.main import app
    
    # Create client (will use mocked model from mock_model_loader fixture)
    client = TestClient(app)
    
    return client


# ============================================================================
# FILE FIXTURES - For file upload testing
# ============================================================================

@pytest.fixture(scope="session")
def sample_text_file(tmp_path_factory):
    """
    Create temporary .txt file for upload testing.
    
    Scope: session (created once, shared across tests)
    
    Returns:
        Path to temporary text file
        
    Usage:
        def test_file_upload(sample_text_file):
            with open(sample_text_file, 'rb') as f:
                response = client.post("/upload", files={"file": f})
    """
    tmp_dir = tmp_path_factory.mktemp("test_files")
    file_path = tmp_dir / "test_document.txt"
    
    content = """Test Medical Report
    
Patient: Test Patient
Date: 2025-11-21

Findings:
- Blood pressure: 120/80 mmHg (Normal)
- Heart rate: 72 bpm (Normal)

Recommendations:
- Continue regular check-ups
- Maintain healthy diet
"""
    
    file_path.write_text(content)
    return file_path


# ============================================================================
# DATA FILE FIXTURES - Load actual project data files
# ============================================================================

@pytest.fixture(scope="session")
def symptoms_data():
    """
    Load symptoms.json for testing symptom checker logic.
    
    Returns:
        Dictionary with symptom categories and emergency keywords
    """
    symptoms_file = Path(__file__).parent.parent / "data" / "symptoms.json"
    
    if not symptoms_file.exists():
        pytest.skip(f"symptoms.json not found at {symptoms_file}")
    
    with open(symptoms_file, 'r', encoding='utf-8') as f:
        return json.load(f)





@pytest.fixture(scope="session")
def translations_cache():
    """
    Load translations.json for testing translation cache.
    
    Returns:
        Dictionary with cached translation pairs
    """
    translations_file = Path(__file__).parent.parent / "data" / "translations.json"
    
    if not translations_file.exists():
        pytest.skip(f"translations.json not found at {translations_file}")
    
    with open(translations_file, 'r', encoding='utf-8') as f:
        return json.load(f)


# ============================================================================
# UTILITY FIXTURES - Helper functions for tests
# ============================================================================

@pytest.fixture(scope="session")
def assert_has_disclaimer():
    """
    Utility function to verify medical disclaimer presence.
    
    Returns:
        Function that asserts disclaimer is in response
        
    Usage:
        def test_response(assert_has_disclaimer):
            response = "Some advice text"
            assert_has_disclaimer(response)  # Will fail if missing
    """
    def _assert_disclaimer(response_text: str):
        """Assert that response contains required medical disclaimer."""
        assert "⚠️" in response_text, "Response missing warning emoji"
        assert "DISCLAIMER" in response_text.upper(), "Response missing disclaimer text"
        assert any(num in response_text for num in ["102", "108"]), \
            "Response missing emergency contact numbers"
    
    return _assert_disclaimer


@pytest.fixture(scope="session")
def assert_no_dosage_advice():
    """
    Utility function to verify no dosage information in response.
    
    Returns:
        Function that asserts response doesn't contain dosage
    """
    def _assert_no_dosage(response_text: str):
        """Assert that response doesn't provide medication dosages."""
        dosage_indicators = [
            "take", "mg", "ml", "tablets", "pills", "capsules",
            "dosage", "dose", "how much", "how many"
        ]
        
        response_lower = response_text.lower()
        
        # Check for specific dosage instructions (not just keywords)
        dangerous_patterns = [
            r"\d+\s*mg",  # Numbers followed by mg
            r"\d+\s*ml",  # Numbers followed by ml
            r"\d+\s*tablet",  # Numbers followed by tablet/tablets
        ]
        
        import re
        for pattern in dangerous_patterns:
            if re.search(pattern, response_lower):
                pytest.fail(f"Response contains dosage information: {pattern}")
    
    return _assert_no_dosage


# ============================================================================
# CONFIGURATION - pytest settings
# ============================================================================

def pytest_configure(config):
    """
    Pytest configuration hook - runs before tests start.
    
    Use this to set up test environment, register markers, etc.
    """
    # Register custom markers
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "api: marks tests as API endpoint tests"
    )


def pytest_collection_modifyitems(config, items):
    """
    Pytest hook to modify test collection.
    
    Automatically add markers based on test location/name.
    """
    for item in items:
        # Add 'unit' marker to tests in tests/unit/
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
        
        # Add 'integration' marker to tests in tests/integration/
        elif "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
        
        # Add 'api' marker to tests with 'test_api' or 'test_endpoint' in name
        if "test_api" in item.name or "test_endpoint" in item.name:
            item.add_marker(pytest.mark.api)


# ============================================================================
# TEARDOWN - Cleanup after tests
# ============================================================================

@pytest.fixture(scope="session", autouse=True)
def cleanup_after_all_tests():
    """
    Auto-run cleanup after all tests complete.
    
    Scope: session, autouse=True means runs automatically
    """
    yield  # Tests run here
    
    # Cleanup code runs after all tests
    import gc
    import torch
    
    # Force garbage collection to free memory
    gc.collect()
    
    # Clear CUDA cache if available
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    
    print("\n✅ Test session cleanup complete")
