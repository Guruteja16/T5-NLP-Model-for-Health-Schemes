# Research Documentation: HealthBuddy AI

**Date**: 2025-11-21  
**Feature**: 001-healthbuddy-ai  
**Purpose**: Phase 0 research findings for technical decisions and best practices

---

## 1. T5 Model Selection & Fine-Tuning

### Decision: google/flan-t5-small (80M parameters)

**Rationale**:
- **Size**: 80M parameters, ~300MB model file fits in student laptop RAM
- **Performance**: Can run CPU inference in <3 seconds on i5/Ryzen 5 laptops
- **Fine-tuning feasibility**: Trains in 2-4 hours on Google Colab T4 GPU with 5K-10K examples
- **Pre-trained capabilities**: FLAN instruction tuning provides strong zero-shot baseline for medical Q&A
- **Multi-task ready**: Text-to-text format naturally supports Q&A, summarization, translation

**Alternatives Considered**:
1. **T5-base (220M params)** - Rejected: 3x larger, requires 6-8GB RAM, slower inference (5-7s)
2. **T5-large (770M params)** - Rejected: Too large for laptop demos, needs GPU inference
3. **BioMedLM (2.7B params)** - Rejected: Medical-specific but cannot run on student laptops
4. **GPT-2** - Rejected: Decoder-only, worse at structured tasks like summarization
5. **BERT-based models** - Rejected: Encoder-only, cannot generate text responses

**Implementation Notes**:
- Use Hugging Face Transformers `T5ForConditionalGeneration` and `T5Tokenizer`
- Input format: `"question: {user_query}"` → Output: `"medical_advice_text"`
- Max input length: 512 tokens, max output length: 200 tokens
- Training: AdamW optimizer, learning rate 5e-5, batch size 4-8, 3-5 epochs

---

## 2. Training Data Strategy

### Decision: Kaggle "Comprehensive Medical Q&A Dataset" + Supplementary Sources

**Rationale**:
- **Primary Dataset**: Kaggle dataset has 47K+ medical Q&A pairs, proven for T5 fine-tuning
- **Accessibility**: Free download, no API limits, includes example notebooks
- **Quality**: Curated medical questions with professional-quality answers
- **Supplementary Sources**: MedQuAD (47,457 pairs), HealthSearchQA for diversity

**Data Preparation Pipeline**:
1. **Download**: Kaggle dataset via API or manual download
2. **Preprocessing**:
   - Clean HTML tags, normalize whitespace
   - Filter questions >10 words (remove noise)
   - Deduplicate similar Q&A pairs (cosine similarity >0.9)
3. **Format Conversion**:
   ```python
   # Input format for T5
   "question: I have fever and cough for 3 days"
   # Output format
   "Common cold symptoms. Rest, hydration, paracetamol if needed. See doctor if >5 days or worsens."
   ```
4. **Train/Val/Test Split**: 80% train (4K-8K), 10% validation (500-1K), 10% test (500-1K)

**Custom Dataset Creation**:
- **Symptom-to-Advice**: 50-100 curated symptom combinations mapped to severity + advice
- **Hindi Translation**: OPUS-100 English-Hindi pairs (1K common health phrases)

**Alternatives Considered**:
1. **PubMedQA** - Rejected: Research paper format, not conversational
2. **MEDIQA** - Rejected: Medical exam questions, too technical for college demo
3. **Web scraping health forums** - Rejected: Legal concerns, inconsistent quality
4. **ChatGPT synthetic data** - Rejected: Academic integrity concerns

---

## 3. Google Colab Training Setup

### Decision: Google Colab Free Tier with T4 GPU

**Rationale**:
- **Cost**: Free tier provides T4 GPU (15GB VRAM) or TPU v5e-1 (16GB HBM2 memory)
- **Sufficient Power**: T5-Small fine-tuning completes in 2-4 hours (3-5 epochs, 5K examples)
- **Session Limits**: 12-hour sessions adequate for training + evaluation
- **Checkpoint Strategy**: Save model every epoch to Google Drive in case of disconnection

**Training Configuration**:
```python
from transformers import Trainer, TrainingArguments

training_args = TrainingArguments(
    output_dir="./health-t5-checkpoints",
    num_train_epochs=3,
    per_device_train_batch_size=8,  # T4 can handle 8 for T5-Small
    learning_rate=5e-5,
    warmup_steps=500,
    weight_decay=0.01,
    logging_steps=100,
    eval_steps=500,
    save_steps=500,
    save_total_limit=2,  # Keep only 2 best checkpoints
    load_best_model_at_end=True,
    metric_for_best_model="eval_loss",
    evaluation_strategy="steps",
    fp16=True,  # Mixed precision for faster training
)
```

