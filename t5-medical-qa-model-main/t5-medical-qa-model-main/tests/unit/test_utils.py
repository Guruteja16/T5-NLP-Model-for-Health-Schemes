"""
Unit Tests for Utility Functions (TASK-087)

This test suite validates utility functions in:
1. src/utils/data_loader.py - CSV/JSON loading with error handling
2. src/utils/validators.py - Text validation and format checking

Test Coverage:
- Data loader: load_csv, load_json with various file formats
- Validators: validate_text_length, validate_format, detect_language, is_empty
- Edge cases: empty files, malformed JSON, invalid formats, boundary conditions
- Error handling: missing files, encoding errors, permission errors

Educational Note:
    Utility functions are the foundation of data processing.
    Thorough testing prevents cascading failures in higher-level functions.
    Edge case testing ensures robustness in production scenarios.

Acceptance Criteria (TASK-087):
    - 10+ test cases covering all utility functions
    - Edge cases: empty inputs, boundary values, malformed data
    - Error handling: file not found, encoding errors, format errors
"""

import json
import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import Mock, patch, mock_open
import tempfile
import os

# Import utility functions to test
from src.utils.data_loader import load_csv, load_json
from src.utils.validators import (
    validate_text_length,
    validate_format,
    detect_language,
    is_empty
)


# =============================================================================
# DATA LOADER TESTS - load_csv()
# =============================================================================

class TestLoadCSV:
    """Test cases for load_csv() function."""
    
    def test_load_csv_valid_file(self, tmp_path):
        """Test loading a valid CSV file returns DataFrame."""
        # Create temporary CSV file
        csv_file = tmp_path / "test.csv"
        csv_content = "name,age,symptom\nJohn,30,fever\nJane,25,cough\n"
        csv_file.write_text(csv_content)
        
        # Load CSV
        df = load_csv(csv_file)
        
        # Assertions
        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert list(df.columns) == ["name", "age", "symptom"]
        assert df.iloc[0]["name"] == "John"
        assert df.iloc[1]["symptom"] == "cough"
    
    def test_load_csv_file_not_found(self):
        """Test loading non-existent CSV returns None."""
        df = load_csv("nonexistent_file.csv")
        
        assert df is None
    
    def test_load_csv_empty_file(self, tmp_path):
        """Test loading empty CSV file returns None."""
        # Create empty CSV file
        csv_file = tmp_path / "empty.csv"
        csv_file.write_text("")
        
        df = load_csv(csv_file)
        
        assert df is None
    
    def test_load_csv_tsv_format(self, tmp_path):
        """Test loading TSV (tab-separated) file."""
        # Create TSV file
        tsv_file = tmp_path / "test.tsv"
        tsv_content = "name\tage\tsymptom\nJohn\t30\tfever\n"
        tsv_file.write_text(tsv_content)
        
        # Load TSV (should auto-detect separator)
        df = load_csv(tsv_file)
        
        assert df is not None
        assert len(df) == 1
        assert "name" in df.columns
        assert df.iloc[0]["name"] == "John"
    
    def test_load_csv_custom_separator(self, tmp_path):
        """Test loading CSV with custom separator (pipe-delimited)."""
        # Create pipe-delimited file
        pipe_file = tmp_path / "test.txt"
        pipe_content = "name|age|symptom\nJohn|30|fever\n"
        pipe_file.write_text(pipe_content)
        
        # Load with explicit separator
        df = load_csv(pipe_file, sep="|")
        
        assert df is not None
        assert len(df) == 1
        assert df.iloc[0]["age"] == 30
    
    def test_load_csv_encoding_error(self, tmp_path):
        """Test loading CSV with wrong encoding returns None."""
        # Create file with UTF-8 content
        csv_file = tmp_path / "utf8.csv"
        csv_file.write_text("name,symptom\nJohn,मुझे बुखार है\n", encoding="utf-8")
        
        # Try to load with wrong encoding - should handle gracefully
        df = load_csv(csv_file, encoding="ascii")
        
        # Should return None due to encoding error
        assert df is None
    
    def test_load_csv_with_kwargs(self, tmp_path):
        """Test loading CSV with additional pandas kwargs (nrows, usecols)."""
        # Create CSV with multiple rows
        csv_file = tmp_path / "large.csv"
        csv_content = "col1,col2,col3\n"
        for i in range(10):
            csv_content += f"row{i},value{i},data{i}\n"
        csv_file.write_text(csv_content)
        
        # Load only first 5 rows and selected columns
        df = load_csv(csv_file, nrows=5, usecols=["col1", "col2"])
        
        assert df is not None
        assert len(df) == 5
        assert list(df.columns) == ["col1", "col2"]
        assert "col3" not in df.columns


