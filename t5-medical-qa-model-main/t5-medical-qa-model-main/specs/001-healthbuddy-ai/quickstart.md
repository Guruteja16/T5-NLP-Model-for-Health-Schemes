# QuickStart Guide: HealthBuddy AI

**Last Updated**: 2025-11-21  
**Time to Complete**: 30-45 minutes  
**Difficulty**: Intermediate (college project level)

---

## Prerequisites

### Required Software

| Software | Minimum Version | Purpose |
|----------|----------------|---------|
| Python | 3.10+ | Backend runtime environment |
| pip | 21.0+ | Python package management |
| Node.js | 18.0+ | Frontend runtime environment |
| npm | 9.0+ | Node.js package management |
| Git | 2.30+ | Version control |
| VS Code | 1.75+ | IDE (recommended) |

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8GB | 16GB |
| Storage | 5GB free | 10GB free |
| CPU | Intel i5 / Ryzen 5 | Intel i7 / Ryzen 7 |
| GPU | Not required | Not required |

### Optional Accounts

- **Google Account**: For Colab training (free tier)
- **Kaggle Account**: For dataset downloads (free)
- **GitHub Account**: For version control (free)

---

## Step 1: Clone Repository

```bash
# Clone the project
git clone https://github.com/yourname/healthbuddy-ai.git
cd healthbuddy-ai

# Checkout feature branch
git checkout 001-healthbuddy-ai
```

**Expected Output**: `Already on '001-healthbuddy-ai'` or `Switched to branch '001-healthbuddy-ai'`

---

## Step 2: Set Up Python Environment

### Option A: Using venv (Recommended)

```bash
# Create virtual environment
python3.10 -m venv venv

# Activate environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate

# Verify Python version
python --version  # Should show Python 3.10.x or higher
```

### Option B: Using conda

```bash
# Create conda environment
conda create -n healthbuddy python=3.10

# Activate environment
conda activate healthbuddy

# Verify
python --version
```

**Expected Output**: `Python 3.10.x` or `Python 3.11.x`

---

## Step 3: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install core dependencies
pip install -r requirements.txt
```

**Expected `requirements.txt` contents**:
```txt
# ML/AI Framework
transformers==4.35.0
torch==2.0.1
sentencepiece==0.1.99

# Backend
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0

# Data Processing
pandas==2.1.3
numpy==1.26.2

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.1

# Evaluation
rouge-score==0.1.2
nltk==3.8.1

# Utilities
python-multipart==0.0.6
aiofiles==23.2.1
```

**Installation Time**: 5-10 minutes (depending on internet speed)

---

## Step 4: Download Pre-trained Model

### Option 1: Download from Hugging Face (Recommended)

```bash
# Create model directory
mkdir -p model

# Download model (this will be done in code)
python -c "from transformers import T5ForConditionalGeneration, T5Tokenizer; \
T5ForConditionalGeneration.from_pretrained('google/flan-t5-small').save_pretrained('./model/flan-t5-small'); \
T5Tokenizer.from_pretrained('google/flan-t5-small').save_pretrained('./model/flan-t5-small')"
```

**Download Size**: ~300MB  
**Download Time**: 3-5 minutes

### Option 2: Use Fine-tuned Model (After Training)

If you've already completed model training:
```bash
# Copy fine-tuned model from Colab
# (Download from Google Drive or copy checkpoint files)
cp -r /path/to/health-t5-final ./model/
```

---

## Step 5: Prepare Data Files

```bash
# Create data directory
mkdir -p data

# Create symptom rules
cat > data/symptoms.json << 'EOF'
{
  "symptom_categories": {
    "mild": ["Common cold", "Mild headache", "Fatigue", "Nausea"],
    "moderate": ["Fever", "Cough", "Body ache", "Sore throat"],
    "urgent": ["Chest pain", "Breathing difficulty", "Severe bleeding", "Loss of consciousness"]
  },
  "emergency_keywords": [
    "chest pain", "heart attack", "can't breathe",
    "severe bleeding", "unconscious", "seizure"
  ]
}
EOF

