# Google Colab Workflow: Loading Preprocessed Data from Google Drive

## Overview

This guide covers the complete workflow for:
1. **Saving** preprocessed data to Google Drive (from `preprocessing.ipynb`)
2. **Loading** saved data in a new session (in `training.ipynb`)
3. **Memory optimization** for T5 training
4. **GPU configuration** for T4/A100

---

## Part 1: Understanding the Workflow

### Session Lifecycle in Google Colab

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        PREPROCESSING SESSION                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│  1. Mount Google Drive                                                        │
│  2. Download & process raw datasets                                          │
│  3. Clean, filter, deduplicate                                               │
│  4. Split into train/val/test                                                │
│  5. Save to Google Drive (/content/drive/MyDrive/healthbuddy-ai/)           │
│  6. Session can end safely - data persists!                                  │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼ (Data persists in Google Drive)
┌─────────────────────────────────────────────────────────────────────────────┐
│                          TRAINING SESSION                                     │
├─────────────────────────────────────────────────────────────────────────────┤
│  1. Mount Google Drive                                                        │
│  2. Load preprocessed data from Google Drive                                 │
│  3. Tokenize dataset                                                         │
│  4. Train model with checkpointing to Drive                                  │
│  5. Save final model to Drive                                                │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Google Drive Directory Structure

```
/content/drive/MyDrive/healthbuddy-ai/
├── data_huggingface/              # HuggingFace Dataset format (RECOMMENDED)
│   ├── dataset_info.json
│   ├── train/
│   │   └── data-00000-of-00001.arrow
│   ├── validation/
│   │   └── data-00000-of-00001.arrow
│   └── test/
│       └── data-00000-of-00001.arrow
├── data/                          # JSON format (backup)
│   ├── train.json
│   ├── validation.json
│   ├── test.json
│   └── README.md
├── checkpoints/                   # Training checkpoints
│   ├── checkpoint-1000/
│   ├── checkpoint-2000/
│   └── ...
├── models/                        # Final trained models
├── cache/                         # Tokenization cache
└── logs/                          # Training logs
```

---

## Part 2: Saving Data to Google Drive (preprocessing.ipynb)

### Step 1: Mount Google Drive

```python
# ============================================================================
# GOOGLE DRIVE MOUNT - Add at the beginning of preprocessing.ipynb
# ============================================================================
from google.colab import drive

# Mount Google Drive
drive.mount('/content/drive', force_remount=False)
print("✅ Google Drive mounted successfully!")

# Create project directory structure
import os

BASE_DIR = "/content/drive/MyDrive/healthbuddy-ai"
DATA_HF_DIR = os.path.join(BASE_DIR, "data_huggingface")
DATA_JSON_DIR = os.path.join(BASE_DIR, "data")
CHECKPOINTS_DIR = os.path.join(BASE_DIR, "checkpoints")
CACHE_DIR = os.path.join(BASE_DIR, "cache")

# Create all directories
for dir_path in [DATA_HF_DIR, DATA_JSON_DIR, CHECKPOINTS_DIR, CACHE_DIR]:
    os.makedirs(dir_path, exist_ok=True)
    print(f"✅ Created: {dir_path}")
```

### Step 2: Save Preprocessed Data

```python
# ============================================================================
# SAVE TO GOOGLE DRIVE - After preprocessing is complete
# ============================================================================
import json
from datasets import DatasetDict

# Assuming dataset_dict is your processed DatasetDict with train/validation/test splits

# METHOD 1: Save as HuggingFace Dataset (RECOMMENDED - faster loading)
print("📦 Saving HuggingFace Dataset format...")
dataset_dict.save_to_disk(DATA_HF_DIR)
print(f"✅ Saved to: {DATA_HF_DIR}")

# METHOD 2: Also save as JSON (portable backup)
print("\n📦 Saving JSON format...")
for split_name in ['train', 'validation', 'test']:
    # Convert to list of dictionaries
    split_data = dataset_dict[split_name].to_pandas().to_dict('records')
    
    # Save to JSON
    json_path = os.path.join(DATA_JSON_DIR, f"{split_name}.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(split_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ {split_name}.json: {len(split_data):,} examples")

# VERIFICATION: Check files were saved
print("\n🔍 Verifying saved files...")
for dir_path in [DATA_HF_DIR, DATA_JSON_DIR]:
    if os.path.exists(dir_path):
        files = os.listdir(dir_path)
        total_size = sum(os.path.getsize(os.path.join(dir_path, f)) 
                        for f in files if os.path.isfile(os.path.join(dir_path, f)))
        print(f"  📁 {dir_path}")
        print(f"     Files: {len(files)}, Size: {total_size / 1024 / 1024:.1f} MB")
```