# =============================================================================
# DATA LOADER TESTS - load_json()
# =============================================================================

class TestLoadJSON:
    """Test cases for load_json() function."""
    
    def test_load_json_valid_file_as_dataframe(self, tmp_path):
        """Test loading valid JSON file as DataFrame."""
        # Create JSON file with list of objects
        json_file = tmp_path / "test.json"
        data = [
            {"name": "John", "age": 30, "symptom": "fever"},
            {"name": "Jane", "age": 25, "symptom": "cough"}
        ]
        json_file.write_text(json.dumps(data))
        
        # Load as DataFrame
        df = load_json(json_file, as_dataframe=True)
        
        assert df is not None
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert df.iloc[0]["name"] == "John"
    
    def test_load_json_valid_file_as_dict(self, tmp_path):
        """Test loading valid JSON file as dict/list."""
        # Create JSON file
        json_file = tmp_path / "test.json"
        data = {"schemes": ["ayushman-bharat", "esi-scheme"]}
        json_file.write_text(json.dumps(data))
        
        # Load as dict
        result = load_json(json_file, as_dataframe=False)
        
        assert result is not None
        assert isinstance(result, dict)
        assert "schemes" in result
        assert len(result["schemes"]) == 2
    
    def test_load_json_file_not_found(self):
        """Test loading non-existent JSON returns None."""
        result = load_json("nonexistent.json")
        
        assert result is None
    
    def test_load_json_malformed_json(self, tmp_path):
        """Test loading malformed JSON returns None."""
        # Create invalid JSON file
        json_file = tmp_path / "bad.json"
        json_file.write_text('{"name": "John", "age": }')  # Missing value
        
        result = load_json(json_file)
        
        assert result is None
    
    def test_load_json_lines_format(self, tmp_path):
        """Test loading JSON lines format (one JSON per line)."""
        # Create JSON lines file
        jsonl_file = tmp_path / "test.jsonl"
        lines = [
            '{"name": "John", "symptom": "fever"}\n',
            '{"name": "Jane", "symptom": "cough"}\n'
        ]
        jsonl_file.write_text("".join(lines))
        
        # Load JSON lines
        df = load_json(jsonl_file, json_lines=True)
        
        assert df is not None
        assert len(df) == 2
        assert df.iloc[0]["name"] == "John"
    
    def test_load_json_lines_with_malformed_line(self, tmp_path):
        """Test JSON lines with one malformed line skips that line."""
        # Create JSON lines with one bad line
        jsonl_file = tmp_path / "mixed.jsonl"
        lines = [
            '{"name": "John", "symptom": "fever"}\n',
            '{"name": "Jane", "symptom": }\n',  # Malformed
            '{"name": "Bob", "symptom": "headache"}\n'
        ]
        jsonl_file.write_text("".join(lines))
        
        # Load JSON lines (should skip malformed line)
        df = load_json(jsonl_file, json_lines=True)
        
        assert df is not None
        assert len(df) == 2  # Only 2 valid lines
        assert df.iloc[0]["name"] == "John"
        assert df.iloc[1]["name"] == "Bob"
    
    def test_load_json_empty_array(self, tmp_path):
        """Test loading JSON with empty array."""
        json_file = tmp_path / "empty_array.json"
        json_file.write_text("[]")
        
        df = load_json(json_file)
        
        # Empty array should return empty DataFrame
        assert df is not None
        assert len(df) == 0
    
    def test_load_json_nested_structure(self, tmp_path):
        """Test loading nested JSON structure."""
        json_file = tmp_path / "nested.json"
        data = {
            "scheme": {
                "id": "ayushman-bharat",
                "name": "Ayushman Bharat",
                "eligibility": {
                    "income": 300000,
                    "ration_card": True
                }
            }
        }
        json_file.write_text(json.dumps(data))
        
        # Load as dict (better for nested structures)
        result = load_json(json_file, as_dataframe=False)
        
        assert result is not None
        assert result["scheme"]["id"] == "ayushman-bharat"
        assert result["scheme"]["eligibility"]["income"] == 300000