**Session Management**:
- Mount Google Drive: `from google.colab import drive; drive.mount('/content/drive')`
- Auto-save checkpoints: `save_steps=500` writes to Drive every 500 steps
- Resume training: `trainer = Trainer(..., resume_from_checkpoint="./health-t5-checkpoints/checkpoint-1500")`

**Alternatives Considered**:
1. **Kaggle Notebooks** - Rejected: GPU quota limits (30 hours/week), less stable
2. **Local GPU training** - Rejected: Students may not have GPUs
3. **Colab Pro ($10/month)** - Rejected: Project budget is zero
4. **AWS SageMaker** - Rejected: Requires credit card, learning curve

---

## 4. Model Optimization for Laptop Demos

### Decision: Dynamic Quantization (Optional) + Model Caching

**Rationale**:
- **Base Size**: Flan-T5-Small is 300MB, acceptable for demos
- **Quantization**: PyTorch dynamic quantization can reduce to ~80MB if needed
- **Trade-offs**: 5-10% accuracy drop acceptable for educational demo
- **Caching**: Load model once at FastAPI startup, reuse for all requests

**Optimization Techniques**:
1. **Dynamic Quantization** (if needed):
   ```python
   import torch
   model_fp32 = T5ForConditionalGeneration.from_pretrained("./health-t5-final")
   model_int8 = torch.quantization.quantize_dynamic(
       model_fp32, {torch.nn.Linear}, dtype=torch.qint8
   )
   torch.save(model_int8.state_dict(), "./health-t5-quantized.pth")
   ```
   - Reduces size: 300MB → 80MB
   - Inference speedup: 1.5-2x faster on CPU
   - Accuracy impact: -3% to -5% (acceptable for demo)

2. **Model Caching**:
   ```python
   # FastAPI startup event
   @app.on_event("startup")
   async def load_model():
       global model, tokenizer
       model = T5ForConditionalGeneration.from_pretrained("./health-t5-final")
       tokenizer = T5Tokenizer.from_pretrained("./health-t5-final")
       model.eval()  # Set to inference mode
   ```

3. **Inference Optimization**:
   - Use `torch.no_grad()` context for inference
   - Batch size 1 (single user demo)
   - Early stopping: `num_beams=1` (greedy decoding faster than beam search)

**Alternatives Considered**:
1. **Knowledge Distillation** - Rejected: Requires training student model, complex
2. **Pruning** - Rejected: Accuracy drops >10%, T5-Small already small
3. **ONNX Runtime** - Rejected: Additional dependency, limited T5 support

---

## 5. FastAPI Backend Architecture

### Decision: FastAPI with Singleton Model Pattern

**Rationale**:
- **Speed**: ASGI async framework, faster than Flask for concurrent requests
- **Auto Docs**: Swagger UI auto-generated at `/docs` for demo
- **Type Safety**: Pydantic models enforce request/response validation
- **Simplicity**: Minimal boilerplate, suitable for college project

**API Design Pattern**:
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="HealthBuddy AI API", version="1.0.0")

# Global model (loaded once)
model = None
tokenizer = None

@app.on_event("startup")
async def load_model():
    global model, tokenizer
    model = T5ForConditionalGeneration.from_pretrained("./health-t5-final")
    tokenizer = T5Tokenizer.from_pretrained("./health-t5-final")

class HealthQuery(BaseModel):
    message: str
    language: str = "en"  # "en" or "hi"

class HealthResponse(BaseModel):
    response: str
    language: str
    timestamp: str

@app.post("/chat", response_model=HealthResponse)
async def chat(query: HealthQuery):
    # Generate response
    input_text = f"question: {query.message}"
    inputs = tokenizer(input_text, return_tensors="pt", max_length=512, truncation=True)
    outputs = model.generate(**inputs, max_length=200, num_beams=1)
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    return HealthResponse(
        response=response,
        language=query.language,
        timestamp=datetime.now().isoformat()
    )
