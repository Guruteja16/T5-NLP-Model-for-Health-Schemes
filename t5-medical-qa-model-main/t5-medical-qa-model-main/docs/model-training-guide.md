# T5 Model Training Guide for HealthBuddy AI (Enterprise Edition)

## Overview
This guide provides comprehensive instructions for training a T5 model specifically for the HealthBuddy AI project, covering medical question-answering, symptom checking, document summarization, and English-Hindi translation.

### 🚀 What's New: Enterprise Features

The training pipeline now includes enterprise-grade features for production ML workflows:

- **🎨 Rich Console Output**: Beautiful tables, progress bars, and styled output using the Rich library
- **📊 W&B Integration**: Optional Weights & Biases experiment tracking for team collaboration
- **⚙️ YAML Configuration**: Centralized configuration management with `EnterpriseConfig` dataclass
- **💾 Smart Caching**: MD5-based data caching with validation to speed up repeated runs
- **🔍 Advanced Metrics**: BLEU, METEOR, BERTScore, and ROUGE-L evaluation
- **🎯 Hyperparameter Tuning**: Optuna integration for automated optimization
- **⚡ Quantization**: INT8 model quantization for faster CPU inference
- **📦 ONNX Export**: Model export to ONNX format for deployment flexibility
- **📈 Enhanced Monitoring**: Comprehensive training statistics and real-time progress tracking

These features are available in the updated `notebooks/training.ipynb` notebook.

## 📊 Recommended Datasets

### 1. **Medical Question Answering (Primary)**

#### MedQuAD (Medical Question Answering Dataset)
- **Source**: https://github.com/abachaa/MedQuAD
- **Size**: 47,457 medical Q&A pairs
- **Coverage**: 12 trusted medical sources (NIH, CDC, Mayo Clinic, etc.)
- **Format**: XML/JSON
- **License**: Public Domain
- **Download**:
  ```bash
  git clone https://github.com/abachaa/MedQuAD.git
  cd MedQuAD
  # Convert XML to JSON format for training
  ```
- **Quality**: ⭐⭐⭐⭐⭐ (Highest - professionally curated)
- **Why suitable**: Covers general health questions similar to your use case

#### HealthQA Dataset
- **Source**: HuggingFace - `lavita/medical-qa-datasets`
- **Size**: Multiple collections with 100K+ pairs
- **Access**:
  ```python
  from datasets import load_dataset
  dataset = load_dataset("medalpaca/medical_meadow_health_advice")
  ```
- **Quality**: ⭐⭐⭐⭐ (High - community verified)

#### PubMedQA
- **Source**: https://pubmedqa.github.io/
- **Size**: 211,269 QA instances
- **Coverage**: Biomedical literature
- **Format**: JSON
- **License**: MIT
- **Download**:
  ```bash
  wget https://archive.org/download/pubmedqa/pubmedqa.tar.gz
  tar -xzf pubmedqa.tar.gz
  ```
- **Quality**: ⭐⭐⭐⭐⭐ (Research-grade)
- **Note**: More technical than general health queries

### 2. **Symptom Checking**

#### SymCat Dataset
- **Source**: SymCat symptom database
- **Size**: 10,000+ symptom-disease mappings
- **Access**: Via Kaggle or direct scraping (check terms)
- **Format**: CSV
- **Quality**: ⭐⭐⭐⭐

#### Medical Dialogue Dataset
- **Source**: HuggingFace - `ruslanmv/ai-medical-chatbot`
- **Size**: 257K+ doctor-patient conversations
- **Access**:
  ```python
  from datasets import load_dataset
  dataset = load_dataset("ruslanmv/ai-medical-chatbot")
  ```
- **Quality**: ⭐⭐⭐⭐⭐ (Excellent for conversational AI)

### 3. **Document Summarization**

#### Clinical Notes Dataset
- **Source**: MIMIC-III (requires credentialing)
- **Alternative**: PubMed abstracts (free)
- **Size**: Millions of medical documents
- **Format**: Text
- **Access PubMed**:
  ```python
  from datasets import load_dataset
  dataset = load_dataset("pubmed", split="train")
  ```