# =============================================================================
# VALIDATOR TESTS - validate_text_length()
# =============================================================================

class TestValidateTextLength:
    """Test cases for validate_text_length() function."""
    
    def test_validate_text_length_valid(self):
        """Test validating text within length limits."""
        is_valid, msg = validate_text_length("I have fever", min_length=3, max_length=2000)
        
        assert is_valid is True
        assert msg == ""
    
    def test_validate_text_length_too_short(self):
        """Test validating text below minimum length."""
        is_valid, msg = validate_text_length("Hi", min_length=3, max_length=2000)
        
        assert is_valid is False
        assert "too short" in msg.lower()
        assert "2 characters" in msg
    
    def test_validate_text_length_too_long(self):
        """Test validating text exceeding maximum length."""
        long_text = "a" * 3000
        is_valid, msg = validate_text_length(long_text, min_length=3, max_length=2000)
        
        assert is_valid is False
        assert "too long" in msg.lower()
        assert "3000 characters" in msg
    
    def test_validate_text_length_at_boundary_min(self):
        """Test validating text exactly at minimum length."""
        is_valid, msg = validate_text_length("abc", min_length=3, max_length=2000)
        
        assert is_valid is True
        assert msg == ""
    
    def test_validate_text_length_at_boundary_max(self):
        """Test validating text exactly at maximum length."""
        text = "a" * 2000
        is_valid, msg = validate_text_length(text, min_length=3, max_length=2000)
        
        assert is_valid is True
        assert msg == ""
    
    def test_validate_text_length_none_input(self):
        """Test validating None input."""
        is_valid, msg = validate_text_length(None)
        
        assert is_valid is False
        assert "cannot be None" in msg
    
    def test_validate_text_length_empty_string(self):
        """Test validating empty string."""
        is_valid, msg = validate_text_length("", min_length=3, max_length=2000)
        
        assert is_valid is False
        assert "too short" in msg.lower()
    
    def test_validate_text_length_custom_limits(self):
        """Test validating with custom min/max limits."""
        is_valid, msg = validate_text_length("Test", min_length=1, max_length=10)
        
        assert is_valid is True
        
        is_valid, msg = validate_text_length("Test message that is too long", min_length=1, max_length=10)
        
        assert is_valid is False


# =============================================================================
# VALIDATOR TESTS - validate_format()
# =============================================================================

class TestValidateFormat:
    """Test cases for validate_format() function."""
    
    def test_validate_format_valid_english(self):
        """Test validating valid English text."""
        is_valid, msg = validate_format("I have fever and cough")
        
        assert is_valid is True
        assert msg == ""
    
    def test_validate_format_valid_hindi(self):
        """Test validating valid Hindi text."""
        is_valid, msg = validate_format("मुझे बुखार है")
        
        assert is_valid is True
        assert msg == ""
    
    def test_validate_format_with_newlines(self):
        """Test validating text with newlines (allowed)."""
        is_valid, msg = validate_format("Line 1\nLine 2\nLine 3")
        
        assert is_valid is True
        assert msg == ""
    
    def test_validate_format_with_tabs(self):
        """Test validating text with tabs (allowed)."""
        is_valid, msg = validate_format("Name:\tJohn\tAge:\t30")
        
        assert is_valid is True
        assert msg == ""
    
    def test_validate_format_with_control_characters(self):
        """Test validating text with invalid control characters."""
        is_valid, msg = validate_format("Hello\x00World")
        
        assert is_valid is False
        assert "control character" in msg.lower()
    
    def test_validate_format_empty_string(self):
        """Test validating empty string (valid format)."""
        is_valid, msg = validate_format("")
        
        # Empty string is valid format (but may fail length check)
        assert is_valid is True
        assert msg == ""
    
    def test_validate_format_none_input(self):
        """Test validating None input."""
        is_valid, msg = validate_format(None)
        
        assert is_valid is False
        assert "cannot be None" in msg
    
    def test_validate_format_mixed_languages(self):
        """Test validating mixed English-Hindi text."""
        is_valid, msg = validate_format("I have बुखार and सिरदर्द")
        
        assert is_valid is True
    
    def test_validate_format_with_punctuation(self):
        """Test validating text with punctuation and special characters."""
        is_valid, msg = validate_format("Hello! How are you? I'm fine, thanks.")
        
        assert is_valid is True
    
    def test_validate_format_with_numbers(self):
        """Test validating text with numbers."""
        is_valid, msg = validate_format("My temperature is 101.5°F")
        
        assert is_valid is True


