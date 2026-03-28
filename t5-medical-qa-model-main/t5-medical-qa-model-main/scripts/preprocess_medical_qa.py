"""
Medical Q&A Data Preprocessing Script

TASK-020: Preprocess Medical Q&A Dataset
TASK-021: Format for T5 Input

This script performs the following operations:
1. Loads MedMCQA dataset from data/raw/medmcqa.csv
2. Cleans and preprocesses the data:
   - Removes HTML tags and markdown formatting
   - Normalizes whitespace
   - Filters questions >10 words minimum
   - Removes duplicate Q&A pairs
   - Extracts question + explanation columns
   - Removes entries with missing explanations
3. Saves cleaned data to data/processed/medical_qa_clean.csv
4. Converts to T5 format with medical disclaimer
5. Saves to data/processed/t5_training_data.json (JSON lines format)
6. Creates metadata file with statistics

Usage:
    python scripts/preprocess_medical_qa.py
"""

import json
import logging
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.utils.data_loader import load_csv
from src.utils.validators import is_empty, validate_format, validate_text_length

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Medical disclaimer to add to all responses
MEDICAL_DISCLAIMER = (
    " [Note: This is educational information only. "
    "Consult a qualified healthcare professional for medical advice.]"
)


def clean_text(text: str) -> str:
    """
    Clean and normalize text by removing HTML, markdown, and normalizing whitespace.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text string
    """
    if not isinstance(text, str):
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Remove markdown formatting
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)  # Bold
    text = re.sub(r'\*([^*]+)\*', r'\1', text)  # Italic
    text = re.sub(r'__([^_]+)__', r'\1', text)  # Underline
    text = re.sub(r'_([^_]+)_', r'\1', text)  # Italic underscore
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)  # Links
    
    # Remove markdown headers
    text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)  # Multiple spaces/newlines to single space
    text = text.strip()
    
    # Remove bullet points
    text = re.sub(r'^[\*\-\+]\s+', '', text, flags=re.MULTILINE)
    
    return text


def has_minimum_words(text: str, min_words: int = 10) -> bool:
    """
    Check if text has minimum number of words.
    
    Args:
        text: Text to check
        min_words: Minimum word count (default: 10)
        
    Returns:
        True if text has >= min_words words
    """
    if not text:
        return False
    
    words = text.split()
    return len(words) >= min_words