### Step 3: Generate Dataset Info (Metadata)

```python
# ============================================================================
# GENERATE METADATA - Useful for quick verification
# ============================================================================
import json
from datetime import datetime

metadata = {
    "created_at": datetime.now().isoformat(),
    "splits": {
        "train": len(dataset_dict['train']),
        "validation": len(dataset_dict['validation']),
        "test": len(dataset_dict['test'])
    },
    "columns": dataset_dict['train'].column_names,
    "task_types": list(set(dataset_dict['train']['task_type'])),
    "format": "HuggingFace Dataset + JSON backup",
    "preprocessing_notebook": "preprocessing.ipynb"
}

metadata_path = os.path.join(BASE_DIR, "dataset_metadata.json")
with open(metadata_path, 'w') as f:
    json.dump(metadata, f, indent=2)

print(f"✅ Metadata saved to: {metadata_path}")
print(json.dumps(metadata, indent=2))
```

---

## Part 3: Loading Data from Google Drive (training.ipynb)

### Step 1: Mount Google Drive in New Session

```python
# ============================================================================
# CELL 1: GOOGLE DRIVE SETUP - Run this FIRST in training.ipynb
# ============================================================================
import os
import sys

print("=" * 80)
print("🔗 GOOGLE DRIVE SETUP FOR TRAINING")
print("=" * 80)

# Detect environment
IS_COLAB = False
try:
    from google.colab import drive
    IS_COLAB = True
    print("✅ Google Colab environment detected")
except ImportError:
    print("⚠️ Not running on Google Colab")

# Mount Google Drive
if IS_COLAB:
    print("\n📁 Mounting Google Drive...")
    drive.mount('/content/drive', force_remount=False)
    print("✅ Google Drive mounted!")
    
    # Define paths
    BASE_DIR = "/content/drive/MyDrive/healthbuddy-ai"
    DATA_HF_DIR = os.path.join(BASE_DIR, "data_huggingface")
    DATA_JSON_DIR = os.path.join(BASE_DIR, "data")
    CHECKPOINTS_DIR = os.path.join(BASE_DIR, "checkpoints")
    CACHE_DIR = os.path.join(BASE_DIR, "cache")
    MODELS_DIR = os.path.join(BASE_DIR, "models")
else:
    # Local environment paths
    BASE_DIR = "./healthbuddy-ai"
    DATA_HF_DIR = "./healthbuddy_training_data"
    DATA_JSON_DIR = "./healthbuddy_training_data_json"
    CHECKPOINTS_DIR = "./checkpoints"
    CACHE_DIR = "./cache"
    MODELS_DIR = "./models"

# Create directories if they don't exist
for dir_path in [CHECKPOINTS_DIR, CACHE_DIR, MODELS_DIR]:
    os.makedirs(dir_path, exist_ok=True)

print(f"\n📂 Directory Configuration:")
print(f"   Base:        {BASE_DIR}")
print(f"   Data (HF):   {DATA_HF_DIR}")
print(f"   Data (JSON): {DATA_JSON_DIR}")
print(f"   Checkpoints: {CHECKPOINTS_DIR}")
print(f"   Cache:       {CACHE_DIR}")
print(f"   Models:      {MODELS_DIR}")
```

### Step 2: Verify Data Exists

