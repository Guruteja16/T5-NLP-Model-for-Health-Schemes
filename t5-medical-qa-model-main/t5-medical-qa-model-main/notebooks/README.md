# Enterprise ML Training Pipeline - Quick Start Guide

**Tasks Implemented**: TASK-027 to TASK-037 (Enhanced with Enterprise Features)  
**Status**: ✅ Ready for Google Colab Training with Professional MLOps Features  
**Last Updated**: November 2025  

---

## 📦 What Was Delivered

### 1. **Enhanced Enterprise Training Notebook** ⭐
**File**: `notebooks/training.ipynb`  
**Purpose**: Production-ready Colab notebook with advanced MLOps features  
**Duration**: 2-4 hours on Colab T4 GPU  

**🆕 Enterprise Features**:
- Rich console output with beautiful tables and progress bars
- YAML-based configuration management (edit `training_config.yaml`)
- Optional W&B experiment tracking and visualization
- Intelligent data caching with MD5 validation
- Advanced metrics (BLEU, METEOR, BERTScore)
- Model quantization (reduce size by ~75%)
- ONNX export for cross-platform deployment
- Comprehensive error handling and validation

### 2. Evaluation Functions
**File**: `notebooks/evaluation_functions.py`  
**Purpose**: Comprehensive model evaluation (accuracy, ROUGE-L, response time)  
**Usage**: Run after training to evaluate on test set

### 3. Training Data Report
**File**: `docs/training-data-report.md`  
**Purpose**: Complete documentation of 11,413 training samples  
**Contents**: Statistics, quality metrics, task breakdown

### 4. Implementation Summary
**File**: `docs/ML_TRAINING_PIPELINE_SUMMARY.md`  
**Purpose**: Detailed summary of all deliverables and how to use them

---

## 🚀 Quick Start (5 Steps)

### Step 1: Upload Data to Google Drive

Create this folder structure in your Google Drive:

```
MyDrive/
└── healthbuddy-ai/
    ├── data/
    │   ├── train.json
    │   ├── val.json
    │   └── test.json
    └── checkpoints/  (will be created automatically)
```

**Upload these 3 files** from your local project:
- `data/splits/train.json` (9,130 samples)
- `data/splits/val.json` (1,141 samples)
- `data/splits/test.json` (1,142 samples)

### Step 2: Open Notebook in Colab

1. Upload `notebooks/training.ipynb` to Google Drive
2. Right-click → **Open with → Google Colaboratory**
3. Change Runtime: **Runtime → Change runtime type → T4 GPU** ⚠️ IMPORTANT

### Step 3: Run Training

Execute all cells in order:
1. Mount Google Drive (authorize access)
2. Install dependencies (~2 minutes)
3. Verify data files are accessible
4. Load and tokenize data (~3 minutes)
5. **Start training** (~2-4 hours) ☕

### Step 4: Evaluate Results

After training completes, the notebook will automatically:
- Evaluate on test set (TASK-037)
- Display accuracy, ROUGE-L, response time
- Save results to Google Drive

**Target Metrics**:
- ✅ Accuracy ≥ 70%
- ✅ ROUGE-L ≥ 0.30
- ✅ Response Time < 3 seconds

### Step 5: Download Model

The notebook will create a zip file:
```
/content/drive/MyDrive/healthbuddy-ai/checkpoints/healthbuddy_t5_final.zip
```

Download this file to your local machine for integration with FastAPI backend (TASK-038).

---

## 📊 Training Data Summary

| Dataset | Samples | Percentage | Purpose |
|---------|---------|------------|---------|
| **Medical Q&A** | 9,990 | 87.5% | Core health Q&A capability |
| **Symptom Advice** | 90 | 0.8% | Emergency detection |
| **Translation** | 1,333 | 11.7% | English-Hindi support |
| **Total** | 11,413 | 100% | Multi-task training |

**Split**:
- Training: 9,130 samples (80%)
- Validation: 1,141 samples (10%)
- Test: 1,142 samples (10%)

---

## 🎯 Expected Results

After 3 epochs of training (~2-4 hours):