# =============================================================================
# VALIDATOR TESTS - detect_language()
# =============================================================================

class TestDetectLanguage:
    """Test cases for detect_language() function."""
    
    def test_detect_language_english(self):
        """Test detecting English language."""
        lang = detect_language("I have fever and headache")
        
        assert lang == "en"
    
    def test_detect_language_hindi(self):
        """Test detecting Hindi language."""
        lang = detect_language("मुझे बुखार और सिरदर्द है")
        
        assert lang == "hi"
    
    def test_detect_language_mixed_english_dominant(self):
        """Test detecting mixed language (English dominant)."""
        lang = detect_language("I have बुखार")
        
        # English should be detected as dominant
        assert lang == "en"
    
    def test_detect_language_mixed_hindi_dominant(self):
        """Test detecting mixed language (Hindi dominant)."""
        lang = detect_language("मुझे fever है but ठीक हूँ")
        
        # Mixed language may return None or dominant language
        # Accept either "hi" or None for uncertain cases
        assert lang in ["hi", None]
    
    def test_detect_language_empty_string(self):
        """Test detecting language of empty string."""
        lang = detect_language("")
        
        assert lang is None
    
    def test_detect_language_whitespace_only(self):
        """Test detecting language of whitespace-only text."""
        lang = detect_language("   \n\t  ")
        
        assert lang is None
    
    def test_detect_language_numbers_only(self):
        """Test detecting language of numbers-only text."""
        lang = detect_language("123 456 789")
        
        assert lang is None
    
    def test_detect_language_punctuation_only(self):
        """Test detecting language of punctuation-only text."""
        lang = detect_language("!@# $%^ &*()")
        
        assert lang is None
    
    def test_detect_language_with_punctuation(self):
        """Test detecting language with punctuation mixed in."""
        lang = detect_language("Hello! How are you?")
        
        assert lang == "en"
    
    def test_detect_language_uncertain_mix(self):
        """Test detecting language with uncertain mix (50-50)."""
        # Create text with equal English and Hindi
        lang = detect_language("Hello मुझे World बुखार")
        
        # Should return None for uncertain cases
        # (or could return either, depending on implementation)
        assert lang in ["en", "hi", None]


# =============================================================================
# VALIDATOR TESTS - is_empty()
# =============================================================================

class TestIsEmpty:
    """Test cases for is_empty() function."""
    
    def test_is_empty_none(self):
        """Test checking if None is empty."""
        assert is_empty(None) is True
    
    def test_is_empty_empty_string(self):
        """Test checking if empty string is empty."""
        assert is_empty("") is True
    
    def test_is_empty_whitespace_only(self):
        """Test checking if whitespace-only string is empty."""
        assert is_empty("   ") is True
        assert is_empty("\t\n  ") is True
    
    def test_is_empty_valid_text(self):
        """Test checking if valid text is not empty."""
        assert is_empty("Hello") is False
        assert is_empty("I have fever") is False
    
    def test_is_empty_text_with_surrounding_whitespace(self):
        """Test checking text with surrounding whitespace."""
        assert is_empty("  Hello  ") is False
    
    def test_is_empty_single_character(self):
        """Test checking single character."""
        assert is_empty("a") is False
    
    def test_is_empty_newline_only(self):
        """Test checking newline-only string."""
        assert is_empty("\n") is True
    
    def test_is_empty_tab_only(self):
        """Test checking tab-only string."""
        assert is_empty("\t") is True


# =============================================================================
# INTEGRATION TESTS - Combined utility usage
# =============================================================================