```python
# ============================================================================
# CELL 2: VERIFY PREPROCESSED DATA EXISTS
# ============================================================================
import json

print("=" * 80)
print("🔍 VERIFYING PREPROCESSED DATA")
print("=" * 80)

def check_data_location(hf_path, json_path):
    """Check which data format is available and return the best option."""
    
    # Check HuggingFace format (preferred)
    hf_exists = os.path.exists(os.path.join(hf_path, "dataset_info.json"))
    
    # Check JSON format
    json_exists = all(
        os.path.exists(os.path.join(json_path, f"{split}.json"))
        for split in ['train', 'validation', 'test']
    )
    
    return {
        "hf_available": hf_exists,
        "hf_path": hf_path if hf_exists else None,
        "json_available": json_exists,
        "json_path": json_path if json_exists else None,
        "preferred_format": "huggingface" if hf_exists else ("json" if json_exists else None)
    }

# Check data availability
data_check = check_data_location(DATA_HF_DIR, DATA_JSON_DIR)

print(f"\n📊 Data Availability:")
print(f"   HuggingFace format: {'✅ Available' if data_check['hf_available'] else '❌ Not found'}")
print(f"   JSON format:        {'✅ Available' if data_check['json_available'] else '❌ Not found'}")

if data_check['preferred_format']:
    print(f"\n✅ Will use: {data_check['preferred_format'].upper()} format")
    
    # Load metadata if available
    metadata_path = os.path.join(BASE_DIR, "dataset_metadata.json")
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        print(f"\n📋 Dataset Metadata:")
        print(f"   Created: {metadata.get('created_at', 'Unknown')}")
        print(f"   Splits: {metadata.get('splits', {})}")
        print(f"   Columns: {metadata.get('columns', [])}")
else:
    print("\n❌ ERROR: No preprocessed data found!")
    print("\n🔧 To fix this:")
    print("   1. Run preprocessing.ipynb first")
    print("   2. Make sure data was saved to Google Drive")
    print(f"   3. Expected location: {DATA_HF_DIR}")
    raise FileNotFoundError("Preprocessed data not found. Run preprocessing.ipynb first.")
```

### Step 3: Load HuggingFace Dataset from Google Drive

```python
# ============================================================================
# CELL 3: LOAD DATA FROM GOOGLE DRIVE
# ============================================================================
from datasets import load_from_disk, DatasetDict
import time

print("=" * 80)
print("📥 LOADING PREPROCESSED DATA FROM GOOGLE DRIVE")
print("=" * 80)

start_time = time.time()

# Load HuggingFace Dataset (RECOMMENDED - much faster)
if data_check['hf_available']:
    print(f"\n📦 Loading HuggingFace Dataset from: {DATA_HF_DIR}")
    
    dataset_dict = load_from_disk(DATA_HF_DIR)
    
    load_time = time.time() - start_time
    
    print(f"\n✅ Dataset loaded in {load_time:.2f} seconds!")
    print(f"\n📊 Dataset Summary:")
    print(f"   Train:      {len(dataset_dict['train']):,} examples")
    print(f"   Validation: {len(dataset_dict['validation']):,} examples")
    print(f"   Test:       {len(dataset_dict['test']):,} examples")
    print(f"   Total:      {sum(len(dataset_dict[s]) for s in dataset_dict):,} examples")
    print(f"\n📋 Columns: {dataset_dict['train'].column_names}")

# Fallback to JSON if HuggingFace format not available
elif data_check['json_available']:
    print(f"\n📦 Loading JSON format from: {DATA_JSON_DIR}")
    print("   (HuggingFace format not found, using JSON fallback)")
    
    from datasets import Dataset
    import json
    
    splits = {}
    for split_name in ['train', 'validation', 'test']:
        json_path = os.path.join(DATA_JSON_DIR, f"{split_name}.json")
        print(f"   Loading {split_name}...", end=" ", flush=True)
        
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        splits[split_name] = Dataset.from_list(data)
        print(f"✅ {len(data):,} examples")
    
    dataset_dict = DatasetDict(splits)
    
    load_time = time.time() - start_time
    print(f"\n✅ Dataset loaded in {load_time:.2f} seconds!")

# Verify data structure
print("\n🔍 Verifying data structure...")
sample = dataset_dict['train'][0]
required_columns = ['input', 'output', 'task_type']

for col in required_columns:
    if col in sample:
        print(f"   ✅ '{col}' present")
    else:
        print(f"   ❌ '{col}' MISSING - training may fail!")

# Show sample
print(f"\n📝 Sample entry:")
print(f"   Task: {sample.get('task_type', 'N/A')}")
print(f"   Input: {str(sample.get('input', 'N/A'))[:100]}...")
print(f"   Output: {str(sample.get('output', 'N/A'))[:100]}...")
```