# Create translation cache (sample)
cat > data/translations.json << 'EOF'
{
  "en:hi:I have fever": "मुझे बुखार है",
  "en:hi:I have a headache": "मुझे सिर में दर्द है",
  "en:hi:Consult a doctor": "डॉक्टर से परामर्श लें",
  "hi:en:मुझे बुखार है": "I have fever"
}
EOF
```

---

## Step 6: Project Structure Verification

Verify your directory structure:
```bash
tree -L 2 -I 'venv|__pycache__|*.pyc'
```

**Expected Structure**:
```
healthbuddy-ai/
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── model/          # T5 model loading & inference
│   ├── api/            # FastAPI backend
│   └── utils/          # Helper functions
├── frontend/           # Next.js application
│   ├── src/
│   │   ├── app/        # Next.js pages
│   │   ├── components/ # React components
│   │   └── lib/        # API client, types
│   ├── public/
│   ├── package.json
│   └── tsconfig.json
├── tests/
│   ├── unit/
│   └── integration/
├── data/
│   ├── symptoms.json
│   └── translations.json
├── model/
│   └── flan-t5-small/  # Downloaded model
├── docs/
│   └── ml-pipeline.md
└── specs/
    └── 001-healthbuddy-ai/
        ├── spec.md
        ├── plan.md
        ├── research.md
        ├── data-model.md
        ├── quickstart.md
        └── contracts/
```

---

## Step 7: Run Backend Server

```bash
# Start FastAPI server
cd src/api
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

**Verify Backend**:
Open browser: http://localhost:8000/docs
- You should see Swagger UI with all API endpoints
- Try `GET /health` endpoint - should return `{"status": "healthy", "model_loaded": true}`

**Troubleshooting**:
- **Port 8000 already in use**: Change port to 8001 (`--port 8001`)
- **Model not found**: Verify `./model/flan-t5-small/` exists
- **Module not found**: Ensure virtual environment is activated

---

## Step 7.5: Create Next.js Frontend Project

```bash
# Navigate to project root
cd /path/to/healthbuddy-ai

# Create Next.js app with TypeScript
npx create-next-app@latest frontend --typescript --tailwind --app --no-src-dir

# When prompted, select:
# ✔ Would you like to use TypeScript? … Yes
# ✔ Would you like to use ESLint? … Yes
# ✔ Would you like to use Tailwind CSS? … Yes
# ✔ Would you like to use `src/` directory? … No
# ✔ Would you like to use App Router? … Yes
# ✔ Would you like to customize the default import alias? … No

# Navigate to frontend
cd frontend

# Install additional dependencies
npm install axios @mui/material @mui/icons-material @emotion/react @emotion/styled
# OR if using Tailwind only (recommended for simplicity)
npm install axios
```

**Frontend Package.json**:
```json
{
  "name": "healthbuddy-frontend",
  "version": "1.0.0",
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "next": "14.0.4",
    "react": "18.2.0",
    "react-dom": "18.2.0",
    "axios": "^1.6.2",
    "typescript": "^5.3.3"
  },
  "devDependencies": {
    "@types/node": "^20.10.5",
    "@types/react": "^18.2.45",
    "@types/react-dom": "^18.2.18",
    "autoprefixer": "^10.4.16",
    "eslint": "^8.56.0",
    "eslint-config-next": "14.0.4",
    "postcss": "^8.4.32",
    "tailwindcss": "^3.4.0"
  }
}
```

---

## Step 8: Setup and Run Frontend (New Terminal)

Open a **new terminal** (keep backend running):

```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies (first time only)
npm install
# OR if you prefer yarn
yarn install

# Run Next.js development server
npm run dev
# OR
yarn dev
```

**Expected Output**:
```
- ready started server on 0.0.0.0:3000, url: http://localhost:3000
- event compiled client and server successfully
- wait compiling...
- event compiled successfully
```

**Verify Frontend**:
1. Open browser to http://localhost:3000
2. You should see:
   - Title: "🏥 HealthBuddy AI - Educational Healthcare Assistant"
   - Warning banner with disclaimer
   - Chat interface with message input
   - Navigation menu or tabs for features

**Example Frontend Code Structure**:

Create `frontend/src/app/page.tsx`:
```typescript
'use client'
import { useState } from 'react'
import axios from 'axios'

export default function Home() {
  const [messages, setMessages] = useState<Array<{role: string, content: string}>>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)

  const sendMessage = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim()) return

    const userMsg = { role: 'user', content: input }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      const response = await axios.post('http://localhost:8000/chat', {
        message: input,
        language: 'en'
      })
      
      const aiMsg = { role: 'assistant', content: response.data.response }
      setMessages(prev => [...prev, aiMsg])
    } catch (error) {
      console.error('Error:', error)
      const errorMsg = { role: 'assistant', content: 'Error: Could not reach backend' }
      setMessages(prev => [...prev, errorMsg])
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-4">🏥 HealthBuddy AI</h1>
        <div className="bg-yellow-100 border-l-4 border-yellow-500 p-4 mb-4">
          <p className="text-sm">⚠️ Educational Project - Always Consult Real Doctors</p>
        </div>

        <div className="bg-white rounded-lg shadow p-6 h-96 overflow-y-auto mb-4">
          {messages.map((msg, idx) => (
            <div key={idx} className={`mb-4 ${msg.role === 'user' ? 'text-right' : 'text-left'}`}>
              <span className={`inline-block p-3 rounded-lg ${
                msg.role === 'user' ? 'bg-blue-500 text-white' : 'bg-gray-200'
              }`}>
                {msg.content}
              </span>
            </div>
          ))}
        </div>

        <form onSubmit={sendMessage} className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about symptoms..."
            className="flex-1 px-4 py-2 border rounded-lg"
            disabled={loading}
          />
          <button 
            type="submit"
            disabled={loading}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Sending...' : 'Send'}
          </button>
        </form>

        <footer className="mt-8 text-center text-red-600 font-semibold">
          🚨 Emergency: Dial 102 (Ambulance) or 108 (Emergency)
        </footer>
      </div>
    </main>
  )
}
```

**First Test**:
1. Type in chat: "I have fever and headache"
2. Press Enter
3. Wait ~2-3 seconds
4. AI should respond with health advice + disclaimer

---

## Step 9: Run Tests

In a **third terminal**:

```bash
# Activate environment
source venv/bin/activate

# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

**Expected Output**:
```
tests/unit/test_model.py::test_model_inference PASSED                [ 20%]
tests/unit/test_api.py::test_chat_endpoint PASSED                    [ 40%]
tests/unit/test_utils.py::test_symptom_severity PASSED               [ 60%]
tests/integration/test_chat_flow.py::test_full_conversation PASSED   [ 80%]
tests/integration/test_translation.py::test_translate PASSED         [100%]

---------- coverage: 65% ----------
```

**View Coverage Report**:
```bash
open htmlcov/index.html  # macOS
# OR
start htmlcov/index.html  # Windows
```

---

## Step 10: Demo Scenarios

### Scenario 1: Basic Health Q&A

1. **Open Next.js App** (http://localhost:3000)
2. **Type**: "I have fever and headache for 2 days"
3. **Expected**: AI response with advice + disclaimer
4. **Follow-up**: "Should I take medicine?"
5. **Expected**: Context-aware response referencing fever

### Scenario 2: Symptom Checker

1. **Sidebar** → "Symptom Checker"
2. **Select**: Fever, Cough, Headache
3. **Click**: "Check Severity"
4. **Expected**: 🟡 MODERATE classification with recommendations

### Scenario 3: Emergency Detection

1. **Select symptoms**: Chest Pain, Breathing Difficulty
2. **Click**: "Check Severity"
3. **Expected**: 🔴 URGENT warning with 102/108 contacts

### Scenario 4: Hindi Translation

1. **Sidebar** → Language = "हिन्दी"
2. **Type**: "मुझे बुखार है"
3. **Expected**: Hindi response (may show both languages side-by-side)

---

## Common Issues & Solutions

### Issue: `ModuleNotFoundError: No module named 'transformers'`
**Solution**: Activate virtual environment and reinstall dependencies
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: `Connection refused to localhost:8000`
**Solution**: Ensure backend is running
```bash
# Check if backend is running
curl http://localhost:8000/health