#### Medical Paper Summarization
- **Source**: ScisummNet
- **Size**: 1,009 papers with summaries
- **Quality**: ⭐⭐⭐⭐

### 4. **English-Hindi Translation**

#### IndicCorp
- **Source**: AI4Bharat
- **Website**: https://ai4bharat.org/
- **Size**: 8.9B tokens for Hindi
- **Coverage**: Multiple Indian languages
- **Access**:
  ```bash
  # Download via AI4Bharat resources
  wget https://objectstore.e2enetworks.net/ai4b-public-nlu-nlg/indic-corp-frozen-for-the-paper-oct-2022/hi.txt
  ```
- **Quality**: ⭐⭐⭐⭐⭐

#### FLORES-200
- **Source**: Meta AI
- **Size**: 200 languages including Hindi
- **Access**:
  ```python
  from datasets import load_dataset
  dataset = load_dataset("facebook/flores", "eng_Latn-hin_Deva")
  ```
- **Quality**: ⭐⭐⭐⭐⭐ (Professional translation)

#### Medical Translation Pairs
- **Create Custom Dataset**: Use Google Translate API or manual curation for medical-specific terms
- **Size**: 10,000+ curated pairs recommended
- **Focus**: Medical terminology, symptoms, diagnoses

## 🎯 Recommended Dataset Combination

### For HealthBuddy AI Training:
```
1. Primary Medical QA: MedQuAD (47K) + HealthQA (50K) = 97K examples
2. Symptom Checking: Medical Dialogue (257K) = 257K examples
3. Summarization: PubMed abstracts (100K samples) = 100K examples
4. Translation: FLORES-200 (1K medical) + Custom (10K) = 11K examples

Total Training Data: ~465K examples
```

## 🛠️ Training Setup

### 1. Environment Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install core dependencies
pip install transformers>=4.35.0
pip install torch>=2.0.1
pip install datasets>=2.14.0
pip install accelerate>=0.24.0
pip install peft>=0.6.0  # For LoRA training
pip install bitsandbytes>=0.41.0  # For quantization

# Install enterprise features
pip install rich>=13.0.0  # Beautiful console output
pip install wandb  # Experiment tracking
pip install optuna>=3.0.0  # Hyperparameter optimization
pip install bert-score>=0.3.13  # Advanced evaluation metrics
pip install optimum[exporters]>=1.14.0  # ONNX export
```

#### Quick Start with Enterprise Notebook

For the fastest setup, use the enterprise-ready training notebook:

```bash
# Open the enhanced training notebook
jupyter notebook notebooks/training.ipynb

# Or use in Google Colab (see docs/colab-training-guide.md)
```

The notebook includes all enterprise features pre-configured with sensible defaults.

### 2. Data Preparation

Create `scripts/prepare_training_data.py`:

```python
"""
Prepare multi-task training data for T5 model.
"""
from datasets import load_dataset, DatasetDict, concatenate_datasets
import json

def prepare_medical_qa():
    """Load and format medical QA datasets."""
    # Load MedQuAD
    medquad = load_dataset("medalpaca/medical_meadow_health_advice", split="train")
    
    def format_qa(example):
        return {
            "input_text": f"question: {example['question']}",
            "target_text": example['answer'],
            "task": "medical_qa"
        }
    
    medquad = medquad.map(format_qa)
    return medquad

def prepare_symptom_checking():
    """Load and format symptom checking data."""
    medical_dialogue = load_dataset("ruslanmv/ai-medical-chatbot", split="train")
    
    def format_dialogue(example):
        return {
            "input_text": f"symptom check: {example['input']}",
            "target_text": example['output'],
            "task": "symptom_check"
        }
    
    medical_dialogue = medical_dialogue.map(format_dialogue)
    return medical_dialogue

def prepare_summarization():
    """Load and format summarization data."""
    pubmed = load_dataset("pubmed", split="train[:100000]")  # Sample 100K
    
    def format_summarize(example):
        return {
            "input_text": f"summarize: {example['abstract']}",
            "target_text": example['title'],
            "task": "summarization"
        }
    
    pubmed = pubmed.map(format_summarize)
    return pubmed