---

## Part 4: Memory Optimization Tips for T5 Training

### 4.1 Pre-Training Memory Cleanup

```python
# ============================================================================
# MEMORY OPTIMIZATION - Run before training
# ============================================================================
import gc
import torch

def clear_memory():
    """Aggressive memory cleanup"""
    # Python garbage collection
    gc.collect()
    
    # CUDA memory cleanup
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.synchronize()
    
    # Report memory status
    if torch.cuda.is_available():
        allocated = torch.cuda.memory_allocated() / 1e9
        reserved = torch.cuda.memory_reserved() / 1e9
        print(f"🧹 GPU Memory: {allocated:.2f} GB allocated, {reserved:.2f} GB reserved")

# Run cleanup
clear_memory()
```

### 4.2 Gradient Checkpointing

```python
# Enable gradient checkpointing to reduce memory usage by ~40%
model.gradient_checkpointing_enable()

# When loading model
model = T5ForConditionalGeneration.from_pretrained(
    "google/flan-t5-base",
    use_cache=False  # Required when using gradient checkpointing
)
```

### 4.3 Mixed Precision Training

```python
# For T4 GPU (FP16 recommended)
training_args = TrainingArguments(
    fp16=True,
    bf16=False,
    ...
)

# For A100 GPU (BF16 recommended)
training_args = TrainingArguments(
    fp16=False,
    bf16=True,
    ...
)
```

### 4.4 Optimal Batch Sizes by GPU

| GPU | VRAM | T5-Small Batch | T5-Base Batch | T5-Large Batch |
|-----|------|----------------|---------------|----------------|
| T4 | 15GB | 16-32 | 4-8 | 1-2 |
| A100 40GB | 40GB | 64-128 | 16-32 | 4-8 |
| A100 80GB | 80GB | 128-256 | 32-64 | 8-16 |

### 4.5 Gradient Accumulation

```python
# Effective batch size = per_device_batch_size × gradient_accumulation_steps
# Example: batch_size=4, accumulation=4 → effective batch_size=16

training_args = TrainingArguments(
    per_device_train_batch_size=4,       # Fits in GPU memory
    gradient_accumulation_steps=4,        # Accumulate 4 steps
    # Effective batch size = 4 × 4 = 16
    ...
)
```

---

## Part 5: GPU-Specific Configurations

### 5.1 T4 GPU Configuration (Colab Free/Pro)

```python
# ============================================================================
# T4 GPU OPTIMIZED CONFIGURATION
# ============================================================================
from transformers import TrainingArguments

T4_TRAINING_ARGS = TrainingArguments(
    output_dir=CHECKPOINTS_DIR,
    
    # Batch size (T4 has 15GB VRAM)
    per_device_train_batch_size=4,        # Safe for T5-base
    per_device_eval_batch_size=8,
    gradient_accumulation_steps=4,        # Effective batch = 16
    
    # Learning rate
    learning_rate=2e-5,
    warmup_ratio=0.1,
    
    # Epochs and steps
    num_train_epochs=3,
    save_steps=1000,
    eval_steps=1000,
    logging_steps=100,
    
    # Memory optimization
    fp16=True,                            # T4 supports FP16 well
    bf16=False,                           # T4 doesn't fully support BF16
    dataloader_num_workers=2,             # Colab has limited CPU
    dataloader_pin_memory=True,
    
    # Checkpointing
    save_total_limit=3,                   # Keep last 3 checkpoints
    load_best_model_at_end=True,
    
    # Evaluation
    eval_strategy="steps",
    metric_for_best_model="eval_loss",
    greater_is_better=False,
    
    # Reproducibility
    seed=42,
)
```

### 5.2 A100 GPU Configuration (Colab Pro+)

