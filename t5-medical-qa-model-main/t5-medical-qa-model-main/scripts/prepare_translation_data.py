#!/usr/bin/env python3
"""
Script: prepare_translation_data.py
Purpose: Prepare Hindi translation training data for T5 fine-tuning (TASK-023)

This script:
1. Loads OPUS-100 English-Hindi translation pairs
2. Formats for T5 translation task
3. Creates bidirectional pairs (EN→HI and HI→EN)
4. Includes common health phrases from translations.json
5. Saves to JSON lines format with metadata

Author: HealthBuddy AI Team
Date: 2025-11-21
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple
import unicodedata


def validate_hindi_text(text: str) -> bool:
    """
    Validate that text contains valid Devanagari script (Hindi).
    
    Args:
        text: Text to validate
        
    Returns:
        True if text contains Devanagari characters, False otherwise
    """
    if not text or not text.strip():
        return False
    
    # Check if text contains at least some Devanagari characters
    devanagari_count = 0
    for char in text:
        if '\u0900' <= char <= '\u097F':  # Devanagari Unicode block
            devanagari_count += 1
    
    # At least 50% of non-space characters should be Devanagari
    non_space_chars = len([c for c in text if not c.isspace()])
    return devanagari_count > 0 and (devanagari_count / max(non_space_chars, 1)) >= 0.3


def is_health_related(text: str) -> bool:
    """
    Check if text is health-related.
    
    Args:
        text: Text to check
        
    Returns:
        True if text appears to be health-related
    """
    # Health-related keywords in English
    health_keywords_en = [
        'fever', 'pain', 'doctor', 'hospital', 'medicine', 'health', 'sick',
        'cough', 'cold', 'headache', 'stomach', 'chest', 'throat', 'dizzy',
        'weak', 'tired', 'ache', 'treatment', 'medical', 'symptom', 'disease',
        'infection', 'injury', 'drug', 'pill', 'tablet', 'consultation',
        'emergency', 'ambulance', 'clinic', 'pharmacy', 'nurse', 'patient',
        'diagnosis', 'therapy', 'surgery', 'blood', 'diabetes', 'pressure',
        'asthma', 'allergy', 'breathing', 'nausea', 'vomiting', 'diarrhea'
    ]
    
    # Health-related keywords in Hindi (transliterated)
    health_keywords_hi = [
        'बुखार', 'दर्द', 'डॉक्टर', 'अस्पताल', 'दवा', 'स्वास्थ्य', 'बीमार',
        'खांसी', 'सर्दी', 'सिर', 'पेट', 'सीने', 'गले', 'चक्कर',
        'कमजोर', 'थका', 'उपचार', 'चिकित्सा', 'लक्षण', 'बीमारी',
        'संक्रमण', 'दवाई', 'मरीज', 'नर्स', 'रक्त', 'मधुमेह',
        'दबाव', 'दमा', 'एलर्जी', 'सांस', 'मिचली', 'उल्टी', 'दस्त'
    ]
    
    text_lower = text.lower()
    
    # Check for English keywords
    for keyword in health_keywords_en:
        if keyword in text_lower:
            return True
    
    # Check for Hindi keywords
    for keyword in health_keywords_hi:
        if keyword in text:
            return True
    
    return False


def load_opus100_data(file_path: str) -> List[Dict[str, str]]:
    """
    Load OPUS-100 English-Hindi translation pairs.
    
    Args:
        file_path: Path to opus100_en_hi.json
        
    Returns:
        List of translation pair dictionaries
    """
    print(f"Loading OPUS-100 data from: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Loaded {len(data)} raw translation pairs")
    return data


def load_common_phrases(file_path: str) -> Dict[str, str]:
    """
    Load common health phrases from translations.json.
    
    Args:
        file_path: Path to translations.json
        
    Returns:
        Dictionary of translation mappings
    """
    print(f"Loading common health phrases from: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Loaded {len(data)} common phrase translations")
    return data


def filter_health_related(pairs: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Filter translation pairs to keep only health-related content.
    
    Args:
        pairs: List of translation pair dictionaries
        
    Returns:
        Filtered list of health-related pairs
    """
    print("Filtering for health-related content...")
    
    health_pairs = []
    for pair in pairs:
        en_text = pair.get('en', '')
        hi_text = pair.get('hi', '')
        
        # Validate Hindi text
        if not validate_hindi_text(hi_text):
            continue
        
        # Check if either English or Hindi text is health-related
        if is_health_related(en_text) or is_health_related(hi_text):
            health_pairs.append(pair)
    
    print(f"Filtered to {len(health_pairs)} health-related pairs")
    return health_pairs


