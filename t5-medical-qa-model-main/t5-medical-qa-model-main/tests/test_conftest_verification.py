"""
Quick verification test for conftest.py fixtures (TASK-084)

This test verifies that all fixtures are accessible and work correctly.
"""
import pytest


def test_mock_model_fixture_available(mock_model):
    """Verify mock_model fixture is accessible."""
    assert mock_model is not None
    assert hasattr(mock_model, 'generate')


def test_mock_tokenizer_fixture_available(mock_tokenizer):
    """Verify mock_tokenizer fixture is accessible."""
    assert mock_tokenizer is not None
    assert hasattr(mock_tokenizer, 'decode')


def test_sample_health_queries_fixture(sample_health_queries):
    """Verify sample_health_queries fixture provides data."""
    assert isinstance(sample_health_queries, list)
    assert len(sample_health_queries) > 0
    assert all(isinstance(q, str) for q in sample_health_queries)


def test_sample_emergency_queries_fixture(sample_emergency_queries):
    """Verify sample_emergency_queries fixture provides data."""
    assert isinstance(sample_emergency_queries, list)
    assert len(sample_emergency_queries) > 0


def test_sample_dosage_queries_fixture(sample_dosage_queries):
    """Verify sample_dosage_queries fixture provides data."""
    assert isinstance(sample_dosage_queries, list)
    assert len(sample_dosage_queries) > 0


def test_sample_symptoms_fixture(sample_symptoms):
    """Verify sample_symptoms fixture provides data."""
    assert isinstance(sample_symptoms, dict)
    assert "mild" in sample_symptoms
    assert "moderate" in sample_symptoms
    assert "urgent" in sample_symptoms


def test_sample_session_context_fixture(sample_session_context):
    """Verify sample_session_context fixture provides data."""
    assert isinstance(sample_session_context, dict)
    assert "session_id" in sample_session_context
    assert "conversation_history" in sample_session_context


def test_empty_session_fixture(empty_session):
    """Verify empty_session fixture provides fresh session."""
    assert isinstance(empty_session, dict)
    assert len(empty_session["conversation_history"]) == 0


def test_sample_medical_document_fixture(sample_medical_document):
    """Verify sample_medical_document fixture provides data."""
    assert isinstance(sample_medical_document, dict)
    assert "file_name" in sample_medical_document
    assert "file_content" in sample_medical_document


def test_sample_translation_pairs_fixture(sample_translation_pairs):
    """Verify sample_translation_pairs fixture provides data."""
    assert isinstance(sample_translation_pairs, list)
    assert len(sample_translation_pairs) > 0
    assert "source" in sample_translation_pairs[0]


def test_assert_has_disclaimer_utility(assert_has_disclaimer):
    """Verify assert_has_disclaimer utility fixture works."""
    # Should pass with valid disclaimer
    valid_response = "Some advice. ⚠️ IMPORTANT MEDICAL DISCLAIMER ⚠️ Call 102 or 108."
    assert_has_disclaimer(valid_response)
    
    # Should fail without disclaimer
    invalid_response = "Just some advice without disclaimer"
    with pytest.raises(AssertionError):
        assert_has_disclaimer(invalid_response)


def test_test_client_fixture(test_client):
    """Verify FastAPI TestClient fixture works."""
    # Test that client can make requests
    response = test_client.get("/")
    assert response.status_code == 200
    
    # Test health endpoint
    response = test_client.get("/health")
    assert response.status_code in [200, 503]  # 503 if model not loaded


def test_symptoms_data_fixture(symptoms_data):
    """Verify symptoms_data fixture loads actual file."""
    assert isinstance(symptoms_data, dict)
    assert "symptom_categories" in symptoms_data
    assert "emergency_keywords" in symptoms_data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
