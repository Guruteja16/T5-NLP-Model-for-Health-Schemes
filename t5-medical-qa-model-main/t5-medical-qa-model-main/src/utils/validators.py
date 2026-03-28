"""
Text validation utilities for HealthBuddy AI.

Provides functions to validate text length, format, language, and emptiness.
"""

import logging
import re
import unicodedata
from typing import Optional, Tuple

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def validate_text_length(
    text: str,
    min_length: int = 3,
    max_length: int = 2000,
) -> Tuple[bool, str]:
    """
    Validate text length against minimum and maximum character limits.

    Args:
        text: Input text to validate
        min_length: Minimum character length (default: 3)
        max_length: Maximum character length (default: 2000)

    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if text length is within bounds
        - error_message: Empty string if valid, error description if invalid

    Examples:
        >>> # Valid text
        >>> is_valid, msg = validate_text_length("I have fever")
        >>> print(is_valid)  # True
        >>> print(msg)       # ""

        >>> # Too short
        >>> is_valid, msg = validate_text_length("Hi")
        >>> print(is_valid)  # False
        >>> print(msg)       # "Text too short: 2 characters (minimum: 3)"

        >>> # Too long
        >>> long_text = "a" * 3000
        >>> is_valid, msg = validate_text_length(long_text)
        >>> print(is_valid)  # False
        >>> print(msg)       # "Text too long: 3000 characters (maximum: 2000)"

        >>> # Custom limits
        >>> is_valid, msg = validate_text_length("Test", min_length=1, max_length=10)
        >>> print(is_valid)  # True
    """
    if text is None:
        logger.debug("Validation failed: text is None")
        return False, "Text cannot be None"

    text_length = len(text)

    if text_length < min_length:
        error_msg = f"Text too short: {text_length} characters (minimum: {min_length})"
        logger.debug(error_msg)
        return False, error_msg

    if text_length > max_length:
        error_msg = f"Text too long: {text_length} characters (maximum: {max_length})"
        logger.debug(error_msg)
        return False, error_msg

    return True, ""


def validate_format(text: str) -> Tuple[bool, str]:
    """
    Validate text format for proper encoding and content.

    Checks for:
    - Control characters (except common whitespace)
    - Binary/non-text content
    - Valid Unicode encoding
    - Printable characters

    Args:
        text: Input text to validate

    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if text format is valid
        - error_message: Empty string if valid, error description if invalid

    Examples:
        >>> # Valid text
        >>> is_valid, msg = validate_format("I have fever and cough")
        >>> print(is_valid)  # True

        >>> # Valid text with newlines
        >>> is_valid, msg = validate_format("Line 1\\nLine 2")
        >>> print(is_valid)  # True

        >>> # Valid Hindi text
        >>> is_valid, msg = validate_format("मुझे बुखार है")
        >>> print(is_valid)  # True

        >>> # Invalid control characters
        >>> is_valid, msg = validate_format("Hello\\x00World")
        >>> print(is_valid)  # False
        >>> print(msg)       # "Text contains invalid control characters"

        >>> # Binary content
        >>> is_valid, msg = validate_format("\\xff\\xfe")
        >>> print(is_valid)  # False
    """
    if text is None:
        logger.debug("Validation failed: text is None")
        return False, "Text cannot be None"

    if not text:
        return True, ""  # Empty string is valid format

    try:
        # Check if text can be encoded/decoded properly
        text.encode("utf-8").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError) as e:
        error_msg = f"Invalid Unicode encoding: {str(e)}"
        logger.debug(error_msg)
        return False, error_msg

    # Check for control characters (except allowed whitespace)
    # Allow: \n (newline), \r (carriage return), \t (tab)
    allowed_control_chars = {"\n", "\r", "\t"}
    for char in text:
        if unicodedata.category(char).startswith("C") and char not in allowed_control_chars:
            error_msg = f"Text contains invalid control characters: {repr(char)}"
            logger.debug(error_msg)
            return False, error_msg

    # Check if text contains mostly printable characters
    # Allow unicode letters, numbers, punctuation, and whitespace
    printable_count = sum(
        1
        for char in text
        if unicodedata.category(char) not in ("Cc", "Cf", "Cs", "Co", "Cn")
        or char in allowed_control_chars
    )

    if printable_count < len(text) * 0.9:  # 90% threshold
        error_msg = "Text contains too many non-printable characters (possible binary content)"
        logger.debug(error_msg)
        return False, error_msg

    return True, ""


