#!/usr/bin/env python3
"""
TASK-025: Split combined training data into train/val/test sets (80/10/10)

This script:
1. Loads all training data sources (Q&A, symptoms, translations)
2. Combines and shuffles data with reproducible seed
3. Splits into train/val/test with stratification by task type
4. Saves splits as JSON lines files
5. Generates split summary statistics
"""

import json
import random
from pathlib import Path
from collections import Counter
from typing import Dict, List, Tuple
import sys

# Set random seed for reproducibility
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# Define paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
PROCESSED_DIR = DATA_DIR / "processed"
SPLITS_DIR = DATA_DIR / "splits"

# Input files
T5_QA_FILE = PROCESSED_DIR / "t5_training_data.json"
SYMPTOM_FILE = PROCESSED_DIR / "symptom_advice_pairs.json"
TRANSLATION_FILE = PROCESSED_DIR / "translation_pairs.json"

# Output files
TRAIN_FILE = SPLITS_DIR / "train.json"
VAL_FILE = SPLITS_DIR / "val.json"
TEST_FILE = SPLITS_DIR / "test.json"
SUMMARY_FILE = SPLITS_DIR / "split_summary.txt"


def classify_task_type(sample: Dict[str, str]) -> str:
    """Classify sample into task type for stratification"""
    input_text = sample.get("input", "")
    
    if input_text.startswith("translate"):
        return "translation"
    elif "symptoms are" in input_text.lower():
        return "symptom_advice"
    elif input_text.startswith("question:"):
        return "medical_qa"
    else:
        return "other"


def load_data() -> List[Dict[str, str]]:
    """Load all training data sources"""
    all_data = []
    
    print("📂 Loading data sources...")
    
    # Load T5 Q&A data (JSON lines)
    print(f"  Loading {T5_QA_FILE.name}...")
    with open(T5_QA_FILE, "r", encoding="utf-8") as f:
        qa_data = [json.loads(line) for line in f]
    print(f"    ✅ Loaded {len(qa_data):,} Q&A pairs")
    all_data.extend(qa_data)
    
    # Load symptom advice pairs (JSON with metadata)
    print(f"  Loading {SYMPTOM_FILE.name}...")
    with open(SYMPTOM_FILE, "r", encoding="utf-8") as f:
        symptom_json = json.load(f)
        symptom_data = symptom_json["training_pairs"]
    print(f"    ✅ Loaded {len(symptom_data):,} symptom pairs")
    all_data.extend(symptom_data)
    
    # Load translation pairs (JSON lines)
    print(f"  Loading {TRANSLATION_FILE.name}...")
    with open(TRANSLATION_FILE, "r", encoding="utf-8") as f:
        translation_data = [json.loads(line) for line in f]
    print(f"    ✅ Loaded {len(translation_data):,} translation pairs")
    all_data.extend(translation_data)
    
    print(f"\n📊 Total samples: {len(all_data):,}\n")
    return all_data


def stratified_split(
    data: List[Dict[str, str]], 
    train_ratio: float = 0.8, 
    val_ratio: float = 0.1
) -> Tuple[List[Dict], List[Dict], List[Dict]]:
    """
    Split data with stratification by task type
    
    Args:
        data: List of training samples
        train_ratio: Proportion for training set (default 0.8)
        val_ratio: Proportion for validation set (default 0.1)
        
    Returns:
        Tuple of (train_data, val_data, test_data)
    """
    # Group samples by task type
    task_groups = {}
    for sample in data:
        task_type = classify_task_type(sample)
        if task_type not in task_groups:
            task_groups[task_type] = []
        task_groups[task_type].append(sample)
    
    print("🔍 Task type distribution:")
    for task, samples in task_groups.items():
        print(f"  {task}: {len(samples):,} samples")
    print()
    
    # Split each group proportionally
    train_data = []
    val_data = []
    test_data = []
    
    for task_type, samples in task_groups.items():
        # Shuffle samples within each task type
        random.shuffle(samples)
        
        n = len(samples)
        train_end = int(n * train_ratio)
        val_end = train_end + int(n * val_ratio)
        
        train_data.extend(samples[:train_end])
        val_data.extend(samples[train_end:val_end])
        test_data.extend(samples[val_end:])
    
    # Final shuffle to mix task types
    random.shuffle(train_data)
    random.shuffle(val_data)
    random.shuffle(test_data)
    
    return train_data, val_data, test_data


def save_split(data: List[Dict[str, str]], filepath: Path):
    """Save split as JSON lines file"""
    with open(filepath, "w", encoding="utf-8") as f:
        for sample in data:
            json.dump(sample, f, ensure_ascii=False)
            f.write("\n")


def calculate_split_stats(data: List[Dict[str, str]], split_name: str) -> Dict:
    """Calculate statistics for a data split"""
    stats = {
        "split_name": split_name,
        "total_samples": len(data),
        "task_distribution": Counter(classify_task_type(s) for s in data),
        "avg_input_length": sum(len(s["input"]) for s in data) / len(data) if data else 0,
        "avg_output_length": sum(len(s["output"]) for s in data) / len(data) if data else 0,
        "min_input_length": min(len(s["input"]) for s in data) if data else 0,
        "max_input_length": max(len(s["input"]) for s in data) if data else 0,
        "min_output_length": min(len(s["output"]) for s in data) if data else 0,
        "max_output_length": max(len(s["output"]) for s in data) if data else 0,
    }
    return stats