def create_t5_translation_pairs(
    opus_pairs: List[Dict[str, str]],
    common_phrases: Dict[str, str],
    max_pairs: int = 1500
) -> List[Dict[str, str]]:
    """
    Create T5-formatted translation pairs (bidirectional).
    
    Args:
        opus_pairs: OPUS-100 translation pairs
        common_phrases: Common health phrase translations
        max_pairs: Maximum number of pairs to create per direction
        
    Returns:
        List of T5-formatted translation pairs
    """
    print("Creating T5-formatted translation pairs...")
    
    t5_pairs = []
    seen_inputs = set()  # Track to avoid duplicates
    
    # Add pairs from OPUS-100 data
    for pair in opus_pairs[:max_pairs]:
        en_text = pair['en'].strip()
        hi_text = pair['hi'].strip()
        
        # Skip if empty
        if not en_text or not hi_text:
            continue
        
        # English to Hindi
        en_to_hi_input = f"translate English to Hindi: {en_text}"
        if en_to_hi_input not in seen_inputs:
            t5_pairs.append({
                "input": en_to_hi_input,
                "output": hi_text,
                "direction": "en_to_hi",
                "source": "opus100"
            })
            seen_inputs.add(en_to_hi_input)
        
        # Hindi to English
        hi_to_en_input = f"translate Hindi to English: {hi_text}"
        if hi_to_en_input not in seen_inputs:
            t5_pairs.append({
                "input": hi_to_en_input,
                "output": en_text,
                "direction": "hi_to_en",
                "source": "opus100"
            })
            seen_inputs.add(hi_to_en_input)
    
    # Add common health phrases from translations.json
    for key, value in common_phrases.items():
        if ':' in key:
            parts = key.split(':')
            if len(parts) >= 3:
                source_lang = parts[0]
                target_lang = parts[1]
                source_text = ':'.join(parts[2:])
                
                if source_lang == 'en' and target_lang == 'hi':
                    input_text = f"translate English to Hindi: {source_text}"
                    if input_text not in seen_inputs:
                        t5_pairs.append({
                            "input": input_text,
                            "output": value,
                            "direction": "en_to_hi",
                            "source": "common_phrases"
                        })
                        seen_inputs.add(input_text)
                
                elif source_lang == 'hi' and target_lang == 'en':
                    input_text = f"translate Hindi to English: {source_text}"
                    if input_text not in seen_inputs:
                        t5_pairs.append({
                            "input": input_text,
                            "output": value,
                            "direction": "hi_to_en",
                            "source": "common_phrases"
                        })
                        seen_inputs.add(input_text)
    
    print(f"Created {len(t5_pairs)} T5-formatted translation pairs")
    return t5_pairs


def verify_encoding(pairs: List[Dict[str, str]]) -> Tuple[bool, List[str]]:
    """
    Verify that all Hindi text is valid UTF-8.
    
    Args:
        pairs: List of translation pairs
        
    Returns:
        Tuple of (all_valid, list_of_issues)
    """
    print("Verifying UTF-8 encoding...")
    
    issues = []
    
    for i, pair in enumerate(pairs):
        try:
            # Try to encode and decode
            pair['input'].encode('utf-8').decode('utf-8')
            pair['output'].encode('utf-8').decode('utf-8')
            
            # Check for valid Unicode normalization
            unicodedata.normalize('NFC', pair['input'])
            unicodedata.normalize('NFC', pair['output'])
            
        except (UnicodeEncodeError, UnicodeDecodeError) as e:
            issues.append(f"Pair {i}: {str(e)}")
    
    if issues:
        print(f"⚠️  Found {len(issues)} encoding issues")
    else:
        print("✅ All text is valid UTF-8")
    
    return len(issues) == 0, issues


def save_translation_pairs(
    pairs: List[Dict[str, str]],
    output_path: str
) -> None:
    """
    Save translation pairs to JSON lines format.
    
    Args:
        pairs: List of translation pairs
        output_path: Path to output file
    """
    print(f"Saving translation pairs to: {output_path}")
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Save as JSON lines
    with open(output_path, 'w', encoding='utf-8') as f:
        for pair in pairs:
            # Remove metadata fields before saving
            clean_pair = {
                "input": pair["input"],
                "output": pair["output"]
            }
            f.write(json.dumps(clean_pair, ensure_ascii=False) + '\n')
    
    print(f"✅ Saved {len(pairs)} translation pairs")


