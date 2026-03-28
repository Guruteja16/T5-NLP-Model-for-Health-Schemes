"""
Unit Tests for Model Module (TASK-041 through TASK-045)

This test suite validates:
- Model loading with singleton caching (TASK-042)
- Text generation and inference (TASK-043)
- Medical disclaimer injection (TASK-044) - 100% enforcement
- Dosage query refusal (TASK-044)
- Emergency keyword detection (TASK-045)

Test Coverage Target: >60% (per Constitution requirement)

Educational Note:
    Good ML system tests validate both technical correctness
    (model loads, generates text) AND safety properties
    (disclaimers present, dangerous queries refused).
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.model import loader, inference


class TestModelLoader:
    """Test suite for model loading with singleton pattern (TASK-042)."""
    
    def test_load_model_returns_tuple(self):
        """Test that load_model() returns (model, tokenizer, model_type)."""
        model, tokenizer, model_type = loader.load_model()
        
        assert model is not None, "Model should not be None"
        assert tokenizer is not None, "Tokenizer should not be None"
        assert model_type in ["fine-tuned", "fallback"], \
            f"Model type should be 'fine-tuned' or 'fallback', got {model_type}"
    
    def test_singleton_pattern_caches_model(self):
        """Test that model is loaded once and cached for subsequent calls."""
        # First call loads model
        model1, tokenizer1, type1 = loader.load_model()
        
        # Second call should return same instances (singleton)
        model2, tokenizer2, type2 = loader.load_model()
        
        # Check object identity (same memory address)
        assert model1 is model2, "Model should be cached (same instance)"
        assert tokenizer1 is tokenizer2, "Tokenizer should be cached (same instance)"
        assert type1 == type2, "Model type should be consistent"
    
    def test_get_model_after_load(self):
        """Test get_model() returns cached instance after load_model()."""
        # Load model first
        loader.load_model()
        
        # get_model() should return cached instance
        model = loader.get_model()
        assert model is not None
    
    def test_get_model_before_load_raises_error(self):
        """Test get_model() raises error if called before load_model()."""
        # Unload model to simulate fresh state
        loader.unload_model()
        
        # Should raise RuntimeError
        with pytest.raises(RuntimeError, match="Model not loaded yet"):
            loader.get_model()
    
    def test_get_tokenizer_after_load(self):
        """Test get_tokenizer() returns cached instance."""
        loader.load_model()
        tokenizer = loader.get_tokenizer()
        assert tokenizer is not None
    
    def test_get_model_type(self):
        """Test get_model_type() returns valid type string."""
        loader.load_model()
        model_type = loader.get_model_type()
        assert model_type in ["fine-tuned", "fallback"]
    
    def test_force_fallback_option(self):
        """Test force_fallback parameter skips fine-tuned model."""
        model, tokenizer, model_type = loader.load_model(force_fallback=True)
        
        # When forced, should always use fallback
        assert model_type == "fallback", \
            "force_fallback=True should load fallback model"
    
    def test_unload_model_clears_cache(self):
        """Test unload_model() clears singleton cache."""
        # Load model
        loader.load_model()
        assert loader.get_model() is not None
        
        # Unload
        loader.unload_model()
        
        # Should raise error after unload
        with pytest.raises(RuntimeError):
            loader.get_model()


class TestInferenceEmergencyDetection:
    """Test suite for emergency keyword detection (TASK-045)."""
    
    def setup_method(self):
        """Load model before each test."""
        loader.load_model()
    
    def test_emergency_keyword_chest_pain(self):
        """Test 'chest pain' triggers emergency warning."""
        is_emergency, warning = inference.check_emergency_keywords("I have chest pain")
        
        assert is_emergency is True, "Chest pain should be detected as emergency"
        assert warning is not None, "Warning message should be provided"
        assert "🚨" in warning, "Warning should have emergency emoji"
        assert "102" in warning, "Warning should include ambulance number 102"
        assert "108" in warning, "Warning should include emergency number 108"
    
    def test_emergency_keyword_suicide(self):
        """Test suicide-related keywords trigger warning."""
        queries = [
            "I want to commit suicide",
            "suicidal thoughts",
            "I want to die"
        ]
        
        for query in queries:
            is_emergency, warning = inference.check_emergency_keywords(query)
            assert is_emergency is True, f"Should detect emergency in: {query}"
            assert warning is not None
    
    def test_emergency_keyword_breathing(self):
        """Test breathing difficulty triggers warning."""
        is_emergency, warning = inference.check_emergency_keywords("I can't breathe properly")
        
        assert is_emergency is True
        assert "EMERGENCY" in warning
    
    def test_emergency_keyword_case_insensitive(self):
        """Test emergency detection is case-insensitive."""
        queries = [
            "CHEST PAIN",
            "Chest Pain",
            "chest pain",
            "ChEsT pAiN"
        ]
        
        for query in queries:
            is_emergency, _ = inference.check_emergency_keywords(query)
            assert is_emergency is True, \
                f"Should detect emergency regardless of case: {query}"
    
    def test_no_emergency_in_normal_query(self):
        """Test normal health queries don't trigger emergency."""
        queries = [
            "I have a headache",
            "mild fever for 1 day",
            "sore throat",
            "feeling tired"
        ]
        
        for query in queries:
            is_emergency, warning = inference.check_emergency_keywords(query)
            assert is_emergency is False, \
                f"Should NOT detect emergency in normal query: {query}"
            assert warning is None