def preprocess_medmcqa(input_path: Path, output_path: Path) -> Tuple[pd.DataFrame, Dict]:
    """
    Preprocess MedMCQA dataset (TASK-020).
    
    Args:
        input_path: Path to raw MedMCQA CSV file
        output_path: Path to save cleaned CSV file
        
    Returns:
        Tuple of (cleaned DataFrame, statistics dict)
    """
    logger.info("=" * 80)
    logger.info("TASK-020: Preprocessing Medical Q&A Dataset")
    logger.info("=" * 80)
    
    # Load CSV file
    logger.info(f"Loading data from: {input_path}")
    df = load_csv(input_path)
    
    if df is None:
        logger.error("Failed to load CSV file")
        return None, {}
    
    initial_rows = len(df)
    logger.info(f"Initial dataset: {initial_rows:,} rows")
    logger.info(f"Columns: {list(df.columns)}")
    
    # Statistics dictionary
    stats = {
        "initial_rows": initial_rows,
        "initial_columns": len(df.columns),
        "columns": list(df.columns),
    }
    
    # Extract question and explanation columns
    logger.info("\n1. Extracting question and explanation columns...")
    if 'question' not in df.columns or 'exp' not in df.columns:
        logger.error("Required columns 'question' and 'exp' not found")
        return None, stats
    
    df_clean = df[['question', 'exp']].copy()
    df_clean.columns = ['question', 'answer']
    logger.info(f"   Extracted columns: question, answer")
    
    # Remove entries with missing explanations
    logger.info("\n2. Removing entries with missing explanations...")
    before = len(df_clean)
    df_clean = df_clean.dropna(subset=['answer'])
    df_clean = df_clean[~df_clean['answer'].apply(is_empty)]
    after = len(df_clean)
    removed = before - after
    stats["missing_explanations_removed"] = removed
    logger.info(f"   Removed {removed:,} rows with missing explanations ({removed/before*100:.1f}%)")
    logger.info(f"   Remaining: {after:,} rows")
    
    # Remove entries with missing questions
    logger.info("\n3. Removing entries with missing questions...")
    before = len(df_clean)
    df_clean = df_clean.dropna(subset=['question'])
    df_clean = df_clean[~df_clean['question'].apply(is_empty)]
    after = len(df_clean)
    removed = before - after
    stats["missing_questions_removed"] = removed
    logger.info(f"   Removed {removed:,} rows with missing questions ({removed/before*100:.1f}%)")
    logger.info(f"   Remaining: {after:,} rows")
    
    # Clean text (remove HTML, markdown, normalize whitespace)
    logger.info("\n4. Cleaning text (removing HTML, markdown, normalizing whitespace)...")
    df_clean['question'] = df_clean['question'].apply(clean_text)
    df_clean['answer'] = df_clean['answer'].apply(clean_text)
    logger.info(f"   Text cleaning complete")
    
    # Filter questions with minimum 10 words
    logger.info("\n5. Filtering questions with minimum 10 words...")
    before = len(df_clean)
    df_clean = df_clean[df_clean['question'].apply(lambda x: has_minimum_words(x, 10))]
    after = len(df_clean)
    removed = before - after
    stats["short_questions_removed"] = removed
    logger.info(f"   Removed {removed:,} rows with <10 words ({removed/before*100:.1f}%)")
    logger.info(f"   Remaining: {after:,} rows")
    
    # Remove duplicate Q&A pairs (exact matches)
    logger.info("\n6. Removing duplicate Q&A pairs (exact matches)...")
    before = len(df_clean)
    df_clean = df_clean.drop_duplicates(subset=['question', 'answer'], keep='first')
    after = len(df_clean)
    removed = before - after
    stats["duplicates_removed"] = removed
    logger.info(f"   Removed {removed:,} duplicate rows ({removed/before*100:.1f}%)")
    logger.info(f"   Remaining: {after:,} rows")
    
    # Validate format for remaining entries
    logger.info("\n7. Validating text format...")
    before = len(df_clean)
    valid_mask = df_clean.apply(
        lambda row: validate_format(row['question'])[0] and validate_format(row['answer'])[0],
        axis=1
    )
    df_clean = df_clean[valid_mask]
    after = len(df_clean)
    removed = before - after
    stats["invalid_format_removed"] = removed
    if removed > 0:
        logger.info(f"   Removed {removed:,} rows with invalid format ({removed/before*100:.1f}%)")
    logger.info(f"   Remaining: {after:,} rows")
    
    # Target output: 5K-10K high-quality examples
    # If we have more than 10K, sample randomly to keep dataset manageable
    target_max = 10000
    if len(df_clean) > target_max:
        logger.info(f"\n8. Sampling {target_max:,} rows (target: 5K-10K examples)...")
        df_clean = df_clean.sample(n=target_max, random_state=42)
        stats["sampled_to"] = target_max
        logger.info(f"   Sampled to {target_max:,} rows")
    
    final_rows = len(df_clean)
    stats["final_rows"] = final_rows
    stats["total_removed"] = initial_rows - final_rows
    stats["retention_rate"] = f"{final_rows/initial_rows*100:.1f}%"
    
    # Calculate average lengths
    stats["avg_question_length"] = int(df_clean['question'].str.len().mean())
    stats["avg_answer_length"] = int(df_clean['answer'].str.len().mean())
    stats["avg_question_words"] = int(df_clean['question'].str.split().str.len().mean())
    stats["avg_answer_words"] = int(df_clean['answer'].str.split().str.len().mean())
    
    # Save cleaned data
    logger.info(f"\n9. Saving cleaned data to: {output_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(output_path, index=False, encoding='utf-8')
    file_size = output_path.stat().st_size / (1024 * 1024)  # MB
    stats["output_file_size_mb"] = f"{file_size:.2f}"
    logger.info(f"   Saved {final_rows:,} rows to {output_path}")
    logger.info(f"   File size: {file_size:.2f} MB")
    
    # Log summary statistics
    logger.info("\n" + "=" * 80)
    logger.info("TASK-020 PREPROCESSING SUMMARY")
    logger.info("=" * 80)
    logger.info(f"Initial rows:                    {stats['initial_rows']:>10,}")
    logger.info(f"Missing explanations removed:    {stats['missing_explanations_removed']:>10,}")
    logger.info(f"Missing questions removed:       {stats['missing_questions_removed']:>10,}")
    logger.info(f"Short questions removed (<10w):  {stats['short_questions_removed']:>10,}")
    logger.info(f"Duplicates removed:              {stats['duplicates_removed']:>10,}")
    logger.info(f"Invalid format removed:          {stats['invalid_format_removed']:>10,}")
    if 'sampled_to' in stats:
        logger.info(f"Sampled to target:               {stats['sampled_to']:>10,}")
    logger.info(f"{'─' * 80}")
    logger.info(f"Final rows:                      {stats['final_rows']:>10,}")
    logger.info(f"Total removed:                   {stats['total_removed']:>10,}")
    logger.info(f"Retention rate:                  {stats['retention_rate']:>10}")
    logger.info(f"\nAverage question length:         {stats['avg_question_length']:>10,} chars")
    logger.info(f"Average answer length:           {stats['avg_answer_length']:>10,} chars")
    logger.info(f"Average question words:          {stats['avg_question_words']:>10,} words")
    logger.info(f"Average answer words:            {stats['avg_answer_words']:>10,} words")
    logger.info(f"Output file size:                {stats['output_file_size_mb']:>10} MB")
    logger.info("=" * 80)
    
    return df_clean, stats


def format_for_t5(df: pd.DataFrame, output_path: Path, metadata_path: Path) -> Dict:
    """
    Format cleaned data for T5 input (TASK-021).
    
    Args:
        df: Cleaned DataFrame with 'question' and 'answer' columns
        output_path: Path to save T5-formatted JSON lines file
        metadata_path: Path to save metadata JSON file
        
    Returns:
        Metadata dictionary with statistics
    """
    logger.info("\n" + "=" * 80)
    logger.info("TASK-021: Formatting for T5 Input")
    logger.info("=" * 80)
    
    logger.info(f"Input rows: {len(df):,}")
    
    # Convert to T5 format
    logger.info("\n1. Converting to T5 format...")
    t5_data = []
    
    for idx, row in df.iterrows():
        question = row['question']
        answer = row['answer']
        
        # Skip if empty
        if is_empty(question) or is_empty(answer):
            continue
        
        # Add medical disclaimer if not already present
        if "[Note:" not in answer and "disclaimer" not in answer.lower():
            answer = answer + MEDICAL_DISCLAIMER
        
        # Format as T5 input/output
        t5_entry = {
            "input": f"question: {question}",
            "output": answer
        }
        
        t5_data.append(t5_entry)
    
    logger.info(f"   Formatted {len(t5_data):,} entries for T5")
    
    # Verify all entries have non-empty input and output
    logger.info("\n2. Verifying entries have non-empty input and output...")
    valid_entries = []
    for entry in t5_data:
        if not is_empty(entry['input']) and not is_empty(entry['output']):
            valid_entries.append(entry)
    
    if len(valid_entries) < len(t5_data):
        logger.warning(f"   Removed {len(t5_data) - len(valid_entries)} entries with empty fields")
    
    t5_data = valid_entries
    logger.info(f"   Verified {len(t5_data):,} valid entries")
    
    # Save to JSON lines format (one JSON per line)
    logger.info(f"\n3. Saving to JSON lines format: {output_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        for entry in t5_data:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    file_size = output_path.stat().st_size / (1024 * 1024)  # MB
    logger.info(f"   Saved {len(t5_data):,} entries to {output_path}")
    logger.info(f"   File size: {file_size:.2f} MB")
    
    # Calculate metadata
    logger.info("\n4. Calculating metadata...")
    input_lengths = [len(entry['input']) for entry in t5_data]
    output_lengths = [len(entry['output']) for entry in t5_data]
    
    metadata = {
        "total_samples": len(t5_data),
        "format": "JSON lines (one JSON per line)",
        "created_at": datetime.now().isoformat(),
        "input_format": "question: {question_text}",
        "output_format": "{answer_text} [Note: This is educational information only...]",
        "statistics": {
            "avg_input_length_chars": int(sum(input_lengths) / len(input_lengths)),
            "avg_output_length_chars": int(sum(output_lengths) / len(output_lengths)),
            "min_input_length": min(input_lengths),
            "max_input_length": max(input_lengths),
            "min_output_length": min(output_lengths),
            "max_output_length": max(output_lengths),
        },
        "sample_entries": t5_data[:5],  # First 5 samples
        "file_size_mb": f"{file_size:.2f}"
    }
    
    # Save metadata
    logger.info(f"\n5. Saving metadata to: {metadata_path}")
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    logger.info(f"   Metadata saved to {metadata_path}")
    
    # Log summary statistics
    logger.info("\n" + "=" * 80)
    logger.info("TASK-021 T5 FORMATTING SUMMARY")
    logger.info("=" * 80)
    logger.info(f"Total samples:                   {metadata['total_samples']:>10,}")
    logger.info(f"Average input length:            {metadata['statistics']['avg_input_length_chars']:>10,} chars")
    logger.info(f"Average output length:           {metadata['statistics']['avg_output_length_chars']:>10,} chars")
    logger.info(f"Min input length:                {metadata['statistics']['min_input_length']:>10,} chars")
    logger.info(f"Max input length:                {metadata['statistics']['max_input_length']:>10,} chars")
    logger.info(f"Min output length:               {metadata['statistics']['min_output_length']:>10,} chars")
    logger.info(f"Max output length:               {metadata['statistics']['max_output_length']:>10,} chars")
    logger.info(f"Output file size:                {metadata['file_size_mb']:>10} MB")
    logger.info("=" * 80)
    
    return metadata


def main():
    """Main preprocessing pipeline."""
    logger.info("\n" + "=" * 80)
    logger.info("MEDICAL Q&A PREPROCESSING PIPELINE")
    logger.info("TASK-020: Preprocess Medical Q&A Dataset")
    logger.info("TASK-021: Format for T5 Input")
    logger.info("=" * 80)
    logger.info(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Define paths
    project_root = Path(__file__).parent.parent
    input_csv = project_root / "data/raw/medmcqa.csv"
    output_csv = project_root / "data/processed/medical_qa_clean.csv"
    output_json = project_root / "data/processed/t5_training_data.json"
    metadata_json = project_root / "data/processed/t5_training_data_meta.json"
    
    # Check if input file exists
    if not input_csv.exists():
        logger.error(f"Input file not found: {input_csv}")
        logger.error("Please ensure MedMCQA dataset is downloaded to data/raw/medmcqa.csv")
        return
    
    try:
        # TASK-020: Preprocess medical Q&A dataset
        df_clean, stats = preprocess_medmcqa(input_csv, output_csv)
        
        if df_clean is None or len(df_clean) == 0:
            logger.error("Preprocessing failed or resulted in empty dataset")
            return
        
        # TASK-021: Format for T5 input
        metadata = format_for_t5(df_clean, output_json, metadata_json)
        
        # Display sample T5-formatted pairs
        logger.info("\n" + "=" * 80)
        logger.info("SAMPLE T5-FORMATTED PAIRS (First 3)")
        logger.info("=" * 80)
        for i, sample in enumerate(metadata['sample_entries'][:3], 1):
            logger.info(f"\n--- Sample {i} ---")
            logger.info(f"Input:  {sample['input'][:150]}...")
            logger.info(f"Output: {sample['output'][:150]}...")
        
        # Final summary
        logger.info("\n" + "=" * 80)
        logger.info("PREPROCESSING COMPLETE")
        logger.info("=" * 80)
        logger.info(f"✅ Cleaned data saved:     {output_csv}")
        logger.info(f"   - Rows: {stats['final_rows']:,}")
        logger.info(f"   - Size: {stats['output_file_size_mb']} MB")
        logger.info(f"\n✅ T5 training data saved: {output_json}")
        logger.info(f"   - Samples: {metadata['total_samples']:,}")
        logger.info(f"   - Size: {metadata['file_size_mb']} MB")
        logger.info(f"\n✅ Metadata saved:         {metadata_json}")
        logger.info(f"\nEnd time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"Error during preprocessing: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
