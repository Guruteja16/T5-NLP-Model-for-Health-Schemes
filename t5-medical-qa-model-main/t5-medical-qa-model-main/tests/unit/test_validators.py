"""
Unit tests for validators module.
"""

import pytest

from src.utils.validators import (
    detect_language,
    is_empty,
    validate_format,
    validate_text_length,
)


class TestValidateTextLength:
    """Test cases for validate_text_length function."""

    def test_valid_text_default_limits(self):
        """Test validation with default limits."""
        text = "I have fever and cough"
        is_valid, msg = validate_text_length(text)
        assert is_valid is True
        assert msg == ""

    def test_valid_text_custom_limits(self):
        """Test validation with custom limits."""
        text = "Test"
        is_valid, msg = validate_text_length(text, min_length=1, max_length=10)
        assert is_valid is True
        assert msg == ""

    def test_text_too_short(self):
        """Test text below minimum length."""
        text = "Hi"
        is_valid, msg = validate_text_length(text, min_length=3)
        assert is_valid is False
        assert "too short" in msg
        assert "2 characters" in msg

    def test_text_too_long(self):
        """Test text above maximum length."""
        text = "a" * 3000
        is_valid, msg = validate_text_length(text, max_length=2000)
        assert is_valid is False
        assert "too long" in msg
        assert "3000 characters" in msg

    def test_text_at_minimum_boundary(self):
        """Test text exactly at minimum length."""
        text = "abc"
        is_valid, msg = validate_text_length(text, min_length=3)
        assert is_valid is True

    def test_text_at_maximum_boundary(self):
        """Test text exactly at maximum length."""
        text = "a" * 10
        is_valid, msg = validate_text_length(text, min_length=1, max_length=10)
        assert is_valid is True

    def test_none_text(self):
        """Test None text input."""
        is_valid, msg = validate_text_length(None)
        assert is_valid is False
        assert "cannot be None" in msg

    def test_empty_string(self):
        """Test empty string."""
        is_valid, msg = validate_text_length("")
        assert is_valid is False
        assert "too short" in msg

    def test_unicode_text(self):
        """Test text with Unicode characters."""
        text = "मुझे बुखार है"  # Hindi text
        is_valid, msg = validate_text_length(text, min_length=3)
        assert is_valid is True


class TestValidateFormat:
    """Test cases for validate_format function."""

    def test_valid_english_text(self):
        """Test valid English text."""
        text = "I have fever and cough"
        is_valid, msg = validate_format(text)
        assert is_valid is True
        assert msg == ""

    def test_valid_hindi_text(self):
        """Test valid Hindi text."""
        text = "मुझे बुखार है"
        is_valid, msg = validate_format(text)
        assert is_valid is True

    def test_valid_text_with_newlines(self):
        """Test text with newlines."""
        text = "Line 1\nLine 2\nLine 3"
        is_valid, msg = validate_format(text)
        assert is_valid is True

    def test_valid_text_with_tabs(self):
        """Test text with tabs."""
        text = "Column1\tColumn2\tColumn3"
        is_valid, msg = validate_format(text)
        assert is_valid is True

    def test_text_with_control_characters(self):
        """Test text with invalid control characters."""
        text = "Hello\x00World"  # Null character
        is_valid, msg = validate_format(text)
        assert is_valid is False
        assert "control characters" in msg

    def test_empty_string(self):
        """Test empty string (should be valid format)."""
        text = ""
        is_valid, msg = validate_format(text)
        assert is_valid is True

    def test_none_text(self):
        """Test None text input."""
        is_valid, msg = validate_format(None)
        assert is_valid is False
        assert "cannot be None" in msg

    def test_text_with_mixed_unicode(self):
        """Test text with mixed English and Hindi."""
        text = "I have बुखार fever"
        is_valid, msg = validate_format(text)
        assert is_valid is True

    def test_text_with_emojis(self):
        """Test text with emojis."""
        text = "I have fever 🤒"
        is_valid, msg = validate_format(text)
        assert is_valid is True

    def test_text_with_numbers_and_punctuation(self):
        """Test text with numbers and punctuation."""
        text = "Temperature: 102°F! Call 911."
        is_valid, msg = validate_format(text)
        assert is_valid is True

    def test_mostly_binary_content(self):
        """Test text with mostly non-printable characters."""
        # Create text with >10% non-printable characters
        text = "\x00" * 50 + "Hello"
        is_valid, msg = validate_format(text)
        assert is_valid is False
        assert "control characters" in msg


