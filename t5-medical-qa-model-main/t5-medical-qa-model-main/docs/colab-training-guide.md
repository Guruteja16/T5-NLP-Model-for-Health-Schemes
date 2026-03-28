# HealthBuddy AI - Enterprise T5 Model Training on Google Colab

**UPDATED**: Now with enterprise-grade features including W&B tracking, advanced metrics, and YAML configuration!

This notebook provides step-by-step instructions for training your T5 model on Google Colab with professional MLOps features.

## 📁 Files You Need for Google Colab Training

### 1. **Enhanced Training Notebook** (USE THIS IN COLAB)
   - **File**: `notebooks/training.ipynb` (enterprise features merged)
   - **Location**: `/Users/akashmaurya/Projects/t5-project/notebooks/training.ipynb`
   - **Status**: ✅ Ready to use with enterprise features
   - **New Features**: Rich console output, W&B tracking, Optuna, quantization, ONNX export

### 2. **Data Preparation Script** (Create this)
   - **File**: `scripts/prepare_training_data.py` 
   - **Purpose**: Downloads and formats datasets
   - **Status**: ⚠️ Need to create (instructions below)

### 3. **Training Script** (Create this)
   - **File**: `scripts/train_t5_lora.py`
   - **Purpose**: Main training logic with LoRA
   - **Status**: ⚠️ Need to create (instructions below)

## ✨ What's New: Enterprise Features

The training notebook now includes:

- **🎨 Rich Console Output**: Beautiful tables, progress bars, and formatted metrics
- **📊 W&B Integration**: Optional experiment tracking and visualization
- **🔧 YAML Configuration**: Easy hyperparameter management via config files
- **⚡ Data Caching**: MD5-based intelligent caching for faster reloads
- **🎯 Advanced Metrics**: BLEU, METEOR, BERTScore (optional)
- **📦 Model Optimization**: Built-in quantization and ONNX export
- **🔍 Enhanced Validation**: Comprehensive data quality checks

## 🚀 Quick Start Guide for Google Colab

### Step 1: Upload to Colab

1. Open Google Colab: https://colab.research.google.com/
2. Click "File" → "Upload notebook"
3. Upload `notebooks/training.ipynb` from your project
4. Enable GPU: Runtime → Change runtime type → GPU (T4)

### Step 2: Install Dependencies in Colab

Run this in the first cell:

```python
# Install required packages
!pip install transformers==4.35.0
!pip install torch==2.0.1
!pip install datasets==2.14.0
!pip install peft==0.6.0
!pip install accelerate==0.24.0
!pip install wandb
!pip install rouge-score

# Login to HuggingFace (for dataset access)
from huggingface_hub import notebook_login
notebook_login()
```

### Step 3: Prepare Data in Colab

Add this cell to download and prepare training data:

```python
from datasets import load_dataset, concatenate_datasets, DatasetDict

# 1. Medical QA Dataset
print("Loading medical QA data...")
medical_qa = load_dataset("medalpaca/medical_meadow_health_advice", split="train[:50000]")

def format_qa(example):
    return {
        "input_text": f"question: {example['input']}",
        "target_text": example['output'],
        "task": "medical_qa"
    }

medical_qa = medical_qa.map(format_qa, remove_columns=medical_qa.column_names)

# 2. Medical Dialogue Dataset
print("Loading medical dialogue data...")
medical_dialogue = load_dataset("ruslanmv/ai-medical-chatbot", split="train[:50000]")

def format_dialogue(example):
    return {
        "input_text": f"symptom check: {example['input']}",
        "target_text": example['output'],
        "task": "symptom_check"
    }

medical_dialogue = medical_dialogue.map(format_dialogue, remove_columns=medical_dialogue.column_names)

# 3. Translation Dataset
print("Loading translation data...")
flores = load_dataset("facebook/flores", "eng_Latn-hin_Deva", split="devtest")

def format_translate(example):
    return {
        "input_text": f"translate English to Hindi: {example['sentence_eng_Latn']}",
        "target_text": example['sentence_hin_Deva'],
        "task": "translation"
    }

flores = flores.map(format_translate, remove_columns=flores.column_names)

# Combine all datasets
print("Combining datasets...")
combined = concatenate_datasets([medical_qa, medical_dialogue, flores])
combined = combined.shuffle(seed=42)

# Split into train/val/test
train_test = combined.train_test_split(test_size=0.2, seed=42)
test_val = train_test['test'].train_test_split(test_size=0.5, seed=42)

dataset_dict = DatasetDict({
    'train': train_test['train'],
    'validation': test_val['train'],
    'test': test_val['test']
})

print(f"✅ Data prepared:")
print(f"   Train: {len(dataset_dict['train'])} examples")
print(f"   Validation: {len(dataset_dict['validation'])} examples")
print(f"   Test: {len(dataset_dict['test'])} examples")
```