```python
# ============================================================================
# A100 GPU OPTIMIZED CONFIGURATION
# ============================================================================
A100_TRAINING_ARGS = TrainingArguments(
    output_dir=CHECKPOINTS_DIR,
    
    # Batch size (A100 has 40-80GB VRAM)
    per_device_train_batch_size=16,       # Much larger batches possible
    per_device_eval_batch_size=32,
    gradient_accumulation_steps=2,        # Effective batch = 32
    
    # Learning rate
    learning_rate=3e-5,                   # Can use slightly higher LR
    warmup_ratio=0.1,
    
    # Epochs and steps
    num_train_epochs=3,
    save_steps=500,                       # Save more frequently (faster training)
    eval_steps=500,
    logging_steps=50,
    
    # Memory optimization
    fp16=False,
    bf16=True,                            # A100 has excellent BF16 support
    dataloader_num_workers=4,
    dataloader_pin_memory=True,
    
    # Checkpointing
    save_total_limit=5,
    load_best_model_at_end=True,
    
    # Evaluation
    eval_strategy="steps",
    metric_for_best_model="eval_loss",
    greater_is_better=False,
    
    # Reproducibility
    seed=42,
)
```

### 5.3 Auto-Detect GPU and Configure

```python
# ============================================================================
# AUTO-DETECT GPU AND CONFIGURE
# ============================================================================
import torch

def get_optimal_config():
    """Auto-detect GPU and return optimal configuration."""
    
    if not torch.cuda.is_available():
        return {
            "device": "cpu",
            "batch_size": 2,
            "accumulation": 8,
            "fp16": False,
            "bf16": False,
            "num_workers": 2
        }
    
    gpu_name = torch.cuda.get_device_name(0).lower()
    gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1e9
    
    print(f"🔍 Detected GPU: {torch.cuda.get_device_name(0)}")
    print(f"   Memory: {gpu_memory:.1f} GB")
    
    # A100 detection
    if "a100" in gpu_name:
        print("✅ Using A100 optimized settings")
        return {
            "device": "cuda",
            "batch_size": 16,
            "accumulation": 2,
            "fp16": False,
            "bf16": True,
            "num_workers": 4
        }
    
    # V100 detection
    elif "v100" in gpu_name:
        print("✅ Using V100 optimized settings")
        return {
            "device": "cuda",
            "batch_size": 8,
            "accumulation": 4,
            "fp16": True,
            "bf16": False,
            "num_workers": 4
        }
    
    # T4 detection (most common in Colab)
    elif "t4" in gpu_name or gpu_memory < 20:
        print("✅ Using T4 optimized settings")
        return {
            "device": "cuda",
            "batch_size": 4,
            "accumulation": 4,
            "fp16": True,
            "bf16": False,
            "num_workers": 2
        }
    
    # Default (unknown GPU)
    else:
        print("⚠️ Unknown GPU, using conservative settings")
        return {
            "device": "cuda",
            "batch_size": 4,
            "accumulation": 4,
            "fp16": True,
            "bf16": False,
            "num_workers": 2
        }

# Get config
gpu_config = get_optimal_config()
print(f"\n📊 Optimal Config: {gpu_config}")
```

---

## Part 6: Checkpoint Management

### 6.1 Save Checkpoints to Google Drive

```python
# Checkpoints are automatically saved to Google Drive when output_dir is set
training_args = TrainingArguments(
    output_dir=CHECKPOINTS_DIR,  # /content/drive/MyDrive/healthbuddy-ai/checkpoints
    save_steps=1000,
    save_total_limit=3,  # Keep only last 3 checkpoints to save space
    ...
)
```

### 6.2 Resume Training from Checkpoint