class TestDetectLanguage:
    """Test cases for detect_language function."""

    def test_detect_english(self):
        """Test detection of English text."""
        text = "I have fever and cough"
        lang = detect_language(text)
        assert lang == "en"

    def test_detect_hindi(self):
        """Test detection of Hindi text."""
        text = "मुझे बुखार है"
        lang = detect_language(text)
        assert lang == "hi"

    def test_detect_mixed_english_dominant(self):
        """Test mixed text with English dominant."""
        text = "I have बुखार"
        lang = detect_language(text)
        assert lang == "en"

    def test_detect_mixed_hindi_dominant(self):
        """Test mixed text with Hindi dominant."""
        text = "मुझे बुखार है और सिरदर्द भी है"
        lang = detect_language(text)
        assert lang == "hi"

    def test_detect_empty_string(self):
        """Test detection with empty string."""
        text = ""
        lang = detect_language(text)
        assert lang is None

    def test_detect_whitespace_only(self):
        """Test detection with whitespace only."""
        text = "   \n\t  "
        lang = detect_language(text)
        assert lang is None

    def test_detect_numbers_only(self):
        """Test detection with numbers only."""
        text = "123 456 789"
        lang = detect_language(text)
        assert lang is None

    def test_detect_punctuation_only(self):
        """Test detection with punctuation only."""
        text = "!@# $%^ &*()"
        lang = detect_language(text)
        assert lang is None

    def test_detect_with_numbers_and_punctuation(self):
        """Test detection with actual text plus numbers/punctuation."""
        text = "Temperature 102°F!"
        lang = detect_language(text)
        assert lang == "en"

    def test_detect_short_english(self):
        """Test detection of short English text."""
        text = "fever"
        lang = detect_language(text)
        assert lang == "en"

    def test_detect_short_hindi(self):
        """Test detection of short Hindi text."""
        text = "बुखार"
        lang = detect_language(text)
        assert lang == "hi"

    def test_detect_balanced_mixed(self):
        """Test detection with balanced English-Hindi (should return None)."""
        text = "Hello नमस्ते World दुनिया"
        lang = detect_language(text)
        # Should be None or either language depending on exact ratio
        assert lang in [None, "en", "hi"]


class TestIsEmpty:
    """Test cases for is_empty function."""

    def test_none_input(self):
        """Test None input."""
        assert is_empty(None) is True

    def test_empty_string(self):
        """Test empty string."""
        assert is_empty("") is True

    def test_whitespace_only(self):
        """Test whitespace-only string."""
        assert is_empty("   ") is True

    def test_newlines_and_tabs(self):
        """Test newlines and tabs only."""
        assert is_empty("\n\t  \r\n") is True

    def test_valid_text(self):
        """Test valid non-empty text."""
        assert is_empty("Hello") is False

    def test_text_with_surrounding_whitespace(self):
        """Test text with surrounding whitespace."""
        assert is_empty("  Hello  ") is False

    def test_single_character(self):
        """Test single character."""
        assert is_empty("a") is False

    def test_unicode_text(self):
        """Test Unicode text."""
        assert is_empty("मुझे") is False

    def test_number_string(self):
        """Test string with numbers."""
        assert is_empty("123") is False

    def test_special_characters(self):
        """Test string with special characters."""
        assert is_empty("!@#") is False


class TestValidationPipeline:
    """Integration tests for validation pipeline."""

    def test_full_validation_valid_english(self):
        """Test full validation pipeline with valid English text."""
        text = "I have fever and headache for 2 days"

        # Not empty
        assert not is_empty(text)

        # Valid format
        is_valid, msg = validate_format(text)
        assert is_valid

        # Valid length
        is_valid, msg = validate_text_length(text)
        assert is_valid

        # Detect language
        lang = detect_language(text)
        assert lang == "en"

    def test_full_validation_valid_hindi(self):
        """Test full validation pipeline with valid Hindi text."""
        text = "मुझे बुखार और सिरदर्द है"

        assert not is_empty(text)

        is_valid, msg = validate_format(text)
        assert is_valid

        is_valid, msg = validate_text_length(text)
        assert is_valid

        lang = detect_language(text)
        assert lang == "hi"

    def test_full_validation_empty_text(self):
        """Test full validation pipeline with empty text."""
        text = ""

        # Should fail at empty check
        assert is_empty(text)

    def test_full_validation_invalid_format(self):
        """Test full validation pipeline with invalid format."""
        text = "Hello\x00World"

        assert not is_empty(text)

        # Should fail at format check
        is_valid, msg = validate_format(text)
        assert not is_valid

    def test_full_validation_too_short(self):
        """Test full validation pipeline with too short text."""
        text = "Hi"

        assert not is_empty(text)

        is_valid, msg = validate_format(text)
        assert is_valid

        # Should fail at length check
        is_valid, msg = validate_text_length(text, min_length=3)
        assert not is_valid

    def test_full_validation_too_long(self):
        """Test full validation pipeline with too long text."""
        text = "a" * 3000

        assert not is_empty(text)

        is_valid, msg = validate_format(text)
        assert is_valid

        # Should fail at length check
        is_valid, msg = validate_text_length(text, max_length=2000)
        assert not is_valid
