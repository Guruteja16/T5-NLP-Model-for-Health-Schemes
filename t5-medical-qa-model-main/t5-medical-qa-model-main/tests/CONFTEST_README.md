# Pytest Configuration (TASK-084)

## Overview

This directory contains comprehensive pytest fixtures in `conftest.py` for testing the HealthBuddy AI project.

## Fixtures Created

### Model Fixtures (Avoid Loading 300MB Model)
- **`mock_model`**: Mock T5 model with generate() method
- **`mock_tokenizer`**: Mock T5 tokenizer with encode/decode
- **`mock_model_loader`**: Patches model loader to return mocks

### Test Data Fixtures
- **`sample_health_queries`**: 10+ realistic health questions
- **`sample_emergency_queries`**: Emergency keywords test cases
- **`sample_dosage_queries`**: Medication dosage queries
- **`sample_symptoms`**: Mild/moderate/urgent symptom lists
- **`sample_schemes`**: Government scheme test data
- **`sample_eligibility_requests`**: Eligibility check scenarios
- **`sample_medical_document`**: Sample blood report for summarization
- **`sample_translation_pairs`**: EN-HI translation test data

### Session Fixtures
- **`sample_session_context`**: Conversation history with context
- **`empty_session`**: Fresh session for new user tests

### API Client Fixtures
- **`test_client`**: FastAPI TestClient for endpoint testing
- **`api_client_with_mocked_model`**: TestClient with mocked model

### File Fixtures
- **`sample_text_file`**: Temporary .txt file for upload tests

### Data File Fixtures (Load Actual Project Files)
- **`symptoms_data`**: Loads data/symptoms.json
- **`schemes_data`**: Loads data/schemes.json
- **`translations_cache`**: Loads data/translations.json

### Utility Fixtures
- **`assert_has_disclaimer`**: Verifies medical disclaimer presence
- **`assert_no_dosage_advice`**: Ensures no dosage information

## Usage Examples

```python
def test_chat_with_mock_model(mock_model_loader, sample_health_queries):
    """Use mock model to avoid loading real 300MB model."""
    for query in sample_health_queries:
        response = generate_response(query)
        assert response

def test_api_endpoint(test_client):
    """Test FastAPI endpoint."""
    response = test_client.post("/chat", json={"message": "fever", "language": "en"})
    assert response.status_code == 200

def test_disclaimer_enforcement(assert_has_disclaimer):
    """Verify all responses have disclaimers."""
    response = "Some advice. ⚠️ DISCLAIMER Call 102/108"
    assert_has_disclaimer(response)  # Passes
```

## Custom Markers

- **`@pytest.mark.unit`**: Unit tests (auto-applied to tests/unit/)
- **`@pytest.mark.integration`**: Integration tests (auto-applied to tests/integration/)
- **`@pytest.mark.api`**: API endpoint tests
- **`@pytest.mark.slow`**: Slow tests (skip with `-m "not slow"`)

## Acceptance Criteria ✅

- [x] `pytest tests/ --collect-only` runs without import errors
- [x] 119 tests collected successfully
- [x] Mock model fixtures prevent loading real 300MB model
- [x] Test data fixtures provide consistent sample data
- [x] FastAPI TestClient fixture enables API endpoint testing
- [x] All fixtures verified with `test_conftest_verification.py` (15/15 passed)

## Running Tests

```bash
# Collect all tests (verify no import errors)
pytest tests/ --collect-only

# Run all tests
pytest tests/ -v

# Run only unit tests
pytest tests/unit/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Skip slow tests
pytest tests/ -m "not slow"

# Run specific fixture verification
pytest tests/test_conftest_verification.py -v
```

## File Structure

```
tests/
├── conftest.py                       # ✅ This file (TASK-084)
├── CONFTEST_README.md                # This summary
├── test_conftest_verification.py     # Fixture verification tests
├── fixtures/                         # Test data files
├── integration/                      # Integration tests
└── unit/                             # Unit tests
    ├── test_data_loader.py
    ├── test_model.py
    └── test_validators.py
```

## Notes

- Fixtures use appropriate scopes (`session`, `module`, `function`) for performance
- Auto-cleanup runs after all tests (`cleanup_after_all_tests` fixture)
- Deprecation warnings are expected (datetime.utcnow, Pydantic v1 syntax)
- Fixtures are reusable across all test files without code duplication

---

**Created**: 2025-11-22  
**Task**: TASK-084 (Week 7: Testing & Documentation)  
**Status**: ✅ COMPLETE