```python
# ============================================================================
# RESUME TRAINING FROM CHECKPOINT
# ============================================================================
import os
from transformers import Trainer

def find_latest_checkpoint(checkpoint_dir):
    """Find the latest checkpoint in the directory."""
    if not os.path.exists(checkpoint_dir):
        return None
    
    checkpoints = [
        d for d in os.listdir(checkpoint_dir) 
        if d.startswith("checkpoint-") and os.path.isdir(os.path.join(checkpoint_dir, d))
    ]
    
    if not checkpoints:
        return None
    
    # Sort by step number
    checkpoints.sort(key=lambda x: int(x.split("-")[-1]))
    latest = os.path.join(checkpoint_dir, checkpoints[-1])
    
    return latest

# Find latest checkpoint
latest_checkpoint = find_latest_checkpoint(CHECKPOINTS_DIR)

if latest_checkpoint:
    print(f"✅ Found checkpoint: {latest_checkpoint}")
    print("   Will resume training from this checkpoint")
    
    # Resume training
    trainer.train(resume_from_checkpoint=latest_checkpoint)
else:
    print("ℹ️ No checkpoint found, starting fresh training")
    trainer.train()
```

### 6.3 Save Final Model to Google Drive

```python
# ============================================================================
# SAVE FINAL MODEL
# ============================================================================
from datetime import datetime

# Create model name with timestamp
model_name = f"healthbuddy-t5-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
model_path = os.path.join(MODELS_DIR, model_name)

# Save model and tokenizer
print(f"💾 Saving model to: {model_path}")
trainer.save_model(model_path)
tokenizer.save_pretrained(model_path)

print(f"✅ Model saved successfully!")
print(f"   Path: {model_path}")
print(f"   Size: {sum(os.path.getsize(os.path.join(model_path, f)) for f in os.listdir(model_path)) / 1e6:.1f} MB")
```

---

## Part 7: Complete Training Cell Template

```python
# ============================================================================
# COMPLETE TRAINING CELL - Copy this to training.ipynb
# ============================================================================

# --- STEP 1: Mount Google Drive ---
from google.colab import drive
drive.mount('/content/drive', force_remount=False)

import os
BASE_DIR = "/content/drive/MyDrive/healthbuddy-ai"
DATA_HF_DIR = os.path.join(BASE_DIR, "data_huggingface")
CHECKPOINTS_DIR = os.path.join(BASE_DIR, "checkpoints")
MODELS_DIR = os.path.join(BASE_DIR, "models")

for d in [CHECKPOINTS_DIR, MODELS_DIR]:
    os.makedirs(d, exist_ok=True)

# --- STEP 2: Load Data ---
from datasets import load_from_disk

print("📥 Loading dataset from Google Drive...")
dataset_dict = load_from_disk(DATA_HF_DIR)
print(f"✅ Loaded {len(dataset_dict['train']):,} training examples")

# --- STEP 3: Load Model & Tokenizer ---
from transformers import T5ForConditionalGeneration, T5Tokenizer
import torch

MODEL_NAME = "google/flan-t5-base"

tokenizer = T5Tokenizer.from_pretrained(MODEL_NAME)
model = T5ForConditionalGeneration.from_pretrained(MODEL_NAME, use_cache=False)
model.gradient_checkpointing_enable()

# --- STEP 4: Tokenize ---
MAX_INPUT_LENGTH = 512
MAX_OUTPUT_LENGTH = 128

def tokenize_function(examples):
    model_inputs = tokenizer(
        examples['input'],
        max_length=MAX_INPUT_LENGTH,
        truncation=True,
        padding='max_length'
    )
    labels = tokenizer(
        examples['output'],
        max_length=MAX_OUTPUT_LENGTH,
        truncation=True,
        padding='max_length'
    )
    labels['input_ids'] = [
        [(l if l != tokenizer.pad_token_id else -100) for l in label]
        for label in labels['input_ids']
    ]
    model_inputs['labels'] = labels['input_ids']
    return model_inputs

tokenized_datasets = dataset_dict.map(
    tokenize_function,
    batched=True,
    remove_columns=dataset_dict['train'].column_names
)

# --- STEP 5: Configure Training ---
from transformers import TrainingArguments, Trainer

training_args = TrainingArguments(
    output_dir=CHECKPOINTS_DIR,
    per_device_train_batch_size=4,
    per_device_eval_batch_size=8,
    gradient_accumulation_steps=4,
    learning_rate=2e-5,
    num_train_epochs=3,
    warmup_ratio=0.1,
    fp16=True,
    save_steps=1000,
    eval_steps=1000,
    logging_steps=100,
    eval_strategy="steps",
    save_total_limit=3,
    load_best_model_at_end=True,
    dataloader_num_workers=2,
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_datasets['train'],
    eval_dataset=tokenized_datasets['validation'],
    tokenizer=tokenizer,
)

# --- STEP 6: Train (with checkpoint resume) ---
import os

def find_latest_checkpoint(checkpoint_dir):
    if not os.path.exists(checkpoint_dir):
        return None
    checkpoints = [d for d in os.listdir(checkpoint_dir) if d.startswith("checkpoint-")]
    if not checkpoints:
        return None
    checkpoints.sort(key=lambda x: int(x.split("-")[-1]))
    return os.path.join(checkpoint_dir, checkpoints[-1])

latest_checkpoint = find_latest_checkpoint(CHECKPOINTS_DIR)
if latest_checkpoint:
    print(f"📂 Resuming from: {latest_checkpoint}")
    trainer.train(resume_from_checkpoint=latest_checkpoint)
else:
    print("🚀 Starting fresh training...")
    trainer.train()

# --- STEP 7: Save Final Model ---
from datetime import datetime
model_name = f"healthbuddy-t5-{datetime.now().strftime('%Y%m%d')}"
model_path = os.path.join(MODELS_DIR, model_name)
trainer.save_model(model_path)
tokenizer.save_pretrained(model_path)
print(f"✅ Model saved to: {model_path}")
```