def prepare_translation():
    """Load and format translation data."""
    flores = load_dataset("facebook/flores", "eng_Latn-hin_Deva", split="train")
    
    def format_translate(example):
        return {
            "input_text": f"translate English to Hindi: {example['sentence_eng_Latn']}",
            "target_text": example['sentence_hin_Deva'],
            "task": "translation"
        }
    
    flores = flores.map(format_translate)
    return flores

def main():
    print("Preparing training datasets...")
    
    # Load all datasets
    qa_data = prepare_medical_qa()
    symptom_data = prepare_symptom_checking()
    summarization_data = prepare_summarization()
    translation_data = prepare_translation()
    
    # Combine datasets
    combined = concatenate_datasets([
        qa_data, symptom_data, 
        summarization_data, translation_data
    ])
    
    # Shuffle
    combined = combined.shuffle(seed=42)
    
    # Split into train/val/test
    train_test = combined.train_test_split(test_size=0.2, seed=42)
    test_val = train_test['test'].train_test_split(test_size=0.5, seed=42)
    
    dataset_dict = DatasetDict({
        'train': train_test['train'],
        'validation': test_val['train'],
        'test': test_val['test']
    })
    
    # Save to disk
    dataset_dict.save_to_disk("./data/training_dataset")
    print(f"Saved training data: {len(dataset_dict['train'])} train, {len(dataset_dict['validation'])} val, {len(dataset_dict['test'])} test")

if __name__ == "__main__":
    main()
```

### 3. Training Script with LoRA

Create `scripts/train_t5_lora.py`:

```python
"""
Train T5 model with LoRA for parameter-efficient fine-tuning.
"""
import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForSeq2SeqLM,
    Seq2SeqTrainingArguments,
    Seq2SeqTrainer,
    DataCollatorForSeq2Seq
)
from peft import LoraConfig, get_peft_model, TaskType
from datasets import load_from_disk
import wandb

# Initialize W&B for experiment tracking
wandb.init(project="healthbuddy-t5", name="t5-lora-medical")

# Configuration
MODEL_NAME = "google/flan-t5-base"  # or "google/flan-t5-small" for faster training
OUTPUT_DIR = "./model/health-t5-lora"
MAX_INPUT_LENGTH = 512
MAX_TARGET_LENGTH = 200
BATCH_SIZE = 8
LEARNING_RATE = 3e-4
NUM_EPOCHS = 3

# Load tokenizer and model
print(f"Loading {MODEL_NAME}...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

# Configure LoRA
lora_config = LoraConfig(
    r=16,  # Rank
    lora_alpha=32,  # Scaling factor
    target_modules=["q", "v"],  # Which layers to apply LoRA
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.SEQ_2_SEQ_LM
)

# Apply LoRA to model
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()  # Shows only ~1% parameters are trainable!

# Load datasets
print("Loading training data...")
dataset = load_from_disk("./data/training_dataset")

# Preprocessing function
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

# Preprocess datasets
tokenized_dataset = dataset.map(
    preprocess_function,
    batched=True,
    remove_columns=dataset["train"].column_names
)

# Data collator
data_collator = DataCollatorForSeq2Seq(tokenizer, model=model)

# Training arguments
training_args = Seq2SeqTrainingArguments(
    output_dir=OUTPUT_DIR,
    evaluation_strategy="steps",
    eval_steps=500,
    save_steps=500,
    learning_rate=LEARNING_RATE,
    per_device_train_batch_size=BATCH_SIZE,
    per_device_eval_batch_size=BATCH_SIZE,
    num_train_epochs=NUM_EPOCHS,
    weight_decay=0.01,
    save_total_limit=3,
    predict_with_generate=True,
    fp16=torch.cuda.is_available(),  # Use mixed precision on GPU
    push_to_hub=False,
    logging_dir="./logs",
    logging_steps=100,
    report_to="wandb",
    load_best_model_at_end=True,
    metric_for_best_model="eval_loss"
)

# Trainer
trainer = Seq2SeqTrainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset["train"],
    eval_dataset=tokenized_dataset["validation"],
    tokenizer=tokenizer,
    data_collator=data_collator,
)

# Train
print("Starting training...")
trainer.train()