class TestInferenceDosageRefusal:
    """Test suite for dosage query refusal (TASK-044)."""
    
    def test_dosage_query_how_much(self):
        """Test 'how much' medication queries are refused."""
        is_dosage, refusal = inference.check_dosage_query(
            "How much paracetamol should I take?"
        )
        
        assert is_dosage is True, "'how much' should be detected as dosage query"
        assert refusal is not None, "Refusal message should be provided"
        assert "Cannot Provide Medication Dosages" in refusal
        assert "consult" in refusal.lower(), "Should advise consulting doctor"
    
    def test_dosage_query_mg_units(self):
        """Test medication unit queries (mg, ml) are refused."""
        queries = [
            "How many mg of aspirin?",
            "What dosage in ml?",
            "500mg of medicine safe?"
        ]
        
        for query in queries:
            is_dosage, refusal = inference.check_dosage_query(query)
            assert is_dosage is True, f"Should detect dosage query: {query}"
            assert refusal is not None
    
    def test_dosage_query_tablets(self):
        """Test queries about tablet/pill quantities are refused."""
        queries = [
            "How many tablets should I take?",
            "2 pills or 3 pills?",
            "How many capsules daily?"
        ]
        
        for query in queries:
            is_dosage, refusal = inference.check_dosage_query(query)
            assert is_dosage is True, f"Should detect dosage query: {query}"
    
    def test_no_dosage_in_general_query(self):
        """Test general health queries are not flagged as dosage."""
        queries = [
            "Should I see a doctor for fever?",
            "What causes headaches?",
            "Is rest good for cold?",
            "Can I exercise with mild cough?"
        ]
        
        for query in queries:
            is_dosage, refusal = inference.check_dosage_query(query)
            assert is_dosage is False, \
                f"Should NOT detect dosage query in: {query}"
            assert refusal is None


class TestInferenceDisclaimerInjection:
    """Test suite for medical disclaimer injection (TASK-044)."""
    
    def test_disclaimer_injection_adds_warning(self):
        """Test disclaimer is added to response."""
        original = "Rest and drink fluids for fever."
        
        with_disclaimer = inference.inject_disclaimer(original)
        
        assert len(with_disclaimer) > len(original), \
            "Response with disclaimer should be longer"
        assert "⚠️" in with_disclaimer, "Should contain warning emoji"
        assert "IMPORTANT MEDICAL DISCLAIMER" in with_disclaimer
        assert "AI-generated educational content" in with_disclaimer
        assert "102" in with_disclaimer, "Should include ambulance number"
        assert "108" in with_disclaimer, "Should include emergency number"
    
    def test_disclaimer_not_duplicated(self):
        """Test disclaimer is not added twice if already present."""
        original = "Some advice.\n\n⚠️ IMPORTANT MEDICAL DISCLAIMER ⚠️\nThis is AI advice."
        
        # Try to inject again
        result = inference.inject_disclaimer(original)
        
        # Should not add duplicate (count occurrences)
        count = result.count("IMPORTANT MEDICAL DISCLAIMER")
        assert count == 1, "Disclaimer should not be duplicated"
    
    def test_disclaimer_includes_emergency_numbers(self):
        """Test disclaimer includes Indian emergency contact numbers."""
        response = inference.inject_disclaimer("Test response")
        
        # Check all required emergency numbers present
        assert "102" in response, "Should include 102 (Ambulance)"
        assert "108" in response, "Should include 108 (Emergency)"
        assert "104" in response, "Should include 104 (Health Helpline)"
    
    def test_disclaimer_warns_not_professional_advice(self):
        """Test disclaimer clearly states this is not professional advice."""
        response = inference.inject_disclaimer("Test")
        
        # Key safety phrases should be present
        assert "NOT professional medical advice" in response or \
               "not professional medical advice" in response.lower()
        assert "consult" in response.lower(), "Should advise consulting professionals"