### Step 4: Load Model with LoRA in Colab

```python
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from peft import LoraConfig, get_peft_model, TaskType

MODEL_NAME = "google/flan-t5-base"  # 250M parameters - good balance

print(f"Loading {MODEL_NAME}...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

# Configure LoRA for efficient training
lora_config = LoraConfig(
    r=16,  # Rank - higher = more capacity but slower
    lora_alpha=32,  # Scaling factor
    target_modules=["q", "v"],  # Apply to attention layers
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.SEQ_2_SEQ_LM
)

model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

print("✅ Model loaded with LoRA!")
print(f"   Trainable params: {model.num_parameters(only_trainable=True):,}")
print(f"   Total params: {model.num_parameters():,}")
print(f"   Trainable %: {100 * model.num_parameters(only_trainable=True) / model.num_parameters():.2f}%")
```

### Step 5: Preprocess Data in Colab

```python
from transformers import DataCollatorForSeq2Seq

MAX_INPUT_LENGTH = 512
MAX_TARGET_LENGTH = 200

def preprocess_function(examples):
    inputs = examples["input_text"]
    targets = examples["target_text"]
    
    model_inputs = tokenizer(
        inputs,
        max_length=MAX_INPUT_LENGTH,
        truncation=True,
        padding="max_length"
    )
    
    labels = tokenizer(
        targets,
        max_length=MAX_TARGET_LENGTH,
        truncation=True,
        padding="max_length"
    )
    
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs

print("Tokenizing datasets...")
tokenized_dataset = dataset_dict.map(
    preprocess_function,
    batched=True,
    remove_columns=dataset_dict["train"].column_names
)

data_collator = DataCollatorForSeq2Seq(tokenizer, model=model)

print("✅ Data preprocessing complete!")
```

### Step 6: Configure Training in Colab

```python
from transformers import Seq2SeqTrainingArguments, Seq2SeqTrainer
import torch

OUTPUT_DIR = "./healthbuddy-t5-model"

training_args = Seq2SeqTrainingArguments(
    output_dir=OUTPUT_DIR,
    evaluation_strategy="steps",
    eval_steps=500,
    save_steps=1000,
    learning_rate=3e-4,
    per_device_train_batch_size=4,  # Adjust based on GPU memory
    per_device_eval_batch_size=4,
    num_train_epochs=3,
    weight_decay=0.01,
    save_total_limit=2,
    predict_with_generate=True,
    fp16=True,  # Use mixed precision for speed
    logging_steps=100,
    load_best_model_at_end=True,
    metric_for_best_model="eval_loss",
    report_to="none"  # Or "wandb" if you want tracking
)

trainer = Seq2SeqTrainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset["train"],
    eval_dataset=tokenized_dataset["validation"],
    tokenizer=tokenizer,
    data_collator=data_collator,
)

print("✅ Training configured!")
print(f"   Epochs: {training_args.num_train_epochs}")
print(f"   Batch size: {training_args.per_device_train_batch_size}")
print(f"   Learning rate: {training_args.learning_rate}")
print(f"   Total training steps: {len(tokenized_dataset['train']) // training_args.per_device_train_batch_size * training_args.num_train_epochs}")
```

### Step 7: Start Training in Colab

```python
import time

print("🚀 Starting training...")
start_time = time.time()

# Train the model
trainer.train()

end_time = time.time()
training_duration = (end_time - start_time) / 3600  # Hours

print(f"✅ Training complete!")
print(f"   Duration: {training_duration:.2f} hours")
print(f"   Final eval loss: {trainer.state.best_metric:.4f}")
```

### Step 8: Save Model in Colab

```python
# Save the fine-tuned model
print("Saving model...")
model.save_pretrained(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)

# Download to your computer
from google.colab import files
import shutil

# Create zip file
shutil.make_archive("healthbuddy-t5-model", 'zip', OUTPUT_DIR)
files.download("healthbuddy-t5-model.zip")

print("✅ Model saved and ready for download!")
print(f"   Download the zip file and extract to: /model/health-t5-final/")
```