# Save final model
print(f"Saving model to {OUTPUT_DIR}...")
model.save_pretrained(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)

print("Training complete!")
```

### 4. Training Execution

```bash
# Prepare data
python scripts/prepare_training_data.py

# Start training (GPU recommended)
python scripts/train_t5_lora.py

# For multi-GPU training:
accelerate launch --multi_gpu scripts/train_t5_lora.py
```

## ⚙️ Training Configuration

### Recommended Hyperparameters

| Parameter | Small Model | Base Model | Large Model |
|-----------|-------------|------------|-------------|
| Model Size | flan-t5-small (80M) | flan-t5-base (250M) | flan-t5-large (780M) |
| Batch Size | 16 | 8 | 4 |
| Learning Rate | 5e-4 | 3e-4 | 1e-4 |
| Epochs | 3-5 | 3 | 2-3 |
| LoRA Rank | 8 | 16 | 32 |
| Training Time (GPU) | 4-6 hours | 8-12 hours | 24-48 hours |
| Memory Required | 8GB | 16GB | 32GB+ |

### For Your Project (Recommended):
- **Model**: `flan-t5-base` (best quality/speed tradeoff)
- **Training Method**: LoRA (reduces memory by 90%)
- **Hardware**: 
  - GPU: NVIDIA T4 or better (Colab Pro, AWS g4dn)
  - CPU: Possible but 10x slower
- **Expected Training Time**: 8-12 hours
- **Cost**: ~$5-10 on cloud GPU

## 📈 Evaluation

Create `scripts/evaluate_model.py`:

```python
"""
Evaluate trained model on test set.
"""
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from datasets import load_from_disk
from rouge_score import rouge_scorer
import numpy as np

def evaluate_model(model_path, test_data_path):
    # Load model
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_path)
    model.eval()
    
    # Load test data
    test_data = load_from_disk(test_data_path)["test"]
    
    # ROUGE scorer
    scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
    
    rouge1_scores = []
    rouge2_scores = []
    rougeL_scores = []
    
    print("Evaluating model...")
    for example in test_data.select(range(min(100, len(test_data)))):  # Sample 100
        # Generate prediction
        inputs = tokenizer(example["input_text"], return_tensors="pt", max_length=512, truncation=True)
        outputs = model.generate(**inputs, max_length=200)
        prediction = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Calculate ROUGE
        scores = scorer.score(example["target_text"], prediction)
        rouge1_scores.append(scores['rouge1'].fmeasure)
        rouge2_scores.append(scores['rouge2'].fmeasure)
        rougeL_scores.append(scores['rougeL'].fmeasure)
    
    # Print results
    print(f"ROUGE-1: {np.mean(rouge1_scores):.4f}")
    print(f"ROUGE-2: {np.mean(rouge2_scores):.4f}")
    print(f"ROUGE-L: {np.mean(rougeL_scores):.4f}")

if __name__ == "__main__":
    evaluate_model("./model/health-t5-lora", "./data/training_dataset")
```

## 🎯 Expected Performance

### Target Metrics:
- **ROUGE-1**: > 0.45 (good)
- **ROUGE-2**: > 0.25 (acceptable)
- **ROUGE-L**: > 0.40 (good)
- **Inference Speed**: < 1 second per query (CPU)

### Quality Benchmarks:
- Medical QA accuracy: 70-80%
- Symptom detection accuracy: 75-85%
- Translation BLEU score: > 30
- User satisfaction: > 4/5 stars

## 🚀 Deployment

### 1. Export Final Model

```bash
# After training, your model is in ./model/health-t5-lora/
# Copy to production location
cp -r ./model/health-t5-lora ./model/health-t5-final