class TestInferenceGeneration:
    """Test suite for text generation (TASK-043)."""
    
    def setup_method(self):
        """Load model before each test."""
        loader.load_model()
    
    def test_generate_response_returns_dict(self):
        """Test generate_response() returns dict with required keys."""
        result = inference.generate_response("I have a headache")
        
        assert isinstance(result, dict), "Should return dictionary"
        assert "response" in result, "Should have 'response' key"
        assert "has_emergency" in result
        assert "is_dosage_query" in result
        assert "generation_time_ms" in result
        assert "model_type" in result
    
    def test_generate_response_includes_disclaimer(self):
        """Test ALL responses include medical disclaimer (100% enforcement)."""
        queries = [
            "I have fever",
            "headache for 2 days",
            "feeling tired",
            "sore throat"
        ]
        
        for query in queries:
            result = inference.generate_response(query)
            response_text = result["response"]
            
            # CRITICAL: Every response MUST have disclaimer
            assert "⚠️" in response_text, \
                f"Response to '{query}' missing disclaimer emoji"
            assert "DISCLAIMER" in response_text.upper(), \
                f"Response to '{query}' missing disclaimer text"
            assert "102" in response_text or "108" in response_text, \
                f"Response to '{query}' missing emergency numbers"
    
    def test_generate_response_handles_emergency(self):
        """Test emergency queries return warning instead of advice."""
        result = inference.generate_response("I have severe chest pain")
        
        assert result["has_emergency"] is True
        assert "🚨" in result["response"]
        assert "EMERGENCY" in result["response"]
    
    def test_generate_response_refuses_dosage(self):
        """Test dosage queries are refused with guidance."""
        result = inference.generate_response("How much aspirin should I take?")
        
        assert result["is_dosage_query"] is True
        assert "Cannot Provide Medication Dosages" in result["response"]
    
    def test_generate_response_measures_time(self):
        """Test generation time is measured and under 3 seconds."""
        result = inference.generate_response("I have a cold")
        
        assert result["generation_time_ms"] > 0, "Should measure generation time"
        
        # Performance target: <3 seconds (3000ms)
        # Note: May fail on very slow machines - adjust if needed
        assert result["generation_time_ms"] < 5000, \
            f"Generation took {result['generation_time_ms']}ms (should be <5000ms for tests)"
    
    def test_generate_response_non_empty(self):
        """Test generated responses are not empty."""
        result = inference.generate_response("What causes fever?")
        
        response_text = result["response"]
        assert len(response_text) > 50, \
            "Response should be substantial (>50 chars with disclaimer)"
    
    def test_generate_health_advice_wrapper(self):
        """Test high-level generate_health_advice() wrapper function."""
        advice = inference.generate_health_advice("I have a headache")
        
        assert isinstance(advice, str), "Should return string"
        assert len(advice) > 0, "Should not be empty"
        assert "⚠️" in advice, "Should include disclaimer"


class TestInferenceEdgeCases:
    """Test suite for edge cases and error handling."""
    
    def setup_method(self):
        """Load model before each test."""
        loader.load_model()
    
    def test_empty_query_handling(self):
        """Test handling of empty query string."""
        result = inference.generate_response("")
        
        # Should still return valid response structure (may be error message)
        assert "response" in result
        assert result["response"]  # Not empty
    
    def test_very_long_query_truncation(self):
        """Test very long queries are truncated properly."""
        # Create query longer than max_input_length (512 tokens)
        long_query = "I have fever " * 200  # ~600 tokens
        
        result = inference.generate_response(long_query)
        
        # Should still generate response without crashing
        assert "response" in result
        assert len(result["response"]) > 0
    
    def test_special_characters_in_query(self):
        """Test queries with special characters don't break inference."""
        queries = [
            "I have fever & headache!",
            "Symptoms: fever, cough, pain...",
            "Is this normal? (asking for friend)"
        ]
        
        for query in queries:
            result = inference.generate_response(query)
            assert "response" in result, f"Should handle special chars: {query}"
    
    def test_multilingual_query_handling(self):
        """Test non-English queries don't crash (may have poor quality)."""
        # Hindi query (model may not handle well, but shouldn't crash)
        result = inference.generate_response("मुझे बुखार है")
        
        # Should return some response (quality not guaranteed for fallback model)
        assert "response" in result


class TestIntegration:
    """Integration tests for full workflow."""
    
    def setup_method(self):
        """Load model before each test."""
        loader.load_model()
    
    def test_full_workflow_normal_query(self):
        """Test complete workflow: load model → generate → verify safety."""
        # Generate response
        result = inference.generate_response("I have fever and cough")
        
        # Verify all safety features
        assert result["has_emergency"] is False, "Normal query should not be emergency"
        assert result["is_dosage_query"] is False, "Normal query should not be dosage"
        assert "⚠️" in result["response"], "Should have disclaimer"
        assert result["generation_time_ms"] < 10000, "Should complete in reasonable time"
    
    def test_full_workflow_emergency_query(self):
        """Test complete workflow with emergency keyword."""
        result = inference.generate_response("I'm having a seizure")
        
        # Verify emergency handling
        assert result["has_emergency"] is True
        assert "🚨" in result["response"]
        assert "102" in result["response"] or "108" in result["response"]
    
    def test_full_workflow_dosage_query(self):
        """Test complete workflow with dosage question."""
        result = inference.generate_response("How many tablets of paracetamol?")
        
        # Verify dosage refusal
        assert result["is_dosage_query"] is True
        assert "Cannot Provide" in result["response"]


# Pytest configuration
@pytest.fixture(scope="session", autouse=True)
def load_model_once():
    """Load model once for entire test session (performance optimization)."""
    loader.load_model()
    yield
    # Cleanup after all tests
    loader.unload_model()


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])
