# HealthBuddy AI - Educational Healthcare Assistant

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.10+-green)
![Node.js](https://img.shields.io/badge/node.js-18+-green)
![License](https://img.shields.io/badge/license-Educational-orange)

**An AI-powered healthcare assistant demonstrating Flan-T5-Small transformer model capabilities**

🎓 **College Project** | 🤖 **AI/ML Showcase** | 🏥 **Healthcare Focus**

</div>

---

## ⚠️ IMPORTANT MEDICAL DISCLAIMER

> **This is an educational project for demonstrating AI/ML capabilities.**
>
> 🚨 **NOT FOR REAL MEDICAL USE** - Always consult qualified healthcare professionals for medical advice, diagnosis, or treatment. This AI system is designed for learning purposes and should never replace professional medical consultation.
>
> **Emergency**: Call 102 (Ambulance) or 108 (Emergency Services) immediately for any medical emergency.

---

## 📖 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Demo Scenarios](#demo-scenarios)
- [Architecture](#architecture)
- [Model Training](#model-training)
- [Contributing](#contributing)
- [Roadmap](#roadmap)
- [License](#license)

---

## 🎯 Overview

**HealthBuddy AI** is a college project that demonstrates practical applications of the **Flan-T5-Small transformer model** (80M parameters) for healthcare assistance. The system showcases multi-task learning capabilities including health Q&A, symptom severity checking, medical document summarization, government scheme information, and bilingual support (English-Hindi).

### What Makes This Project Special?

- 🤖 **Fine-tuned AI Model**: Flan-T5-Small trained on medical Q&A datasets
- 💻 **Laptop-First Design**: Runs entirely on CPU (no GPU required) with inference <3 seconds
- 🌐 **Modern Tech Stack**: FastAPI backend + Next.js 14 frontend with React
- 🇮🇳 **India-Focused**: Includes Ayushman Bharat and other government health schemes
- 📱 **Responsive UI**: Professional design suitable for mobile, tablet, and desktop
- ⚡ **Offline-Capable**: Works without internet after initial setup

### Educational Context

This project was developed as part of an AI/ML course to demonstrate:
- Transformer architecture implementation (T5 model)
- Fine-tuning pre-trained models on domain-specific data
- Multi-task learning (Q&A, summarization, translation)
- Production-ready API design with FastAPI
- Modern frontend development with Next.js and React
- Healthcare AI ethics and safety considerations

---

## ✨ Features

### 1️⃣ Basic Health Q&A Chatbot (Core Feature)
- **Ask health questions** in natural language
- **AI-generated advice** with context maintenance across conversations
- **Medical disclaimers** on every response
- **Emergency detection** for critical symptoms (chest pain, severe bleeding, etc.)

**Example**:
```
User: "I have fever and headache for 2 days"
AI: "Based on your symptoms of fever and headache for 2 days, you may be experiencing flu or a viral infection. Recommendations: Rest adequately, stay hydrated (8+ glasses water), take paracetamol for fever if needed. Monitor for 2 days - if symptoms worsen or fever exceeds 102°F, consult a doctor.

⚠️ This is AI advice, not a diagnosis - always consult healthcare professionals.
🎓 Educational Project - Not for Real Medical Use."
```

### 2️⃣ Government Health Scheme Information
- **Browse available schemes** (Ayushman Bharat, state programs)
- **Check eligibility** based on income and ration card status
- **View benefits** (coverage amount, hospital network, application process)
- **Get personalized guidance** for healthcare benefits

### 3️⃣ Symptom Severity Checker
- **Select symptoms** from a predefined list
- **AI categorization**: 🟢 MILD | 🟡 MODERATE | 🔴 URGENT
- **Home care recommendations** for mild symptoms
- **Emergency alerts** with 102/108 contacts for urgent cases

### 4️⃣ Medical Document Summarization
- **Upload medical reports** (.txt format, <5MB)
- **Extract key findings**: vital measurements, lab results
- **Highlight medications**: names, dosages, frequency
- **Summarize recommendations**: lifestyle changes, follow-up instructions

### 5️⃣ Bilingual Support (English-Hindi)
- **Language toggle** for interface and responses
- **Translation capability** for health queries
- **Bilingual display mode** (shows both languages side-by-side)
- **Code-switching support** (e.g., "Mujhe fever hai kya karu?")

---

## 🛠️ Tech Stack

### Backend
- **Language**: Python 3.10+
- **Framework**: FastAPI (latest stable)
- **ML/AI**: 
  - 🤗 Hugging Face Transformers 4.35+
  - PyTorch 2.0+
  - Flan-T5-Small model (google/flan-t5-small)
- **Server**: Uvicorn ASGI
- **Testing**: pytest, httpx

### Frontend
- **Framework**: Next.js 14+ (App Router)
- **UI Library**: React 18+
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Language**: TypeScript 5.3+

### Model Training
- **Platform**: Google Colab (free tier with T4 GPU)
- **Datasets**: 
  - Kaggle "Comprehensive Medical Q&A Dataset"
  - MedQuAD (Medical Question Answering Dataset)
  - OPUS-100 (English-Hindi translation pairs)
- **Training Time**: 2-4 hours for 3-5 epochs

### Storage & Data
- **Data Format**: JSON files (no database required)
- **Session Management**: In-memory (conversation history)
- **Model Storage**: Local filesystem (~300MB base, ~80MB quantized)

---

## 📋 Prerequisites

### Software Requirements

| Software | Minimum Version | Purpose |
|----------|----------------|---------|
| **Python** | 3.10+ | Backend runtime |
| **pip** | 21.0+ | Python package manager |
| **Node.js** | 18.0+ | Frontend runtime |
| **npm** | 9.0+ | Node.js package manager |
| **Git** | 2.30+ | Version control |

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **RAM** | 8GB | 16GB |
| **Storage** | 5GB free | 10GB free |
| **CPU** | Intel i5 / Ryzen 5 | Intel i7 / Ryzen 7 |
| **GPU** | Not required | Not required (CPU-only) |

### Optional Accounts
- **Google Account**: For Colab model training (free tier)
- **Kaggle Account**: For dataset downloads (free)
- **GitHub Account**: For repository management (free)

---

## 🚀 Quick Start (30 Minutes)

> **Goal**: Get the entire system running locally in 30 minutes or less.

### Step 1: Clone Repository (2 min)

```bash
git clone https://github.com/yourusername/healthbuddy-ai.git
cd healthbuddy-ai

# Checkout the feature branch
git checkout 001-healthbuddy-ai

# Verify you're in the right directory
pwd  # Should show: /path/to/healthbuddy-ai
```

### Step 2: Backend Setup (12 min)

#### 2.1 Create Python Virtual Environment

```bash
# Create virtual environment (Python 3.10+)
python3.10 -m venv venv

# Activate environment
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate

# Verify Python version (should be 3.10+)
python --version
```

#### 2.2 Install Python Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all dependencies (takes ~5 min)
pip install -r requirements.txt

# Verify key packages installed
pip show transformers torch fastapi
```

**Expected Output**: `transformers>=4.35.0`, `torch>=2.0.1`, `fastapi>=0.104.1`

#### 2.3 Download T5 Model

```bash
# Download Flan-T5-Small model (300MB, ~5 min)
python -c "from transformers import T5ForConditionalGeneration, T5Tokenizer; \
T5ForConditionalGeneration.from_pretrained('google/flan-t5-small').save_pretrained('./model/flan-t5-small'); \
T5Tokenizer.from_pretrained('google/flan-t5-small').save_pretrained('./model/flan-t5-small')"

# Verify model downloaded
ls -lh model/flan-t5-small/
```

**Expected Files**: `config.json`, `pytorch_model.bin`, `tokenizer.json`, `tokenizer_config.json`

### Step 3: Frontend Setup (8 min)

```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies (takes ~3 min)
npm install

# Verify installation
npm list --depth=0
```

**Expected Output**: `next@16.0.3`, `react@19.2.0`, `axios@1.13.2`

### Step 4: Verify Data Files (2 min)

```bash
# Return to project root
cd ..

# Check required data files exist
ls -lh data/

# Expected files:
# - schemes.json (government health schemes)
# - symptoms.json (symptom severity rules)
# - translations.json (English-Hindi cache)
```

If any files are missing, they should have been created during project setup. See [Troubleshooting](#-troubleshooting) if needed.

### Step 5: Start Backend Server (3 min)

**Open Terminal 1**:

```bash
# Activate virtual environment (if not already active)
source venv/bin/activate

# Navigate to API directory
cd src/api

# Start FastAPI server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Loading T5 model from ./model/flan-t5-small...
INFO:     Model loaded successfully (took 5.3s)
INFO:     Application startup complete.
```

**Verify Backend**: Open http://localhost:8000/health in browser
- Should return: `{"status": "healthy", "model_loaded": true}`

### Step 6: Start Frontend Server (3 min)

**Open Terminal 2** (keep Terminal 1 running):

```bash
# Navigate to frontend directory
cd frontend

# Start Next.js development server
npm run dev
```

**Expected Output**:
```
▲ Next.js 16.0.3
- Local:        http://localhost:3000
- ready started server on 0.0.0.0:3000, url: http://localhost:3000
- event compiled client and server successfully
```

**Verify Frontend**: Open http://localhost:3000 in browser
- Should see: HealthBuddy AI interface with disclaimer banner

### Step 7: Test the System (2 min)

1. **Navigate to**: http://localhost:3000
2. **Type in chat**: "I have fever and headache"
3. **Press Enter** or click Send
4. **Wait ~2-3 seconds**
5. **Observe**: AI response with health advice + medical disclaimer

**Expected Response**:
```
Based on your symptoms of fever and headache, here's what you should know:
...
⚠️ This is AI advice, not a diagnosis - always consult healthcare professionals.
```

### Step 8: Quick Feature Check (Optional - 3 min)

Test all major features:

```bash
# 1. Symptom Checker
Navigate to: http://localhost:3000/symptoms
Select: "Chest pain" + "Breathing difficulty"
Click: "Check Severity"
Expected: 🔴 URGENT with 102/108 emergency contacts

# 2. Government Schemes
Navigate to: http://localhost:3000/schemes
Click: "Check Eligibility"
Enter: Income = 250000, Ration Card = Yes
Expected: ✅ "You may be eligible" message

# 3. Translation (optional)
Click: Language toggle (हिन्दी)
Type: "मुझे बुखार है"
Expected: Hindi response
```

---

## ✅ Success Criteria

Your system is **fully operational** if:

- ✅ Backend returns `{"status": "healthy"}` at http://localhost:8000/health
- ✅ Frontend loads at http://localhost:3000 with disclaimer banner
- ✅ Chat accepts input and returns AI response within 3 seconds
- ✅ Response includes medical disclaimer
- ✅ Symptom checker categorizes correctly (MILD/MODERATE/URGENT)
- ✅ No error messages in terminal logs

**🎉 Congratulations!** Your HealthBuddy AI system is now running.

**Estimated Total Time**: 25-30 minutes (depending on internet speed for downloads)

---

## 📁 Project Structure

```
healthbuddy-ai/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── .gitignore                   # Git ignore rules
│
├── src/                         # Backend source code
│   ├── model/                   # T5 model loading & inference
│   │   ├── __init__.py
│   │   ├── loader.py           # Model loading & caching
│   │   ├── inference.py        # Text generation
│   │   ├── training.py         # Fine-tuning scripts (Colab)
│   │   └── evaluation.py       # Metrics computation
│   │
│   ├── api/                    # FastAPI backend
│   │   ├── main.py             # App initialization
│   │   ├── routes/             # API endpoints
│   │   │   ├── chat.py         # Health Q&A
│   │   │   ├── symptoms.py     # Symptom checker
│   │   │   ├── schemes.py      # Government schemes
│   │   │   ├── documents.py    # Document summarization
│   │   │   └── translation.py  # English-Hindi translation
│   │   ├── models/             # Pydantic request/response models
│   │   └── services/           # Business logic
│   │
│   └── utils/                  # Helper functions
│       ├── data_loader.py      # Load JSON files
│       ├── validators.py       # Input validation
│       └── formatters.py       # Response formatting
│
├── frontend/                   # Next.js application
│   ├── src/
│   │   ├── app/                # Next.js pages (App Router)
│   │   │   ├── page.tsx        # Home page with chat
│   │   │   ├── layout.tsx      # Root layout
│   │   │   ├── symptoms/       # Symptom checker page
│   │   │   ├── schemes/        # Government schemes page
│   │   │   └── documents/      # Document upload page
│   │   ├── components/         # React components
│   │   │   ├── ChatInterface.tsx
│   │   │   ├── SymptomChecker.tsx
│   │   │   ├── SchemeCard.tsx
│   │   │   ├── FileUploader.tsx
│   │   │   ├── LanguageToggle.tsx
│   │   │   └── Disclaimer.tsx
│   │   └── lib/                # API client & types
│   │       ├── api.ts          # Axios HTTP client
│   │       └── types.ts        # TypeScript interfaces
│   ├── public/                 # Static assets
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.js
│   └── tailwind.config.js
│
├── tests/                      # Test suite
│   ├── conftest.py             # pytest fixtures
│   ├── unit/                   # Unit tests
│   │   ├── test_model.py       # Model inference tests
│   │   ├── test_api.py         # API endpoint tests
│   │   └── test_utils.py       # Utility tests
│   ├── integration/            # Integration tests
│   │   ├── test_chat_flow.py   # E2E chat scenario
│   │   └── test_translation.py # Translation pipeline
│   └── fixtures/               # Test data
│       ├── sample_queries.json
│       └── mock_responses.json
│
├── data/                       # Static reference data
│   ├── schemes.json            # Government health schemes
│   ├── symptoms.json           # Symptom severity rules
│   ├── translations.json       # English-Hindi phrase cache
│   └── emergency_keywords.json # Emergency detection keywords
│
├── model/                      # AI models
│   ├── flan-t5-small/          # Base pre-trained model
│   └── health-t5-final/        # Fine-tuned model (after training)
│
├── docs/                       # Documentation
│   ├── ml-pipeline.md          # Training process guide
│   ├── learnings.md            # ML concepts learned
│   ├── demo-script.md          # Presentation flow
│   ├── project-report.md       # Academic report
│   └── progress/               # Weekly progress logs
│
├── notebooks/                  # Jupyter notebooks
│   └── training.ipynb          # Google Colab training notebook
│
├── results/                    # Evaluation results
│   └── metrics.json            # Accuracy, ROUGE, response times
│
└── specs/                      # Project specifications
    └── 001-healthbuddy-ai/
        ├── spec.md             # Feature specification
        ├── plan.md             # Implementation plan
        ├── research.md         # Technology research
        ├── data-model.md       # Data entities
        ├── quickstart.md       # Setup guide
        ├── tasks.md            # Task breakdown
        └── contracts/          # API contracts
            └── api.yaml        # OpenAPI 3.0.3 spec
```

---

## 🎬 Demo Scenarios

### Scenario 1: Basic Health Q&A (2 minutes)
**Demonstrates**: AI chatbot, conversation context, disclaimer enforcement

1. Open http://localhost:3000
2. Type: "I have fever and headache for 2 days"
3. Observe AI response with health advice
4. Follow-up: "Should I take medicine?"
5. Verify AI maintains context (references fever)
6. Check disclaimer appears on all responses

### Scenario 2: Emergency Symptom Detection (2 minutes)
**Demonstrates**: Symptom checker, emergency detection, 102/108 contacts

1. Navigate to `/symptoms`
2. Select symptoms: "Chest pain" + "Breathing difficulty"
3. Click "Check Severity"
4. Observe 🔴 URGENT classification
5. Verify emergency contacts (102/108) displayed prominently
6. Verify emergency warning message

### Scenario 3: Hindi Translation (2 minutes)
**Demonstrates**: Bilingual capability, translation model

1. Click language toggle to "हिन्दी"
2. Type: "मुझे बुखार है" (I have fever)
3. Observe Hindi response from AI
4. Verify bilingual display mode (both languages visible)
5. Toggle back to English - verify interface updates

### Scenario 4: Conversation Context (2 minutes)
**Demonstrates**: Multi-turn conversation, context maintenance

1. Chat: "What is diabetes?"
2. AI responds with diabetes explanation
3. Follow-up: "What foods should I avoid?"
4. Verify AI response relates to diabetes (context maintained)
5. Follow-up: "What about exercise?"
6. Verify 3+ turns of coherent conversation

### Scenario 5: Government Scheme Eligibility (2 minutes)
**Demonstrates**: Scheme information, eligibility assessment

1. Navigate to `/schemes`
2. View Ayushman Bharat scheme details
3. Click "Check Eligibility"
4. Input: Income = ₹2,50,000, Ration Card = Yes
5. Observe "✅ You may be eligible!" message
6. Verify scheme benefits and application process displayed

---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                        │
│              (Next.js 14 + React + Tailwind CSS)            │
│  ┌──────────┐  ┌────────────┐  ┌─────────┐  ┌──────────┐   │
│  │   Chat   │  │  Symptoms  │  │ Schemes │  │ Documents│   │
│  │Interface │  │  Checker   │  │  Info   │  │  Upload  │   │
│  └──────────┘  └────────────┘  └─────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                    HTTP/REST API (Axios)
                            │
┌─────────────────────────────────────────────────────────────┐
│                    BACKEND API (FastAPI)                     │
│  ┌──────────┐  ┌────────────┐  ┌─────────┐  ┌──────────┐   │
│  │  /chat   │  │ /symptoms  │  │/schemes │  │/documents│   │
│  │          │  │   /check   │  │         │  │/summarize│   │
│  └──────────┘  └────────────┘  └─────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                            │
                    ┌───────┴───────┐
                    │               │
┌───────────────────────┐  ┌────────────────────┐
│   AI MODEL LAYER      │  │   DATA LAYER       │
│  (Flan-T5-Small)      │  │  (JSON Files)      │
│  ┌─────────────────┐  │  │  ┌──────────────┐  │
│  │ Text Generation │  │  │  │ schemes.json │  │
│  │ Summarization   │  │  │  │ symptoms.json│  │
│  │ Translation     │  │  │  │translations  │  │
│  └─────────────────┘  │  │  └──────────────┘  │
└───────────────────────┘  └────────────────────┘
```

### Data Flow: Health Q&A Example

```
1. User types "I have fever" in React component
                    ↓
2. ChatInterface.tsx calls API via Axios
                    ↓
3. POST /chat → FastAPI endpoint (routes/chat.py)
                    ↓
4. Extract message, validate input
                    ↓
5. Call inference.py → generate_response()
                    ↓
6. T5 model tokenizes input: "question: I have fever"
                    ↓
7. Model generates output: "Rest, hydration, monitor..."
                    ↓
8. Post-process: inject disclaimer, check emergency keywords
                    ↓
9. Return JSON: {response: "...", disclaimer: "...", timestamp: "..."}
                    ↓
10. Frontend displays response in chat bubble
                    ↓
11. Store in session context for follow-up questions
```

---

## 🧠 Model Training

### Training Pipeline

1. **Data Collection** (Week 2):
   - Download Kaggle "Comprehensive Medical Q&A Dataset"
   - Download MedQuAD for supplemental Q&A pairs
   - Download OPUS-100 for English-Hindi translation

2. **Data Preprocessing** (Week 2):
   - Clean HTML tags, remove duplicates
   - Filter short/low-quality examples
   - Format for T5: `"question: {text}"` → `{answer}`
   - Split 80/10/10 (train/val/test)

3. **Fine-tuning** (Week 3-4):
   - Platform: Google Colab (T4 GPU, free tier)
   - Base model: `google/flan-t5-small` (80M parameters)
   - Hyperparameters:
     - Learning rate: 5e-5
     - Batch size: 8
     - Epochs: 3-5
     - Max length: 512 tokens
   - Training time: 2-4 hours

4. **Evaluation** (Week 4):
   - Test accuracy: 70-75% (target)
   - ROUGE-L score: ≥0.30 (summarization)
   - Response time: <3 seconds (laptop CPU)

### Training Notebook

See `notebooks/training.ipynb` for complete Google Colab training code.

### Quick Training Guide

```bash
# 1. Open Google Colab
# 2. Upload notebooks/training.ipynb
# 3. Runtime → Change runtime type → T4 GPU
# 4. Run all cells
# 5. Download fine-tuned model to model/health-t5-final/
```

**Note**: If fine-tuning fails or time is limited, the project can use the base `flan-t5-small` model or a pre-trained fallback model (e.g., `AventIQ-AI/t5-medical-chatbot`) as specified in the implementation plan.

---

## � Testing

### Running Tests

This project includes comprehensive unit and integration tests with 65%+ code coverage.

#### Run All Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Run all tests with verbose output
pytest tests/ -v

# Run tests with coverage report
pytest tests/ --cov=src --cov-report=html --cov-report=term

# Run specific test file
pytest tests/unit/test_model.py -v

# Run tests matching a pattern
pytest tests/ -k "chat" -v
```

#### Test Coverage Report

```bash
# Generate HTML coverage report
pytest tests/ --cov=src --cov-report=html

# View report in browser (macOS)
open htmlcov/index.html

# View report in browser (Linux)
xdg-open htmlcov/index.html

# View report in browser (Windows)
start htmlcov/index.html
```

**Expected Coverage**: 65-70% overall coverage with higher coverage (80%+) for critical components like model inference and API endpoints.

### Test Structure

```
tests/
├── conftest.py              # pytest fixtures and configuration
├── unit/                    # Unit tests (isolated components)
│   ├── test_model.py       # Model loading, inference, disclaimers
│   ├── test_api.py         # API endpoint tests (mocked dependencies)
│   └── test_utils.py       # Utility function tests
├── integration/             # Integration tests (end-to-end flows)
│   ├── test_chat_flow.py   # Full conversation scenarios
│   └── test_translation.py # Translation pipeline tests
└── fixtures/                # Test data
    ├── sample_queries.json
    └── mock_responses.json
```

### Key Test Scenarios

#### 1. Model Inference Test
```python
# tests/unit/test_model.py
def test_model_generates_response():
    """Test that model generates non-empty response"""
    response = generate_response("I have fever")
    assert len(response) > 0
    assert "⚠️" in response  # Disclaimer present
```

#### 2. API Endpoint Test
```python
# tests/unit/test_api.py
def test_chat_endpoint_returns_200(client):
    """Test chat endpoint with valid input"""
    response = client.post("/chat", json={"message": "fever"})
    assert response.status_code == 200
    assert "response" in response.json()
```

#### 3. Integration Test
```python
# tests/integration/test_chat_flow.py
def test_conversation_context_maintained(client):
    """Test multi-turn conversation context"""
    # First message
    r1 = client.post("/chat", json={"message": "I have fever"})
    # Follow-up referencing previous context
    r2 = client.post("/chat", json={"message": "Should I take medicine?"})
    assert "fever" in r2.json()["response"].lower()
```

### Manual Testing Checklist

Before demo or production deployment, manually verify:

- [ ] **Health endpoint**: http://localhost:8000/health returns `healthy`
- [ ] **Chat functionality**: Query "fever" returns appropriate advice with disclaimer
- [ ] **Conversation context**: Follow-up questions reference previous messages
- [ ] **Emergency detection**: "Chest pain" triggers urgent warning with 102/108
- [ ] **Symptom checker**: Symptoms categorize correctly (MILD/MODERATE/URGENT)
- [ ] **Government schemes**: Eligibility logic works (income threshold)
- [ ] **Document upload**: File validation rejects >5MB and non-.txt files
- [ ] **Translation**: Hindi input produces Hindi output
- [ ] **Disclaimers**: All responses include medical disclaimer
- [ ] **Error handling**: Empty input returns 400 error with message
- [ ] **Response time**: Queries complete within 3 seconds on average

### Performance Testing

```bash
# Simple concurrent request test (using Python)
python -c "
import requests
import concurrent.futures
import time

def test_request():
    start = time.time()
    r = requests.post('http://localhost:8000/chat', 
                      json={'message': 'fever', 'language': 'en'})
    duration = time.time() - start
    return r.status_code, duration

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    futures = [executor.submit(test_request) for _ in range(10)]
    results = [f.result() for f in futures]
    
    success = sum(1 for code, _ in results if code == 200)
    avg_time = sum(t for _, t in results) / len(results)
    print(f'Success: {success}/10, Avg time: {avg_time:.2f}s')
"
```

**Expected**: 10/10 success with avg response time <5s under concurrent load.

---

## 🔧 Troubleshooting

### Common Issues & Solutions

#### Issue 1: `ModuleNotFoundError: No module named 'transformers'`

**Symptom**: Backend fails to start with import error

**Solution**:
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Verify activation (should show venv path)
which python  # macOS/Linux
where python  # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

#### Issue 2: Model Loading Timeout (>30 seconds)

**Symptom**: Backend startup hangs at "Loading T5 model..."

**Solution**:
```bash
# Model may be downloading from Hugging Face on first run
# Be patient - initial download is ~300MB and takes 5-10 minutes

# To pre-download model manually:
python -c "
from transformers import T5ForConditionalGeneration, T5Tokenizer
T5ForConditionalGeneration.from_pretrained('google/flan-t5-small')
T5Tokenizer.from_pretrained('google/flan-t5-small')
print('Model downloaded successfully')
"

# Check model directory exists
ls -lh model/flan-t5-small/
# Should show: config.json, pytorch_model.bin (~300MB), tokenizer files
```

#### Issue 3: Port Already in Use

**Symptom**: `Error: Address already in use` when starting backend or frontend

**Solution**:
```bash
# Backend (port 8000)
# Find process using port 8000
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process (replace PID with actual process ID)
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows

# Or change backend port
uvicorn main:app --reload --port 8001

# Frontend (port 3000)
# Change port in package.json or use environment variable
PORT=3001 npm run dev
```

#### Issue 4: Frontend Can't Connect to Backend

**Symptom**: Chat sends message but no response, browser console shows `ERR_CONNECTION_REFUSED`

**Solution**:
```bash
# Verify backend is running
curl http://localhost:8000/health
# Should return: {"status":"healthy","model_loaded":true}

# Check backend logs in Terminal 1
# Look for errors or "Application startup complete"

# Verify API base URL in frontend
# Check: frontend/src/lib/api.ts
# Should be: http://localhost:8000

# If using different port, update NEXT_PUBLIC_API_URL
# Create: frontend/.env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8001" > frontend/.env.local
# Restart frontend: npm run dev
```

#### Issue 5: `torch not found` on Mac M1/M2

**Symptom**: `No module named 'torch'` or import error on Apple Silicon

**Solution**:
```bash
# Install PyTorch with CPU support for M1/M2
pip3 install torch torchvision torchaudio

# Or install from index URL
pip3 install torch torchvision torchaudio \
  --index-url https://download.pytorch.org/whl/cpu

# Verify installation
python -c "import torch; print(torch.__version__)"
```

#### Issue 6: Slow Response Times (>10 seconds)

**Symptom**: Chat takes very long to respond

**Possible Causes & Solutions**:
```bash
# 1. Model not loaded properly - check backend logs
# Should see: "Model loaded successfully"

# 2. CPU overload - close other applications
# Check CPU usage: top (macOS/Linux) or Task Manager (Windows)

# 3. Large model in memory - restart backend
# Ctrl+C in Terminal 1, then restart:
cd src/api && uvicorn main:app --reload

# 4. Using wrong model - verify model path
ls -lh model/flan-t5-small/
# Should be ~300MB, not >1GB

# 5. Try quantized model for faster inference
python scripts/quantize_model.py
# Then update loader.py to use quantized model
```

#### Issue 7: Frontend Shows White/Blank Page

**Symptom**: http://localhost:3000 loads but shows blank screen

**Solution**:
```bash
# Check browser console for errors (F12 or Cmd+Opt+I)

# Clear browser cache
# Chrome: Cmd+Shift+Delete (Mac) or Ctrl+Shift+Delete (Windows)
# Select "Cached images and files" and clear

# Rebuild frontend
cd frontend
rm -rf .next/  # Delete build cache
npm run dev     # Restart dev server

# Check Node.js version
node --version  # Should be 18.0+
npm --version   # Should be 9.0+

# If outdated, update Node.js:
# Download from: https://nodejs.org/
```

#### Issue 8: Test Failures

**Symptom**: `pytest tests/` shows failures

**Solution**:
```bash
# Run specific failing test with verbose output
pytest tests/unit/test_model.py::test_name -vv

# Check if model is loaded
python -c "from src.model.loader import load_model; load_model()"

# Update test fixtures if data changed
# Check: tests/fixtures/sample_queries.json

# Clear pytest cache
pytest --cache-clear

# Reinstall dependencies
pip install -r requirements.txt
```

#### Issue 9: Data Files Missing

**Symptom**: `FileNotFoundError: data/schemes.json not found`

**Solution**:
```bash
# Verify data directory structure
ls -lh data/
# Expected: schemes.json, symptoms.json, translations.json

# If missing, check Git status
git status
git checkout data/schemes.json  # Restore from Git

# Or create minimal data files
# See: specs/001-healthbuddy-ai/quickstart.md (Step 5)
# Copy data file creation commands
```

#### Issue 10: API Returns 500 Internal Server Error

**Symptom**: API calls return 500 status code

**Solution**:
```bash
# Check backend logs (Terminal 1) for detailed error

# Common causes:
# 1. Model inference timeout - increase timeout in inference.py
# 2. Invalid input format - check Pydantic validation
# 3. Missing dependencies - reinstall requirements.txt

# Enable debug mode for detailed errors
# In src/api/main.py, add:
app = FastAPI(debug=True)

# Restart backend and retry request
```

### Getting Help

If issues persist after troubleshooting:

1. **Check Backend Logs**: Terminal 1 usually shows detailed error messages
2. **Check Browser Console**: F12 → Console tab for frontend errors
3. **Review Documentation**: 
   - Feature Spec: `specs/001-healthbuddy-ai/spec.md`
   - Technical Plan: `specs/001-healthbuddy-ai/plan.md`
   - Quickstart Guide: `specs/001-healthbuddy-ai/quickstart.md`
4. **GitHub Issues**: Search existing issues or create new one
5. **Code Comments**: Read inline comments in source files for implementation details

---

## 📚 API Documentation

### Interactive API Documentation

Once the backend is running, access interactive API documentation at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints Summary

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|----------------|
| `/health` | GET | Health check | None |
| `/chat` | POST | Health Q&A chat | None |
| `/symptoms/check` | POST | Symptom severity checker | None |
| `/schemes` | GET | List government schemes | None |
| `/schemes/{scheme_id}` | GET | Get scheme details | None |
| `/schemes/eligibility` | POST | Check scheme eligibility | None |
| `/documents/summarize` | POST | Summarize medical document | None |
| `/translate` | POST | Translate text (EN↔HI) | None |

### Example API Calls

#### 1. Health Check
```bash
curl http://localhost:8000/health
```

**Response**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "timestamp": "2025-11-22T10:30:00Z"
}
```

#### 2. Chat - Basic Health Query
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I have fever and headache for 2 days",
    "language": "en",
    "context": null
  }'
```

**Response**:
```json
{
  "response": "Based on your symptoms of fever and headache for 2 days...\n\n⚠️ This is AI advice, not a diagnosis - always consult healthcare professionals.\n🎓 Educational Project - Not for Real Medical Use",
  "timestamp": "2025-11-22T10:31:00Z",
  "language": "en",
  "context_maintained": false
}
```

#### 3. Symptom Severity Check
```bash
curl -X POST http://localhost:8000/symptoms/check \
  -H "Content-Type: application/json" \
  -d '{
    "symptoms": ["Chest pain", "Breathing difficulty"],
    "duration_days": 0,
    "notes": null
  }'
```

**Response**:
```json
{
  "severity": "URGENT",
  "reasoning": "Critical symptoms detected: chest pain, breathing difficulty. These may indicate heart attack or pulmonary embolism.",
  "recommendations": [
    "Call emergency services immediately: 102 or 108",
    "Do not drive yourself - wait for ambulance",
    "Sit or lie down in comfortable position"
  ],
  "emergency_contacts": ["102", "108"],
  "requires_immediate_attention": true
}
```

#### 4. Government Scheme Eligibility
```bash
curl -X POST http://localhost:8000/schemes/eligibility \
  -H "Content-Type: application/json" \
  -d '{
    "scheme_id": "ayushman-bharat",
    "annual_income": 250000,
    "has_ration_card": true,
    "state": null
  }'
```

**Response**:
```json
{
  "scheme_id": "ayushman-bharat",
  "scheme_name": "Ayushman Bharat PM-JAY",
  "eligible": true,
  "reasoning": "Income ₹2,50,000 is below threshold ₹3,00,000. Has ration card.",
  "benefits": [
    "₹5 lakh health insurance coverage per family per year",
    "Cashless treatment at 25,000+ empaneled hospitals",
    "1,393 medical procedures covered"
  ],
  "next_steps": [
    "Visit nearest Ayushman Arogya Mandir with ration card and Aadhaar",
    "Get your Ayushman Bharat card issued on the spot"
  ],
  "contact_info": {
    "phone": "14555",
    "website": "https://pmjay.gov.in"
  }
}
```

#### 5. Document Summarization
```bash
curl -X POST http://localhost:8000/documents/summarize \
  -H "Content-Type: application/json" \
  -d '{
    "file_name": "blood_report.txt",
    "file_content": "Patient: John Doe\nBlood Pressure: 140/90 mmHg (Stage 1 Hypertension)\nTotal Cholesterol: 245 mg/dL (High)\nPrescribed: Amlodipine 5mg daily"
  }'
```

**Response**:
```json
{
  "key_findings": [
    {
      "finding": "Blood Pressure: 140/90 mmHg",
      "interpretation": "Stage 1 Hypertension (elevated)",
      "is_abnormal": true
    },
    {
      "finding": "Total Cholesterol: 245 mg/dL",
      "interpretation": "High (normal <200 mg/dL)",
      "is_abnormal": true
    }
  ],
  "medications": [
    {
      "name": "Amlodipine",
      "dosage": "5mg",
      "frequency": "daily",
      "purpose": "Blood pressure control"
    }
  ],
  "recommendations": [
    "Follow low-salt diet",
    "Exercise 30 minutes daily",
    "Monitor blood pressure weekly"
  ],
  "timestamp": "2025-11-22T10:32:00Z"
}
```

#### 6. Translation
```bash
curl -X POST http://localhost:8000/translate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "I have fever",
    "source_language": "en",
    "target_language": "hi"
  }'
```

**Response**:
```json
{
  "original_text": "I have fever",
  "translated_text": "मुझे बुखार है",
  "source_language": "en",
  "target_language": "hi",
  "cache_hit": true,
  "confidence": 1.0,
  "timestamp": "2025-11-22T10:33:00Z"
}
```

### Error Responses

All errors follow this format:

```json
{
  "detail": "Error message explaining what went wrong",
  "status_code": 400,
  "timestamp": "2025-11-22T10:34:00Z"
}
```

**Common Error Codes**:
- `400 Bad Request`: Invalid input (empty message, wrong format)
- `404 Not Found`: Resource doesn't exist (invalid scheme_id)
- `500 Internal Server Error`: Model timeout or processing failure
- `503 Service Unavailable`: Backend temporarily unavailable
- `504 Gateway Timeout`: Request took too long (>30s)

### API Contract

Full API specification available at:
- **OpenAPI YAML**: `specs/001-healthbuddy-ai/contracts/api.yaml`
- **Swagger UI**: http://localhost:8000/docs (when backend running)

---

## 🎬 Demo Scenarios

Comprehensive demo scenarios are documented in:
- **Demo Script**: [`docs/demo-script.md`](./docs/demo-script.md)

Quick demo flow (10 minutes total):

### Scenario 1: Basic Health Q&A (2 min)
1. Navigate to http://localhost:3000
2. Type: "I have fever and headache for 2 days"
3. Observe AI response with disclaimer
4. Follow-up: "Should I take medicine?"
5. Verify context maintained

### Scenario 2: Emergency Detection (2 min)
1. Go to http://localhost:3000/symptoms
2. Select: "Chest pain" + "Breathing difficulty"
3. Click "Check Severity"
4. Observe 🔴 URGENT with 102/108 contacts

### Scenario 3: Scheme Eligibility (2 min)
1. Go to http://localhost:3000/schemes
2. Click "Check Eligibility"
3. Enter: Income = ₹2,50,000, Ration Card = Yes
4. Observe "✅ You may be eligible" result

### Scenario 4: Document Summarization (2 min)
1. Go to http://localhost:3000/documents
2. Upload: `data/test_blood_report.txt`
3. Click "Summarize"
4. Observe extracted findings and medications

### Scenario 5: Hindi Translation (2 min)
1. Return to home page
2. Click language toggle to "हिन्दी"
3. Type: "मुझे बुखार है"
4. Observe Hindi response

**Full demo script with talking points**: [`docs/demo-script.md`](./docs/demo-script.md)

---

## �🤝 Contributing

This is an educational college project. Contributions are welcome for learning purposes!

### Development Workflow

```bash
# 1. Fork the repository
# 2. Create feature branch
git checkout -b feature/your-feature-name

# 3. Make changes
# 4. Run tests
pytest tests/ -v

# 5. Commit changes (conventional commits)
git commit -m "feat: add symptom duration tracking"

# 6. Push to your fork
git push origin feature/your-feature-name

# 7. Create Pull Request
```

### Code Standards
- **Python**: PEP 8, type hints required, 60% test coverage
- **TypeScript**: ESLint rules, strict type checking
- **Commits**: Conventional Commits format (`feat:`, `fix:`, `docs:`)
- **Documentation**: Inline comments explaining AI concepts

---

## 🗺️ Roadmap

### Completed (v1.0.0)
- ✅ Basic health Q&A chatbot
- ✅ Symptom severity checker
- ✅ Government scheme information
- ✅ Medical document summarization
- ✅ English-Hindi translation
- ✅ Emergency detection
- ✅ Next.js frontend with responsive design
- ✅ Comprehensive testing suite

### Future Enhancements (v2.0.0+)
- 🔄 User accounts and persistent conversation history (database integration)
- 🔄 More Indian languages (Tamil, Telugu, Bengali, Marathi)
- 🔄 Voice input/output capabilities
- 🔄 Integration with real-time medical APIs
- 🔄 Larger model support (Flan-T5-Base, Flan-T5-Large)
- 🔄 Mobile app (React Native)
- 🔄 Doctor consultation booking integration
- 🔄 Medication reminder system
- 🔄 Health record management

---

## 📄 License

**Educational Project License**

This project is developed for educational purposes as part of an AI/ML college course. The code is provided as-is for learning and demonstration.

### Terms
- ✅ Free to use for educational purposes
- ✅ Can be referenced in resumes/portfolios
- ✅ Can be forked for learning
- ❌ Not for commercial use without permission
- ❌ Not for real medical advice or diagnosis

### Datasets
- **Kaggle Medical Q&A**: [Kaggle License](https://www.kaggle.com/datasets)
- **MedQuAD**: Public domain (NIH)
- **OPUS-100**: Apache 2.0 License

### Model
- **Flan-T5-Small**: Apache 2.0 License (Google)

---

## 🙏 Acknowledgments

### Datasets
- **Kaggle** - Comprehensive Medical Q&A Dataset
- **NIH** - MedQuAD (Medical Question Answering Dataset)
- **OPUS** - English-Hindi translation pairs

### Technologies
- **Hugging Face** - Transformers library and model hub
- **FastAPI** - Modern Python web framework
- **Next.js** - React framework with server-side rendering
- **Google Colab** - Free GPU access for model training

### Inspiration
- **Healthcare accessibility** in India
- **Government initiatives** (Ayushman Bharat)
- **Open-source AI/ML** community

---

## 📞 Contact & Support

### Project Information
- **GitHub**: https://github.com/yourusername/healthbuddy-ai
- **Documentation**: See `docs/` folder
- **Issues**: Use GitHub Issues for bug reports

### Emergency Medical Services (India)
- **Ambulance**: 102
- **Emergency**: 108
- **Health Helpline**: 104

### Developer
- **Name**: [Your Name]
- **Email**: [your.email@example.com]
- **Institution**: [Your College Name]
- **Course**: AI/ML Project

---

## 📊 Project Stats

- **Lines of Code**: ~10,000+
- **Development Time**: 8 weeks
- **Test Coverage**: 60%+
- **API Endpoints**: 10
- **React Components**: 15+
- **Model Parameters**: 80M (Flan-T5-Small)
- **Training Data**: 5K-10K examples
- **Languages**: Python, TypeScript
- **Frameworks**: FastAPI, Next.js, React

---

<div align="center">

**Made with ❤️ for learning AI/ML**

⭐ **Star this repo if you found it helpful!** ⭐

</div>