```

**Key Endpoints**:
- `POST /chat`: Health Q&A with conversation context
- `GET /schemes`: Government health schemes information
- `POST /symptoms`: Symptom severity checker
- `POST /summarize`: Medical document summarization
- `POST /translate`: English-Hindi translation

**Alternatives Considered**:
1. **Flask** - Rejected: Slower WSGI, no async support, manual API docs
2. **Django REST Framework** - Rejected: Overkill for simple API, complex setup
3. **Monolithic approach** - Rejected: Tightly couples UI and logic, harder to test and scale

---

## 6. Next.js Frontend Design

### Decision: Next.js 14 with React 18 and TypeScript

**Rationale**:
- **Modern Stack**: Next.js 14 with App Router provides server-side rendering and optimal performance
- **Resume Value**: React/Next.js skills highly valued in job market, demonstrates full-stack capability
- **Component Reusability**: Modular React components for chat, symptoms, schemes
- **Professional UI**: Material-UI or Tailwind CSS for polished, responsive design
- **TypeScript**: Type safety improves code quality and reduces runtime errors
- **Production Ready**: Can easily deploy to Vercel for free hosting

**UI Structure** (Next.js App Router):

```typescript
// app/page.tsx - Main Chat Page
'use client'
import { useState } from 'react'
import { ChatInterface } from '@/components/ChatInterface'
import { Disclaimer } from '@/components/Disclaimer'
import { LanguageToggle } from '@/components/LanguageToggle'
import axios from 'axios'

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([])
  const [language, setLanguage] = useState<'en' | 'hi'>('en')

  const sendMessage = async (text: string) => {
    const userMsg = { role: 'user', content: text, timestamp: new Date() }
    setMessages(prev => [...prev, userMsg])

    try {
      const response = await axios.post('http://localhost:8000/chat', {
        message: text,
        language: language
      })
      
      const aiMsg = { 
        role: 'assistant', 
        content: response.data.response,
        timestamp: new Date()
      }
      setMessages(prev => [...prev, aiMsg])
    } catch (error) {
      console.error('Chat error:', error)
    }
  }

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="container mx-auto p-4">
        <h1 className="text-3xl font-bold mb-4">
          🏥 HealthBuddy AI - Educational Healthcare Assistant
        </h1>
        
        <Disclaimer />
        <LanguageToggle language={language} onChange={setLanguage} />
        
        <ChatInterface 
          messages={messages} 
          onSendMessage={sendMessage}
        />
        
        <footer className="mt-8 text-center text-red-600 font-semibold">
          🚨 Emergency: Dial 102 (Ambulance) or 108 (Emergency)
        </footer>
      </div>
    </main>
  )
}
```

```typescript
// components/ChatInterface.tsx
import { Message } from '@/lib/types'

interface Props {
  messages: Message[]
  onSendMessage: (text: string) => void
}