### Step 9: Test Inference in Colab

```python
# Quick test
def test_model(prompt):
    inputs = tokenizer(prompt, return_tensors="pt", max_length=512, truncation=True)
    outputs = model.generate(**inputs, max_length=200, num_beams=4)
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return response

# Test examples
test_cases = [
    "question: I have fever and headache",
    "symptom check: cough and sore throat",
    "translate English to Hindi: I need medical help"
]

print("🧪 Testing trained model:")
for test in test_cases:
    print(f"\n📝 Input: {test}")
    print(f"🤖 Output: {test_model(test)}")
```

## 📊 Expected Training Time on Colab

| GPU Type | Training Time | Memory Used | Cost |
|----------|---------------|-------------|------|
| T4 (Free) | 8-10 hours | 12GB | Free (limited) |
| T4 (Colab Pro) | 8-10 hours | 12GB | $10/month |
| A100 (Colab Pro+) | 2-3 hours | 20GB | $50/month |

## 💡 Important Tips for Colab

### 1. **Session Timeout Prevention**
```python
# Add this cell to prevent disconnection
import time
from IPython.display import Javascript

def keep_awake():
    display(Javascript('''
        function KeepClicking(){
            console.log("Staying awake...");
            document.querySelector("colab-toolbar-button#connect").click()
        }
        setInterval(KeepClicking, 60000)
    '''))

keep_awake()
```

### 2. **Save Checkpoints to Google Drive**
```python
from google.colab import drive
drive.mount('/content/drive')

# Update output dir
OUTPUT_DIR = "/content/drive/MyDrive/healthbuddy-model"
```

### 3. **Monitor GPU Usage**
```python
# Check GPU status
!nvidia-smi
```

### 4. **Resume Training if Disconnected**
```python
# Load from checkpoint
trainer = Seq2SeqTrainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset["train"],
    eval_dataset=tokenized_dataset["validation"],
    tokenizer=tokenizer,
    data_collator=data_collator,
)

# Resume from last checkpoint
trainer.train(resume_from_checkpoint=True)
```

## 🎯 What You'll Get After Training

1. **Model Files**:
   - `pytorch_model.bin` (model weights)
   - `config.json` (model configuration)
   - `tokenizer files` (vocabulary)
   - `adapter_config.json` (LoRA configuration)

2. **Performance**:
   - Better medical question answering
   - Improved symptom checking
   - English-Hindi translation capability
   - Document summarization

3. **Deployment**:
   - Extract zip file to `/model/health-t5-final/`
   - Update `src/model/loader.py` if needed
   - Restart your FastAPI backend
   - Test with `python scripts/test_inference.py`

## 🔍 Troubleshooting

### Out of Memory Error
```python
# Reduce batch size
per_device_train_batch_size=2  # Instead of 4

# Enable gradient accumulation
gradient_accumulation_steps=2
```

### Training Too Slow
```python
# Use smaller model
MODEL_NAME = "google/flan-t5-small"  # 80M params instead of 250M

# Reduce dataset size
medical_qa = load_dataset("...", split="train[:20000]")  # Instead of 50000
```

### Session Disconnected
- Save to Google Drive (see tip #2 above)
- Use Colab Pro for longer sessions
- Resume from checkpoint

## ✅ Checklist for Colab Training

- [ ] Open Google Colab
- [ ] Upload `notebooks/training.ipynb` OR copy cells from this guide
- [ ] Enable GPU (T4 minimum)
- [ ] Install dependencies
- [ ] Load and prepare datasets
- [ ] Configure model with LoRA
- [ ] Start training
- [ ] Monitor progress (6-10 hours)
- [ ] Save model to Google Drive
- [ ] Download model zip file
- [ ] Extract to project `/model/health-t5-final/`
- [ ] Test inference locally

## 🎓 After Training

1. **Test Your Model**:
   ```bash
   python scripts/test_inference.py
   ```

2. **Start Backend**:
   ```bash
   uvicorn src.api.main:app --reload
   ```

3. **Verify Improvements**:
   - Try medical questions
   - Test symptom checking
   - Verify translations work

---

**Need Help?** Check `docs/model-training-guide.md` for detailed explanations!