def create_metadata(
    pairs: List[Dict[str, str]],
    output_path: str
) -> None:
    """
    Create metadata file for translation pairs.
    
    Args:
        pairs: List of translation pairs
        output_path: Path to metadata file
    """
    print("Creating metadata...")
    
    # Count by direction
    en_to_hi_count = sum(1 for p in pairs if p.get('direction') == 'en_to_hi')
    hi_to_en_count = sum(1 for p in pairs if p.get('direction') == 'hi_to_en')
    
    # Count by source
    opus_count = sum(1 for p in pairs if p.get('source') == 'opus100')
    phrases_count = sum(1 for p in pairs if p.get('source') == 'common_phrases')
    
    # Get sample translations (5 from each direction)
    en_to_hi_samples = [
        {"input": p["input"], "output": p["output"]}
        for p in pairs if p.get('direction') == 'en_to_hi'
    ][:5]
    
    hi_to_en_samples = [
        {"input": p["input"], "output": p["output"]}
        for p in pairs if p.get('direction') == 'hi_to_en'
    ][:5]
    
    # Calculate statistics
    avg_input_length = sum(len(p["input"]) for p in pairs) / len(pairs)
    avg_output_length = sum(len(p["output"]) for p in pairs) / len(pairs)
    
    metadata = {
        "task": "TASK-023: Hindi Translation Data Preparation",
        "created_at": datetime.now().isoformat(),
        "total_pairs": len(pairs),
        "breakdown": {
            "en_to_hi": en_to_hi_count,
            "hi_to_en": hi_to_en_count
        },
        "sources": {
            "opus100": opus_count,
            "common_phrases": phrases_count
        },
        "statistics": {
            "avg_input_length_chars": round(avg_input_length, 2),
            "avg_output_length_chars": round(avg_output_length, 2)
        },
        "sample_translations": {
            "en_to_hi": en_to_hi_samples,
            "hi_to_en": hi_to_en_samples
        },
        "encoding": "UTF-8",
        "format": "JSON lines (one pair per line)"
    }
    
    # Save metadata
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved metadata to: {output_path}")


def main():
    """Main execution function."""
    print("=" * 80)
    print("TASK-023: HINDI TRANSLATION DATA PREPARATION")
    print("=" * 80)
    print()
    
    # Define paths
    project_root = Path(__file__).parent.parent
    opus_path = project_root / "data" / "raw" / "opus100_en_hi.json"
    phrases_path = project_root / "data" / "translations.json"
    output_path = project_root / "data" / "processed" / "translation_pairs.json"
    metadata_path = project_root / "data" / "processed" / "translation_pairs_meta.json"
    
    # Step 1: Load data
    opus_pairs = load_opus100_data(str(opus_path))
    common_phrases = load_common_phrases(str(phrases_path))
    
    # Step 2: Filter for health-related content
    health_pairs = filter_health_related(opus_pairs)
    
    # Step 3: Create T5-formatted pairs
    t5_pairs = create_t5_translation_pairs(health_pairs, common_phrases)
    
    # Step 4: Verify encoding
    all_valid, issues = verify_encoding(t5_pairs)
    if not all_valid:
        print("\n⚠️  Encoding Issues Found:")
        for issue in issues[:10]:  # Show first 10 issues
            print(f"  - {issue}")
        print()
    
    # Step 5: Save translation pairs
    save_translation_pairs(t5_pairs, str(output_path))
    
    # Step 6: Create metadata
    create_metadata(t5_pairs, str(metadata_path))
    
    # Step 7: Summary
    print()
    print("=" * 80)
    print("✅ TRANSLATION DATA PREPARATION COMPLETE")
    print("=" * 80)
    print()
    print("Summary:")
    print(f"  Total pairs created: {len(t5_pairs)}")
    print(f"  EN→HI pairs: {sum(1 for p in t5_pairs if p.get('direction') == 'en_to_hi')}")
    print(f"  HI→EN pairs: {sum(1 for p in t5_pairs if p.get('direction') == 'hi_to_en')}")
    print(f"  Output file: {output_path}")
    print(f"  File size: {os.path.getsize(output_path) / 1024:.2f} KB")
    print(f"  Metadata: {metadata_path}")
    print(f"  Encoding: UTF-8 ✅" if all_valid else "  Encoding: Issues found ⚠️")
    print()
    
    # Display sample translations
    print("Sample Translations (EN→HI):")
    for i, pair in enumerate([p for p in t5_pairs if p.get('direction') == 'en_to_hi'][:3], 1):
        print(f"  {i}. Input:  {pair['input']}")
        print(f"     Output: {pair['output']}")
        print()
    
    print("Sample Translations (HI→EN):")
    for i, pair in enumerate([p for p in t5_pairs if p.get('direction') == 'hi_to_en'][:3], 1):
        print(f"  {i}. Input:  {pair['input']}")
        print(f"     Output: {pair['output']}")
        print()
    
    print("Next steps:")
    print("  1. Review translation_pairs.json for quality")
    print("  2. Use with t5_training_data.json for multi-task training")
    print("  3. Fine-tune T5 model on combined dataset")
    print()


if __name__ == "__main__":
    main()