---

## Part 8: Troubleshooting

### Issue 1: "Data not found" Error

```python
# Check if Google Drive is mounted
!ls /content/drive/MyDrive/

# Check if healthbuddy-ai directory exists
!ls /content/drive/MyDrive/healthbuddy-ai/

# Check if data exists
!ls /content/drive/MyDrive/healthbuddy-ai/data_huggingface/
```

**Solution:** Run preprocessing.ipynb first to generate the data.

### Issue 2: Out of Memory (OOM)

```python
# Reduce batch size
per_device_train_batch_size=2  # Reduce from 4

# Increase gradient accumulation to maintain effective batch size
gradient_accumulation_steps=8  # Increase from 4

# Enable gradient checkpointing
model.gradient_checkpointing_enable()

# Clear memory before training
import gc
import torch
gc.collect()
torch.cuda.empty_cache()
```

### Issue 3: Session Disconnected During Training

1. **Enable checkpointing** - Checkpoints are saved to Google Drive
2. **Resume from checkpoint** - Use the code in Part 6.2
3. **Use Colab Pro** - Longer session timeouts

### Issue 4: Slow Data Loading

```python
# Use HuggingFace format instead of JSON (faster)
dataset_dict = load_from_disk(DATA_HF_DIR)

# Enable caching for tokenization
tokenized_datasets = dataset_dict.map(
    tokenize_function,
    batched=True,
    load_from_cache_file=True,  # Use cached tokenization
    cache_file_names={
        'train': os.path.join(CACHE_DIR, 'train_tokenized.arrow'),
        'validation': os.path.join(CACHE_DIR, 'val_tokenized.arrow'),
        'test': os.path.join(CACHE_DIR, 'test_tokenized.arrow'),
    }
)
```

---

## Quick Reference Card

| Step | Preprocessing | Training |
|------|--------------|----------|
| 1 | Mount Drive | Mount Drive |
| 2 | Process raw data | Load from Drive |
| 3 | Clean & deduplicate | Tokenize |
| 4 | Split train/val/test | Configure training |
| 5 | **Save to Drive** | Train (with checkpoints) |
| 6 | Verify saved files | Save final model |

| Format | Pros | Cons |
|--------|------|------|
| HuggingFace | Fast loading, efficient | Larger files |
| JSON | Portable, readable | Slower loading |

| GPU | Batch Size | FP16 | BF16 | Est. Time (300K) |
|-----|-----------|------|------|------------------|
| T4 | 4 | ✅ | ❌ | 20-26 hours |
| V100 | 8 | ✅ | ❌ | 12-16 hours |
| A100 | 16 | ❌ | ✅ | 6-10 hours |

---

**Created:** November 2025  
**Compatible with:** Python 3.12, Transformers 4.46+, HuggingFace Hub 0.26.x