export function ChatInterface({ messages, onSendMessage }: Props) {
  const [input, setInput] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (input.trim()) {
      onSendMessage(input)
      setInput('')
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="h-96 overflow-y-auto mb-4">
        {messages.map((msg, idx) => (
          <div key={idx} className={`mb-4 ${msg.role === 'user' ? 'text-right' : 'text-left'}`}>
            <div className={`inline-block p-3 rounded-lg ${
              msg.role === 'user' 
                ? 'bg-blue-500 text-white' 
                : 'bg-gray-200 text-gray-800'
            }`}>
              {msg.content}
            </div>
          </div>
        ))}
      </div>
      
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about health symptoms..."
          className="flex-1 px-4 py-2 border rounded-lg"
        />
        <button 
          type="submit"
          className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          Send
        </button>
      </form>
    </div>
  )
}
```

**Key Features**:
- Chat history with React useState hooks
- Language toggle component (English/Hindi)
- Separate pages for symptom checker, schemes, file upload (Next.js routing)
- Emergency contact footer component
- Medical disclaimer banner component
- TypeScript type safety for API responses
- Responsive design with Tailwind CSS or Material-UI

**Alternatives Considered**:
1. **Plain React (CRA/Vite)** - Rejected: No SSR, more manual routing setup compared to Next.js
2. **Gradio** - Rejected: Less customizable, primarily for ML demos, not full web framework
3. **Vue/Nuxt** - Rejected: Smaller ecosystem than React/Next.js, less job market relevance

---

## 7. Multi-Language Support (English-Hindi)

### Decision: T5-based Translation + Pre-computed Phrases

**Rationale**:
- **Hybrid Approach**: T5 can translate (trained on OPUS-100), but cache common phrases
- **Offline Capability**: Store 100-200 common translations in JSON for instant lookup
- **Fallback**: Google Translate API free tier for rare phrases (100 requests/day)
- **Scope**: English-Hindi only (manageable in 2-3 weeks)

**Implementation Strategy**:
1. **Pre-computed Translations** (`data/translations.json`):
   ```json
   {
     "I have fever": "मुझे बुखार है",
     "Consult a doctor": "डॉक्टर से परामर्श लें",
     "Emergency contact": "आपातकालीन संपर्क"
   }
   ```

2. **T5 Translation Fine-tuning**:
   - Train on OPUS-100 English-Hindi pairs (1K health-related sentences)
   - Input format: `"translate English to Hindi: I have fever"`
   - Output: `"मुझे बुखार है"`

3. **Translation Service**:
   ```python
   @app.post("/translate")
   async def translate(text: str, source: str, target: str):
       # Check cache first
       if text in translation_cache:
           return {"translated": translation_cache[text]}
       
       # Use T5 model
       input_text = f"translate {source} to {target}: {text}"
       # ... generate translation
       return {"translated": translated_text}
   ```

**Alternatives Considered**:
1. **Google Translate API** - Rejected: Requires API key, 500 char/request limit, online-only
2. **IndicTrans** - Rejected: Large model (700MB), slower inference
3. **Manual translation only** - Rejected: Too limited for demo variety

---

## 8. Data Storage Strategy

### Decision: JSON Files + Session-based State

**Rationale**:
- **Simplicity**: No database setup, version control friendly
- **Scope**: Symptom rules (50-100 entries), translation cache
- **Performance**: JSON loads in <10ms, sufficient for demo
- **Portability**: Works on any OS, easy for evaluators to test

**File Structure**:
```
data/
├── symptoms.json          # Symptom severity rules
├── translations.json      # Pre-computed English-Hindi phrases
└── emergency_keywords.json # Keywords triggering urgent warnings
```



**Alternatives Considered**:
1. **SQLite** - Rejected: Overkill for <1000 records, adds complexity
2. **PostgreSQL** - Rejected: Requires database server setup, not portable
3. **Hardcoded in Python** - Rejected: Harder to update, not data-driven

---

## 9. Testing Strategy

### Decision: Pytest for Unit Tests + Manual UI Testing

**Rationale**:
- **Unit Tests**: Core functions (model inference, API endpoints, data processing)
- **Coverage Target**: 60% minimum (constitution requirement)
- **Manual Testing**: UI flows, demo scenarios with real evaluators
- **Model Evaluation**: Separate scripts for accuracy, ROUGE-L, response time

**Test Structure**:
```
tests/
├── unit/
│   ├── test_model.py       # Model inference tests
│   ├── test_api.py         # FastAPI endpoint tests
│   └── test_utils.py       # Helper function tests
├── integration/
│   ├── test_chat_flow.py   # End-to-end chat scenario
│   └── test_translation.py # Translation pipeline
└── fixtures/
    ├── sample_queries.json # Test health questions
    └── mock_responses.json # Expected AI responses
```

**Key Test Cases**:
1. **Model Tests**:
   ```python
   def test_model_inference():
       query = "I have fever and cough"
       response = generate_health_advice(query)
       assert len(response) > 50  # Non-empty response
       assert "consult" in response.lower()  # Disclaimer present
   ```

2. **API Tests**:
   ```python
   def test_chat_endpoint(client):
       response = client.post("/chat", json={"message": "headache"})
       assert response.status_code == 200
       assert response.json()["response"]
   ```

3. **Evaluation Metrics**:
   ```python
   from rouge_score import rouge_scorer
   
   def test_model_accuracy():
       test_data = load_test_data()
       correct = 0
       for sample in test_data:
           prediction = model.generate(sample["input"])
           if prediction_matches(prediction, sample["expected"]):
               correct += 1
       accuracy = correct / len(test_data)
       assert accuracy >= 0.70  # 70% minimum
   ```

**Alternatives Considered**:
1. **E2E testing with Playwright/Cypress** - Optional: Can be added for Next.js frontend testing
2. **100% test coverage** - Rejected: Unrealistic for 8-week project, 60% balanced

---

## 10. Model Evaluation Metrics

### Decision: Accuracy + ROUGE-L + Response Time + User Task Completion

**Rationale**:
- **Accuracy**: Primary metric for health Q&A correctness
- **ROUGE-L**: Measures summarization quality for document feature
- **Response Time**: Critical for demo experience (<3s target)
- **User Task Completion**: Practical usability metric for evaluation

**Metrics Implementation**:
```python
# Accuracy calculation
def calculate_accuracy(test_data, model):
    correct = 0
    for sample in test_data:
        prediction = model.generate(sample["input"])
        # Semantic similarity or exact match
        if semantic_similarity(prediction, sample["expected"]) > 0.8:
            correct += 1
    return correct / len(test_data)