class TestUtilityIntegration:
    """Test cases for combined utility function usage."""
    
    def test_full_validation_pipeline(self):
        """Test full validation pipeline for user input."""
        user_message = "I have fever and headache for 2 days"
        
        # Step 1: Check if empty
        assert is_empty(user_message) is False
        
        # Step 2: Validate format
        is_valid, msg = validate_format(user_message)
        assert is_valid is True
        
        # Step 3: Validate length
        is_valid, msg = validate_text_length(user_message, min_length=3, max_length=2000)
        assert is_valid is True
        
        # Step 4: Detect language
        lang = detect_language(user_message)
        assert lang == "en"
    
    def test_invalid_input_pipeline(self):
        """Test validation pipeline with invalid input."""
        # Test with text containing control characters
        invalid_text = "Hello\x00World"
        
        # Should pass empty check
        assert is_empty(invalid_text) is False
        
        # Should fail format check
        is_valid, msg = validate_format(invalid_text)
        assert is_valid is False
    
    def test_load_and_validate_csv_data(self, tmp_path):
        """Test loading CSV and validating its contents."""
        # Create CSV with health queries
        csv_file = tmp_path / "queries.csv"
        csv_content = "query,language\nI have fever,en\nमुझे बुखार है,hi\n"
        csv_file.write_text(csv_content)
        
        # Load CSV
        df = load_csv(csv_file)
        assert df is not None
        
        # Validate each query
        for idx, row in df.iterrows():
            query = row["query"]
            expected_lang = row["language"]
            
            # Validate
            assert is_empty(query) is False
            is_valid, _ = validate_text_length(query)
            assert is_valid is True
            
            detected_lang = detect_language(query)
            assert detected_lang == expected_lang
    
    def test_load_and_validate_json_data(self, tmp_path):
        """Test loading JSON and validating its contents."""
        # Create JSON with symptom data
        json_file = tmp_path / "symptoms.json"
        data = {
            "symptoms": {
                "mild": ["Common cold", "Mild headache"],
                "urgent": ["Chest pain", "Severe bleeding"]
            }
        }
        json_file.write_text(json.dumps(data))
        
        # Load JSON
        result = load_json(json_file, as_dataframe=False)
        assert result is not None
        
        # Validate symptom text
        for severity, symptoms in result["symptoms"].items():
            for symptom in symptoms:
                assert is_empty(symptom) is False
                is_valid, _ = validate_format(symptom)
                assert is_valid is True


# =============================================================================
# EDGE CASES AND ERROR HANDLING
# =============================================================================

class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_unicode_handling(self, tmp_path):
        """Test handling of various Unicode characters."""
        # Create file with various Unicode
        json_file = tmp_path / "unicode.json"
        data = {
            "messages": [
                "English text",
                "मुझे बुखार है",  # Hindi
                "日本語",  # Japanese
                "Emoji: 😊🔥💊",
                "Mixed: Hello मुझे 😊"
            ]
        }
        json_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        
        # Load and validate
        result = load_json(json_file, as_dataframe=False)
        assert result is not None
        
        for msg in result["messages"]:
            # All should be valid format
            is_valid, _ = validate_format(msg)
            assert is_valid is True
    
    def test_boundary_conditions(self):
        """Test boundary conditions for validation."""
        # Minimum length boundary
        assert validate_text_length("abc", min_length=3, max_length=10)[0] is True
        assert validate_text_length("ab", min_length=3, max_length=10)[0] is False
        
        # Maximum length boundary
        text_max = "a" * 10
        assert validate_text_length(text_max, min_length=1, max_length=10)[0] is True
        
        text_over = "a" * 11
        assert validate_text_length(text_over, min_length=1, max_length=10)[0] is False
    
    def test_special_file_paths(self):
        """Test handling of special file paths."""
        # Test with Path object
        path_obj = Path("nonexistent.csv")
        assert load_csv(path_obj) is None
        
        # Test with absolute path
        assert load_csv("/tmp/nonexistent_file_xyz.json") is None
    
    def test_large_file_handling(self, tmp_path):
        """Test handling of large files with limited rows."""
        # Create large CSV
        csv_file = tmp_path / "large.csv"
        with open(csv_file, 'w') as f:
            f.write("id,data\n")
            for i in range(10000):
                f.write(f"{i},data{i}\n")
        
        # Load only first 100 rows
        df = load_csv(csv_file, nrows=100)
        
        assert df is not None
        assert len(df) == 100