# Restart backend if needed
cd src/api && uvicorn main:app --reload
```

### Issue: Model loading is very slow (>30 seconds)
**Solution**: Model may be downloading from Hugging Face
```bash
# Pre-download model
python -c "from transformers import T5ForConditionalGeneration; \
T5ForConditionalGeneration.from_pretrained('google/flan-t5-small')"
```

### Issue: `torch not found` on M1/M2 Mac
**Solution**: Install PyTorch with MPS support
```bash
pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### Issue: Port 3000 already in use
**Solution**: Change Next.js port
```bash
# In package.json, modify the dev script:
"scripts": {
  "dev": "next dev -p 3001"
}
# OR set PORT environment variable
PORT=3001 npm run dev
```

### Issue: Response is gibberish or nonsensical
**Solution**: Model not fine-tuned yet - using base Flan-T5
- Either complete model training (see Training Guide)
- Or lower expectations for educational demo (base model still functional)

---

## Next Steps

### For Development

1. **Train Custom Model**: Follow `docs/training-guide.md` to fine-tune on medical Q&A data
2. **Add Features**: Implement document summarization, expand scheme database
3. **Improve Tests**: Increase coverage to 80%+
4. **Documentation**: Write inline code comments explaining AI concepts

### For Demo Preparation

1. **Create Demo Script**: Write `docs/demo-script.md` with timed scenarios
2. **Prepare Slides**: Create PowerPoint with architecture diagrams
3. **Record Video**: Screen capture of working system (backup for live demo)
4. **Write Report**: Complete `docs/project-report.md` with methodology, results

### For Deployment (Optional)

1. **Docker**: Containerize application for easy deployment
2. **Hugging Face Spaces**: Deploy for free public hosting
3. **Cloud**: Deploy to AWS/GCP/Azure (requires account)

---

## Getting Help

### Documentation
- **Feature Spec**: `specs/001-healthbuddy-ai/spec.md`
- **Technical Plan**: `specs/001-healthbuddy-ai/plan.md`
- **Data Model**: `specs/001-healthbuddy-ai/data-model.md`
- **API Contracts**: `specs/001-healthbuddy-ai/contracts/api.yaml`

### Resources
- **Transformers Docs**: https://huggingface.co/docs/transformers/
- **FastAPI Tutorial**: https://fastapi.tiangolo.com/tutorial/
- **Next.js Docs**: https://nextjs.org/docs
- **React Docs**: https://react.dev/

### Community
- **Hugging Face Forum**: https://discuss.huggingface.co/
- **FastAPI Discord**: https://discord.com/invite/VQjSZaeJmf
- **Next.js Discord**: https://discord.com/invite/bUG2bvbtHy
- **React Community**: https://react.dev/community

---

## Success Checklist

- [ ] Virtual environment activated
- [ ] Python dependencies installed (`pip list` shows transformers, fastapi)
- [ ] Node.js dependencies installed (`npm list` in frontend/ shows next, react)
- [ ] Model downloaded (300MB in `model/flan-t5-small/`)
- [ ] Data files created (`data/symptoms.json`, `translations.json`)
- [ ] Backend running (http://localhost:8000/docs accessible)
- [ ] Frontend running (http://localhost:3000 shows UI)
- [ ] Tests passing (`pytest tests/` shows 5/5 passed)
- [ ] Chat works (type "fever" → get AI response)
- [ ] Symptom checker works (select symptoms → get severity)
- [ ] Emergency warning works (select chest pain → see 🔴 URGENT)

**Estimated Setup Time**: 30-45 minutes

---

## Development Workflow

Daily workflow once setup is complete:

```bash
# 1. Activate environment
source venv/bin/activate

# 2. Pull latest changes
git pull origin 001-healthbuddy-ai

# 3. Start backend (Terminal 1)
cd src/api && uvicorn main:app --reload

# 4. Start frontend (Terminal 2)
cd frontend && npm run dev

# 5. Make changes, test, commit
git add .
git commit -m "feat: add symptom duration tracking"
git push origin 001-healthbuddy-ai

# 6. Run tests before pushing
pytest tests/ -v
```

---

**Last Updated**: 2025-11-21  
**Document Version**: 1.0.0  
**Related**: [spec.md](./spec.md) | [plan.md](./plan.md) | [data-model.md](./data-model.md)