# ROUGE-L for summarization
from rouge_score import rouge_scorer
scorer = rouge_scorer.RougeScorer(['rougeL'], use_stemmer=True)

def evaluate_summarization(summaries, references):
    scores = [scorer.score(ref, summ)['rougeL'].fmeasure 
              for ref, summ in zip(references, summaries)]
    return sum(scores) / len(scores)

# Response time measurement
import time

def measure_response_time(query, model, tokenizer):
    start = time.time()
    inputs = tokenizer(query, return_tensors="pt")
    outputs = model.generate(**inputs)
    response = tokenizer.decode(outputs[0])
    end = time.time()
    return end - start  # Target: <3 seconds
```

**Target Metrics** (for project report):
- **Accuracy**: 70-75% on test set (acceptable for educational demo)
- **ROUGE-L**: ≥0.30 for summarization (0.60 ideal but not required)
- **Response Time**: <3 seconds on laptop CPU (90% of queries)
- **User Task Completion**: ≥95% for primary health query flow

**Alternatives Considered**:
1. **BLEU score** - Rejected: Better for translation, ROUGE better for summarization
2. **Perplexity** - Rejected: Model-centric, doesn't measure task success
3. **F1 score** - Rejected: Not applicable to generative tasks

---

## 11. Fallback Strategy

### Decision: Pre-trained HuggingFace Medical T5 Model

**Rationale**:
- **Time Risk**: If fine-tuning takes >5 hours or accuracy <60%, fallback needed
- **Available Models**: AventIQ-AI/t5-medical-chatbot, mrm8488/t5-base-finetuned-question-generation-ap
- **Demo Capability**: Pre-trained models demonstrate zero-shot learning
- **Academic Value**: Shows understanding of transfer learning vs fine-tuning trade-offs

**Fallback Implementation**:
```python
# Primary: Fine-tuned model
try:
    model = T5ForConditionalGeneration.from_pretrained("./health-t5-final")
    print("Using fine-tuned model")
except:
    # Fallback: Pre-trained model
    model = T5ForConditionalGeneration.from_pretrained("AventIQ-AI/t5-medical-chatbot")
    print("Using pre-trained fallback model")