def detect_language(text: str) -> Optional[str]:
    """
    Detect language of text (English or Hindi).

    Uses character range analysis to detect language.
    Returns 'en' for English, 'hi' for Hindi, or None if uncertain.

    Args:
        text: Input text to analyze

    Returns:
        - "en" if English detected
        - "hi" if Hindi (Devanagari script) detected
        - None if language cannot be determined or text is invalid

    Examples:
        >>> # English text
        >>> lang = detect_language("I have fever")
        >>> print(lang)  # "en"

        >>> # Hindi text
        >>> lang = detect_language("मुझे बुखार है")
        >>> print(lang)  # "hi"

        >>> # Mixed text (English dominant)
        >>> lang = detect_language("I have बुखार")
        >>> print(lang)  # "en"

        >>> # Empty or whitespace
        >>> lang = detect_language("")
        >>> print(lang)  # None

        >>> # Numbers and punctuation only
        >>> lang = detect_language("123 !@#")
        >>> print(lang)  # None
    """
    if not text or not text.strip():
        logger.debug("Language detection failed: empty or whitespace text")
        return None

    # Remove whitespace, numbers, and punctuation for analysis
    clean_text = "".join(
        char
        for char in text
        if unicodedata.category(char).startswith("L")  # Letters only
    )

    if not clean_text:
        logger.debug("Language detection failed: no letters found")
        return None

    # Count character scripts
    devanagari_count = 0  # Hindi
    latin_count = 0  # English

    for char in clean_text:
        # Check Unicode blocks
        code_point = ord(char)

        # Devanagari Unicode block: U+0900 to U+097F
        if 0x0900 <= code_point <= 0x097F:
            devanagari_count += 1
        # Basic Latin (A-Z, a-z): U+0041 to U+007A
        elif (0x0041 <= code_point <= 0x005A) or (0x0061 <= code_point <= 0x007A):
            latin_count += 1

    total_detected = devanagari_count + latin_count

    if total_detected == 0:
        logger.debug("Language detection failed: no Latin or Devanagari characters found")
        return None

    # Determine language based on majority (>60% threshold)
    devanagari_ratio = devanagari_count / total_detected
    latin_ratio = latin_count / total_detected

    if devanagari_ratio > 0.6:
        logger.debug(f"Detected Hindi (Devanagari: {devanagari_ratio:.1%})")
        return "hi"
    elif latin_ratio > 0.6:
        logger.debug(f"Detected English (Latin: {latin_ratio:.1%})")
        return "en"
    else:
        # Mixed or uncertain
        logger.debug(
            f"Language uncertain (Hindi: {devanagari_ratio:.1%}, English: {latin_ratio:.1%})"
        )
        return None


def is_empty(text: Optional[str]) -> bool:
    """
    Check if text is empty, whitespace-only, or None.

    Args:
        text: Input text to check

    Returns:
        True if text is None, empty string, or whitespace-only
        False if text contains non-whitespace characters

    Examples:
        >>> # None
        >>> is_empty(None)
        True

        >>> # Empty string
        >>> is_empty("")
        True

        >>> # Whitespace only
        >>> is_empty("   ")
        True

        >>> # Newlines and tabs
        >>> is_empty("\\n\\t  ")
        True

        >>> # Valid text
        >>> is_empty("Hello")
        False

        >>> # Text with surrounding whitespace
        >>> is_empty("  Hello  ")
        False
    """
    if text is None:
        return True

    if not text or not text.strip():
        return True

    return False


if __name__ == "__main__":
    # Example usage
    print("=== Text Validators Examples ===\n")

    # Example 1: validate_text_length
    print("1. Text Length Validation:")
    test_cases = [
        ("I have fever", 3, 2000),
        ("Hi", 3, 2000),  # Too short
        ("a" * 3000, 3, 2000),  # Too long
    ]
    for text, min_len, max_len in test_cases:
        is_valid, msg = validate_text_length(
            text[:50] + "..." if len(text) > 50 else text,
            min_len,
            max_len,
        )
        print(f"   Text: '{text[:30]}...' -> Valid: {is_valid}")
        if msg:
            print(f"   Error: {msg}")
    print()

    # Example 2: validate_format
    print("2. Format Validation:")
    test_cases = [
        "I have fever and cough",
        "Line 1\nLine 2",
        "मुझे बुखार है",
        "Hello\x00World",  # Control character
    ]
    for text in test_cases:
        is_valid, msg = validate_format(text)
        print(f"   Text: '{text[:30]}' -> Valid: {is_valid}")
        if msg:
            print(f"   Error: {msg}")
    print()

    # Example 3: detect_language
    print("3. Language Detection:")
    test_cases = [
        "I have fever",
        "मुझे बुखार है",
        "I have बुखार",
        "",
        "123 !@#",
    ]
    for text in test_cases:
        lang = detect_language(text)
        print(f"   Text: '{text}' -> Language: {lang}")
    print()

    # Example 4: is_empty
    print("4. Empty Check:")
    test_cases = [None, "", "   ", "\n\t  ", "Hello", "  Hello  "]
    for text in test_cases:
        empty = is_empty(text)
        print(f"   Text: {repr(text)} -> Empty: {empty}")
    print()

    # Example 5: Full validation pipeline
    print("5. Full Validation Pipeline:")
    test_message = "I have fever and headache for 2 days"
    print(f"   Input: '{test_message}'")

    # Check if empty
    if is_empty(test_message):
        print("   ❌ Text is empty")
    else:
        print("   ✅ Text is not empty")

        # Check format
        is_valid, msg = validate_format(test_message)
        if not is_valid:
            print(f"   ❌ Invalid format: {msg}")
        else:
            print("   ✅ Valid format")

            # Check length
            is_valid, msg = validate_text_length(test_message)
            if not is_valid:
                print(f"   ❌ Invalid length: {msg}")
            else:
                print("   ✅ Valid length")

                # Detect language
                lang = detect_language(test_message)
                print(f"   ✅ Detected language: {lang}")
