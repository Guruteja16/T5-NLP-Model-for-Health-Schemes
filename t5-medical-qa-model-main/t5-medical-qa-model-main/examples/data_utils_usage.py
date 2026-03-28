"""
Example usage of data utilities for HealthBuddy AI.

This script demonstrates how to use the data_loader and validators modules.
"""

import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.utils.data_loader import load_csv, load_json
from src.utils.validators import (
    detect_language,
    is_empty,
    validate_format,
    validate_text_length,
)


def example_data_loading():
    """Example: Loading CSV and JSON files."""
    print("=" * 60)
    print("EXAMPLE 1: Data Loading")
    print("=" * 60)

    # Load CSV file
    print("\n1. Loading CSV file (MedMCQA dataset):")
    df = load_csv("data/raw/medmcqa.csv", nrows=5)
    if df is not None:
        print(f"   ✅ Loaded {len(df)} rows")
        print(f"   Columns: {list(df.columns)}")
        print(f"\n   First question: {df.iloc[0]['question'][:80]}...")
    else:
        print("   ❌ Failed to load CSV")

    # Load JSON file
    print("\n2. Loading JSON file (schemes):")
    schemes = load_json("data/schemes.json", as_dataframe=False)
    if schemes is not None:
        print(f"   ✅ Loaded {len(schemes['schemes'])} schemes")
        print(f"   First scheme: {schemes['schemes'][0]['name']}")
    else:
        print("   ❌ Failed to load JSON")

    # Load JSON as DataFrame
    print("\n3. Loading JSON as DataFrame (processed data):")
    df = load_json("data/processed/symptom_advice_pairs.json")
    if df is not None:
        print(f"   ✅ Loaded {len(df)} rows as DataFrame")
        print(f"   Columns: {list(df.columns)[:5]}")
    else:
        print("   ❌ Failed to load JSON")


def example_text_validation():
    """Example: Validating text input."""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Text Validation")
    print("=" * 60)

    # Test cases
    test_inputs = [
        "I have fever and cough for 3 days",
        "मुझे बुखार है",
        "Hi",  # Too short
        "a" * 3000,  # Too long
        "",  # Empty
        "   ",  # Whitespace only
        "Hello\x00World",  # Control characters
    ]

    for i, text in enumerate(test_inputs, 1):
        print(f"\n{i}. Testing: '{text[:50]}...' " if len(text) > 50 else f"\n{i}. Testing: '{text}'")

        # Check if empty
        if is_empty(text):
            print("   ❌ Text is empty or whitespace-only")
            continue

        # Validate format
        is_valid, msg = validate_format(text)
        if not is_valid:
            print(f"   ❌ Invalid format: {msg}")
            continue

        # Validate length
        is_valid, msg = validate_text_length(text, min_length=3, max_length=2000)
        if not is_valid:
            print(f"   ❌ Invalid length: {msg}")
            continue

        # Detect language
        lang = detect_language(text)
        print(f"   ✅ Valid text, Language: {lang or 'Unknown'}")


def example_validation_pipeline():
    """Example: Full validation pipeline for user input."""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Full Validation Pipeline")
    print("=" * 60)

    # Simulate user inputs
    user_inputs = [
        ("I have fever and headache for 2 days", "en"),
        ("मुझे बुखार और सिरदर्द है", "hi"),
    ]

    for text, expected_lang in user_inputs:
        print(f"\n🔍 Processing user input: '{text}'")

        # Step 1: Check if empty
        if is_empty(text):
            print("   ❌ REJECTED: Empty input")
            continue

        # Step 2: Validate format
        is_valid, msg = validate_format(text)
        if not is_valid:
            print(f"   ❌ REJECTED: {msg}")
            continue

        # Step 3: Validate length
        is_valid, msg = validate_text_length(text, min_length=3, max_length=2000)
        if not is_valid:
            print(f"   ❌ REJECTED: {msg}")
            continue

        # Step 4: Detect language
        detected_lang = detect_language(text)
        if detected_lang is None:
            print("   ⚠️  WARNING: Could not detect language")
        elif detected_lang != expected_lang:
            print(f"   ⚠️  WARNING: Expected {expected_lang}, detected {detected_lang}")
        else:
            print(f"   ✅ Language detected: {detected_lang}")

        print("   ✅ ACCEPTED: Ready for model processing")


def example_error_handling():
    """Example: Error handling for invalid inputs."""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Error Handling")
    print("=" * 60)

    # Non-existent file
    print("\n1. Loading non-existent file:")
    df = load_csv("nonexistent.csv")
    print(f"   Result: {df}")  # Should be None

    # Invalid encoding
    print("\n2. Validating text with control characters:")
    is_valid, msg = validate_format("Hello\x00World")
    print(f"   Valid: {is_valid}")
    print(f"   Message: {msg}")

    # Text too short
    print("\n3. Validating text that's too short:")
    is_valid, msg = validate_text_length("Hi", min_length=3)
    print(f"   Valid: {is_valid}")
    print(f"   Message: {msg}")

    # None input
    print("\n4. Validating None input:")
    empty = is_empty(None)
    print(f"   Is empty: {empty}")


def example_real_world_usage():
    """Example: Real-world usage in HealthBuddy AI."""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Real-world Usage Scenario")
    print("=" * 60)

    # Load training data
    print("\n1. Loading training data for model fine-tuning:")
    training_data = load_csv("data/raw/medmcqa.csv")
    if training_data is not None:
        print(f"   ✅ Loaded {len(training_data)} training examples")

        # Validate first few questions
        print("\n2. Validating training examples:")
        valid_count = 0
        for idx in range(min(5, len(training_data))):
            question = training_data.iloc[idx]["question"]

            # Validate
            if not is_empty(question):
                is_valid, _ = validate_format(question)
                if is_valid:
                    is_valid, _ = validate_text_length(question, min_length=10)
                    if is_valid:
                        valid_count += 1

        print(f"   ✅ {valid_count}/5 examples passed validation")

    # Load government schemes
    print("\n3. Loading government schemes data:")
    schemes = load_json("data/schemes.json", as_dataframe=False)
    if schemes is not None:
        print(f"   ✅ Loaded {len(schemes['schemes'])} schemes")
        for scheme in schemes["schemes"][:2]:
            print(f"   - {scheme['name']}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("DATA UTILITIES - EXAMPLE USAGE")
    print("=" * 60)

    # Run all examples
    example_data_loading()
    example_text_validation()
    example_validation_pipeline()
    example_error_handling()
    example_real_world_usage()

    print("\n" + "=" * 60)
    print("✅ All examples completed successfully!")
    print("=" * 60)
    print()