def generate_summary(train_stats: Dict, val_stats: Dict, test_stats: Dict):
    """Generate and save split summary"""
    total_samples = train_stats["total_samples"] + val_stats["total_samples"] + test_stats["total_samples"]
    
    summary_lines = [
        "=" * 80,
        "DATA SPLIT SUMMARY - TASK-025",
        "=" * 80,
        "",
        f"Random Seed: {RANDOM_SEED}",
        f"Split Strategy: Stratified by task type (80/10/10)",
        f"Total Samples: {total_samples:,}",
        "",
        "=" * 80,
        "SPLIT SIZES",
        "=" * 80,
        "",
        f"Train Set:      {train_stats['total_samples']:>6,} samples ({train_stats['total_samples']/total_samples*100:>5.2f}%)",
        f"Validation Set: {val_stats['total_samples']:>6,} samples ({val_stats['total_samples']/total_samples*100:>5.2f}%)",
        f"Test Set:       {test_stats['total_samples']:>6,} samples ({test_stats['total_samples']/total_samples*100:>5.2f}%)",
        "",
        "=" * 80,
        "TASK TYPE DISTRIBUTION",
        "=" * 80,
        "",
    ]
    
    # Calculate task distributions
    all_tasks = set(train_stats["task_distribution"].keys()) | \
                set(val_stats["task_distribution"].keys()) | \
                set(test_stats["task_distribution"].keys())
    
    for task in sorted(all_tasks):
        train_count = train_stats["task_distribution"].get(task, 0)
        val_count = val_stats["task_distribution"].get(task, 0)
        test_count = test_stats["task_distribution"].get(task, 0)
        task_total = train_count + val_count + test_count
        
        summary_lines.extend([
            f"{task.upper()}:",
            f"  Train: {train_count:>6,} ({train_count/task_total*100:>5.2f}% of {task})",
            f"  Val:   {val_count:>6,} ({val_count/task_total*100:>5.2f}% of {task})",
            f"  Test:  {test_count:>6,} ({test_count/task_total*100:>5.2f}% of {task})",
            f"  Total: {task_total:>6,}",
            "",
        ])
    
    # Class balance check
    summary_lines.extend([
        "=" * 80,
        "CLASS BALANCE CHECK",
        "=" * 80,
        "",
    ])
    
    for task in sorted(all_tasks):
        train_count = train_stats["task_distribution"].get(task, 0)
        val_count = val_stats["task_distribution"].get(task, 0)
        test_count = test_stats["task_distribution"].get(task, 0)
        task_total = train_count + val_count + test_count
        
        percentage = (task_total / total_samples) * 100
        balance_status = "✅ BALANCED" if percentage <= 70 else "⚠️ IMBALANCED"
        summary_lines.append(f"{task}: {percentage:.2f}% {balance_status}")
    
    summary_lines.extend([
        "",
        "=" * 80,
        "TEXT LENGTH STATISTICS",
        "=" * 80,
        "",
    ])
    
    for stats in [train_stats, val_stats, test_stats]:
        summary_lines.extend([
            f"{stats['split_name'].upper()} SET:",
            f"  Input:  avg={stats['avg_input_length']:.1f}, min={stats['min_input_length']}, max={stats['max_input_length']}",
            f"  Output: avg={stats['avg_output_length']:.1f}, min={stats['min_output_length']}, max={stats['max_output_length']}",
            "",
        ])
    
    summary_lines.extend([
        "=" * 80,
        "FILES CREATED",
        "=" * 80,
        "",
        f"✅ {TRAIN_FILE.relative_to(BASE_DIR)}",
        f"✅ {VAL_FILE.relative_to(BASE_DIR)}",
        f"✅ {TEST_FILE.relative_to(BASE_DIR)}",
        f"✅ {SUMMARY_FILE.relative_to(BASE_DIR)}",
        "",
        "=" * 80,
        "✅ TASK-025 COMPLETED SUCCESSFULLY",
        "=" * 80,
    ])
    
    summary_text = "\n".join(summary_lines)
    
    # Save to file
    with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
        f.write(summary_text)
    
    # Print to console
    print(summary_text)


def main():
    """Main execution function"""
    print("\n" + "=" * 80)
    print("TASK-025: Split Training Data into Train/Val/Test Sets")
    print("=" * 80 + "\n")
    
    # Create splits directory
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✅ Created directory: {SPLITS_DIR.relative_to(BASE_DIR)}\n")
    
    # Load all data
    all_data = load_data()
    
    # Perform stratified split
    print("🔀 Performing stratified split (80/10/10)...")
    train_data, val_data, test_data = stratified_split(all_data)
    
    print(f"  Train: {len(train_data):,} samples")
    print(f"  Val:   {len(val_data):,} samples")
    print(f"  Test:  {len(test_data):,} samples\n")
    
    # Save splits
    print("💾 Saving splits...")
    save_split(train_data, TRAIN_FILE)
    print(f"  ✅ Saved {TRAIN_FILE.relative_to(BASE_DIR)}")
    
    save_split(val_data, VAL_FILE)
    print(f"  ✅ Saved {VAL_FILE.relative_to(BASE_DIR)}")
    
    save_split(test_data, TEST_FILE)
    print(f"  ✅ Saved {TEST_FILE.relative_to(BASE_DIR)}\n")
    
    # Calculate statistics
    print("📊 Calculating statistics...")
    train_stats = calculate_split_stats(train_data, "train")
    val_stats = calculate_split_stats(val_data, "validation")
    test_stats = calculate_split_stats(test_data, "test")
    print()
    
    # Generate summary
    generate_summary(train_stats, val_stats, test_stats)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