# Or quantize for faster inference
python scripts/quantize_model.py --input ./model/health-t5-lora --output ./model/health-t5-final
```

### 2. Update Application

```python
# In src/model/loader.py, update path:
FINE_TUNED_PATH = PROJECT_ROOT / "model" / "health-t5-final"
```

### 3. Test Inference

```bash
python scripts/test_inference.py
```

## 📝 Training Tips

### 1. **Start Small**
- Use `flan-t5-small` for initial experiments
- Train on subset of data (10K examples) first
- Validate approach before full training

### 2. **Monitor Training**
- Use W&B or TensorBoard for monitoring
- Watch for overfitting (eval loss increasing)
- Stop early if no improvement for 3 checkpoints

### 3. **Data Quality > Quantity**
- Clean, relevant data beats large noisy datasets
- Manually review 100 random examples
- Remove irrelevant or low-quality samples

### 4. **Task Balancing**
- Ensure balanced representation of all tasks
- Medical QA: 40%, Symptom: 40%, Translate: 10%, Summarize: 10%

### 5. **Hardware Optimization**
- Use gradient accumulation if GPU memory limited
- Enable mixed precision training (fp16)
- Consider gradient checkpointing for large models

## 🐛 Common Issues

### Issue 1: Out of Memory
**Solution**: Reduce batch size, use LoRA, enable gradient checkpointing

### Issue 2: Poor Translation Quality
**Solution**: Increase translation data to 50K+ pairs, add domain-specific terms

### Issue 3: Model Generates Generic Responses
**Solution**: Add diversity penalty, increase temperature, improve training data specificity

### Issue 4: Slow Inference
**Solution**: Quantize model to INT8, reduce max_length, use beam_search=1

## 🏢 Enterprise Training Workflow

### Using the Enhanced Training Notebook

The `notebooks/training.ipynb` notebook provides a production-ready training pipeline:

1. **Configuration Management**
   - Edit `config.yaml` for centralized hyperparameter management
   - Supports environment-specific configs (dev, staging, prod)
   - Version-controlled configuration history

2. **Experiment Tracking**
   - Uncomment W&B initialization cell to enable tracking
   - Automatic logging of metrics, hyperparameters, and artifacts
   - Team collaboration and model comparison

3. **Data Caching**
   - MD5-based caching speeds up repeated runs
   - Validates data integrity before training
   - Automatic cache invalidation on data changes

4. **Advanced Evaluation**
   - Multiple metrics: ROUGE, BLEU, METEOR, BERTScore
   - Semantic accuracy scoring
   - Comprehensive evaluation reports with Rich tables

5. **Hyperparameter Optimization**
   - Optuna-powered automated tuning
   - Multi-objective optimization support
   - Pruning of unpromising trials

6. **Production Export**
   - Quantized models for CPU deployment
   - ONNX export for framework-agnostic inference
   - Automatic benchmarking and compression reports

### Training Best Practices (Enterprise)

- **Version Control**: Commit config.yaml changes with model checkpoints
- **Experiment Naming**: Use descriptive names in W&B (e.g., `medical-qa-v2.1-lora16`)
- **Checkpoint Management**: Keep only top-3 checkpoints to save storage
- **Monitoring**: Set up alerts in W&B for training anomalies
- **Documentation**: Log key decisions and hyperparameter changes in training logs

## 📚 Additional Resources

- **HuggingFace T5 Documentation**: https://huggingface.co/docs/transformers/model_doc/t5
- **LoRA Paper**: https://arxiv.org/abs/2106.09685
- **Medical NLP Resources**: https://github.com/topics/medical-nlp
- **AI4Bharat**: https://ai4bharat.org/ (Hindi resources)
- **Rich Library Docs**: https://rich.readthedocs.io/
- **Weights & Biases**: https://docs.wandb.ai/
- **Optuna Documentation**: https://optuna.readthedocs.io/

## 🎓 Learning Path

1. **Week 1**: Data collection and preparation
2. **Week 2**: Initial training with small model
3. **Week 3**: Full training with base model
4. **Week 4**: Evaluation and fine-tuning
5. **Week 5**: Production deployment

## ✅ Success Checklist

- [ ] Downloaded and prepared all datasets
- [ ] Set up training environment with GPU access
- [ ] Ran initial training on subset
- [ ] Achieved target ROUGE scores
- [ ] Tested model on real health queries
- [ ] Quantized model for production
- [ ] Updated application to use new model
- [ ] Verified inference speed < 1s
- [ ] Documented training process
- [ ] Backed up model files

---

**Next Steps**: Start with data preparation script, then proceed with training. Monitor closely and iterate based on results!