```

**When to Use Fallback**:
1. Fine-tuning fails to converge (accuracy plateaus <60%)
2. Colab session repeatedly disconnects during training
3. Time constraint (1 week before demo, training incomplete)
4. Model overfits training data (eval loss increases)

**Alternatives Considered**:
1. **No fallback** - Rejected: High risk for demo failure
2. **GPT-2 medical models** - Rejected: Decoder-only, worse for multi-task
3. **Rule-based chatbot** - Rejected: Doesn't demonstrate ML/AI learning goals

---

## 12. Hindi Translation Approach

### Decision: T5 Fine-tuning + Cached Phrases Hybrid

**Rationale**:
- **T5 Capability**: Can learn translation with OPUS-100 dataset (1K health phrases)
- **Performance**: Cache 100-200 common translations for instant lookup (<10ms)
- **Offline**: No external API dependencies for core functionality
- **Demo Quality**: Pre-cached phrases ensure perfect translations for demo scenarios

**Implementation**:
1. **Training Data** (OPUS-100 English-Hindi subset):
   ```
   # Collect 1000 health-related sentence pairs
   "I have a headache" → "मुझे सिर में दर्द है"
   "Take medicine twice daily" → "दवा दिन में दो बार लें"
   ```

2. **Fine-tuning**:
   ```python
   # Add translation task to multi-task training
   translation_data = load_opus_100_health_subset()
   training_data = concatenate([qa_data, summarization_data, translation_data])
   
   # Input format: "translate English to Hindi: I have fever"
   # Output format: "मुझे बुखार है"
   ```

3. **Caching Strategy**:
   ```python
   # data/translations.json
   translation_cache = load_json("data/translations.json")
   
   def translate(text, source="en", target="hi"):
       cache_key = f"{source}:{target}:{text}"
       if cache_key in translation_cache:
           return translation_cache[cache_key]  # <10ms
       
       # Fallback to T5 model
       return model_translate(text, source, target)  # ~500ms
   ```

**Alternatives Considered**:
1. **Google Translate API** - Rejected: Online dependency, 500 char limit
2. **IndicTrans2** - Rejected: 700MB model, too large for laptop
3. **Manual translation only** - Rejected: Limited to pre-defined phrases

---

## 13. Demo Scenario Planning

### Decision: 5 Demonstration Scenarios Covering Core Capabilities

**Rationale**:
- **Evaluator Experience**: Each scenario demonstrates distinct AI/ML capability
- **Time-boxed**: 2 minutes per scenario = 10-minute demo total
- **Comprehensive**: Covers all priority 1 and 2 features
- **Repeatable**: Scripted scenarios ensure consistent demo quality

**Demo Scenarios**:

**Scenario 1: Basic Health Q&A (2 min)**
- Action: Type "I have fever and headache for 2 days"
- Expected: AI response with advice, recommendations, disclaimer
- Demonstrates: T5 text generation, medical knowledge

**Scenario 2: Emergency Symptom Detection (2 min)**
- Action: Select symptoms "Chest Pain" + "Breathing Difficulty"
- Expected: 🔴 URGENT warning with 102/108 emergency contacts
- Demonstrates: Rule-based logic + safety features

**Scenario 3: Hindi Translation (2 min)**
- Action: Toggle to Hindi, type "मुझे बुखार है"
- Expected: Hindi response with side-by-side English
- Demonstrates: Multi-language NLP, translation capability

**Scenario 4: Conversation Context (2 min)**
- Action: Ask "Should I take medicine?" after previous fever query
- Expected: AI references previous conversation context
- Demonstrates: Context maintenance, multi-turn dialogue

**Alternatives Considered**:
1. **Live user testing** - Rejected: Unpredictable, may fail during demo
2. **Pre-recorded video** - Rejected: Not interactive, less impressive
3. **Single long scenario** - Rejected: Doesn't showcase feature diversity

---

## Summary of Decisions

| Decision Area | Choice | Key Rationale |
|--------------|--------|---------------|
| **Model** | Flan-T5-Small (80M) | Laptop-runnable, 2-4hr training, multi-task ready |
| **Training Platform** | Google Colab Free (T4 GPU) | Zero cost, 2-4hr sufficient, 12hr sessions |
| **Training Data** | Kaggle Medical Q&A + MedQuAD | 47K+ pairs, proven for T5, free access |
| **Backend** | FastAPI | Async performance, auto docs, type safety |
| **Frontend** | Next.js + React | Modern stack, component reusability, resume value, TypeScript |
| **Storage** | JSON files | Simple, portable, no database setup |
| **Translation** | T5 + cached phrases | Offline-capable, <10ms for common phrases |
| **Testing** | Pytest (60% coverage) + manual | Balanced effort, unit tests for core functions |
| **Metrics** | Accuracy + ROUGE-L + response time | Comprehensive evaluation for report |
| **Fallback** | Pre-trained HuggingFace model | Risk mitigation for demo success |

---

## Open Questions (None)

All technical context items were successfully resolved during research phase. No NEEDS CLARIFICATION items remain. Proceeding to Phase 1: Design & Contracts.

---

## References

1. Hugging Face Transformers Documentation: https://huggingface.co/docs/transformers/
2. Flan-T5 Paper: "Scaling Instruction-Finetuned Language Models" (Chung et al., 2022)
3. FastAPI Documentation: https://fastapi.tiangolo.com/
4. Next.js Documentation: https://nextjs.org/docs
5. React Documentation: https://react.dev/
6. Material-UI: https://mui.com/ or Tailwind CSS: https://tailwindcss.com/
5. OPUS-100 Dataset: https://opus.nlpl.eu/opus-100.php
6. Kaggle Medical Q&A Dataset: https://www.kaggle.com/datasets/medical-question-answer-datasets
7. MedQuAD Dataset: https://github.com/abachaa/MedQuAD
8. PyTorch Quantization: https://pytorch.org/docs/stable/quantization.html
9. Google Colab Guide: https://colab.research.google.com/notebooks/intro.ipynb
10. ROUGE Score Library: https://github.com/google-research/google-research/tree/master/rouge
11. TypeScript Documentation: https://www.typescriptlang.org/docs/
12. Axios HTTP Client: https://axios-http.com/docs/intro