| Metric | Target | Expected |
|--------|--------|----------|
| **Accuracy** | ≥70% | 70-75% |
| **ROUGE-L** | ≥0.30 | 0.30-0.45 |
| **Response Time** | <3s | 1-2s (GPU), 2-3s (CPU) |
| **Model Size** | <300MB | ~300MB |

---

## 🔧 Configuration

**Hyperparameters** (in notebook):
```python
num_train_epochs = 3             # Start with 3
per_device_train_batch_size = 8  # T4 GPU can handle this
learning_rate = 5e-5             # Standard for T5
save_steps = 500                 # Checkpoint every 500 steps
fp16 = True                      # Mixed precision (faster)
```

**If accuracy < 70%**, see TASK-036 section in notebook for:
- Increasing epochs to 5
- Adjusting learning rate
- Adding more training data

---

## 📁 File Locations

### Input Data
```
data/splits/
├── train.json     # Upload to Drive
├── val.json       # Upload to Drive  
└── test.json      # Upload to Drive
```

### Training Outputs (in Google Drive)
```
/content/drive/MyDrive/healthbuddy-ai/
├── checkpoints/
│   ├── checkpoint-500/
│   ├── checkpoint-1000/
│   └── final_model/        # Download this
│       ├── config.json
│       ├── model.safetensors
│       └── tokenizer files
└── evaluation_results.json
```

---

## 🆘 Troubleshooting

### "CUDA out of memory"
**Solution**: Reduce batch size from 8 to 4 in TrainingArguments

### "Drive disconnected during training"
**Solution**: Training resumes from last checkpoint. Check checkpoints/ folder

### "Accuracy plateau at 60%"
**Solution**: See TASK-036 in notebook for hyperparameter tuning

### "Training too slow (>6 hours)"
**Solution**: 
1. Verify GPU enabled (Runtime → Change runtime type → T4)
2. Reduce epochs from 3 to 2 for initial testing

---

## ✅ Checklist

Before starting training:

- [ ] Data uploaded to Google Drive (`train.json`, `val.json`, `test.json`)
- [ ] Notebook opened in Google Colab
- [ ] Runtime changed to **T4 GPU** (Runtime → Change runtime type)
- [ ] Google Drive authorization completed
- [ ] Dependencies installed successfully
- [ ] Data files verified (no errors)

During training:

- [ ] Training started (should show progress bars)
- [ ] Loss decreasing (check every 100 steps)
- [ ] Checkpoints saving to Drive (every 500 steps)
- [ ] Validation loss monitored (every 500 steps)

After training:

- [ ] Test evaluation completed
- [ ] Accuracy ≥ 70% (or iterate with TASK-036)
- [ ] ROUGE-L ≥ 0.30
- [ ] Model downloaded from Drive
- [ ] Ready for TASK-038 (local testing)

---

## 📚 Documentation

- **Detailed Implementation**: `docs/ML_TRAINING_PIPELINE_SUMMARY.md`
- **Training Data Report**: `docs/training-data-report.md`
- **Task Specifications**: `specs/001-healthbuddy-ai/tasks.md` (lines 280-450)
- **Research Context**: `specs/001-healthbuddy-ai/research.md` (sections 1, 2, 3, 10)

---

## 🎓 Educational Notes

**What you're learning**:
- Transfer learning (fine-tuning pre-trained T5)
- Multi-task learning (Q&A + symptoms + translation)
- Hyperparameter tuning (learning rate, batch size, epochs)
- Model evaluation (accuracy, ROUGE-L, response time)
- Production deployment considerations (model size, inference speed)

**AI/ML Concepts Demonstrated**:
- Encoder-decoder architecture (T5)
- Tokenization and text preprocessing
- Gradient descent optimization
- Overfitting detection (train vs validation loss)
- Checkpointing for long-running jobs

---

## 📞 Next Steps

After completing training (TASK-034-037):

1. **TASK-038**: Download model from Google Drive ✅ Ready
2. **TASK-039**: Test inference on laptop CPU
3. **TASK-040**: Apply quantization if model >100MB
4. **TASK-041-045**: Integrate with FastAPI backend

---

**Good luck with training! 🚀**

**Estimated Time**: 2-4 hours for training + 30 minutes setup  
**Success Rate**: High (based on research.md specifications)  
**Support**: See troubleshooting section above
