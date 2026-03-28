# Implementation Plan: HealthBuddy AI - Educational Healthcare Assistant

**Branch**: `001-healthbuddy-ai` | **Date**: 2025-11-21 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-healthbuddy-ai/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

HealthBuddy AI is a college project demonstrating T5 transformer model capabilities for healthcare assistance. The system provides AI-powered health Q&A, symptom severity checking, general-purpose document summarization, and bilingual support (English-Hindi). Primary technical approach: Fine-tune Flan-T5-Small (80M parameters) on medical Q&A datasets using Google Colab free tier (T4 GPU), serve via FastAPI backend with model loaded once at startup, and deliver through Next.js frontend with React components and modern UI design.

## Technical Context

**Language/Version**: Python 3.10+  
**Primary Dependencies**: 
- ML/AI: Hugging Face Transformers 4.35+, PyTorch 2.0+, google/flan-t5-small model (Flan-T5-Small, 80M parameters)
- Backend: FastAPI (latest stable), Uvicorn ASGI server
- Frontend: Next.js 14+, React 18+, Material-UI or Tailwind CSS, Axios for API calls
- Training: Google Colab free tier with T4 GPU (primary); TPU v5e-1 (alternative if T4 unavailable)
- Data: Kaggle "Comprehensive Medical Q&A Dataset", MedQuAD, HealthSearchQA
- Optimization: Dynamic quantization (optional, 300MB → 80MB)

**Storage**: JSON files for government schemes data, session-based conversation history (no persistent database)

**Testing**: pytest for unit tests (60% minimum coverage), manual UI testing, model evaluation metrics (accuracy, ROUGE-L, response time)

**Security Note**: Basic input validation implemented (file size, format checks); advanced security features (XSS protection, CSRF tokens, rate limiting) deferred to post-MVP enhancements due to educational project scope

**Target Platform**: macOS/Windows/Linux (cross-platform), CPU inference on student laptops (Intel i5/Ryzen 5, 8GB RAM minimum), offline-capable after initial setup

**Project Type**: Web application (backend + frontend)

**Performance Goals**: 
- Model inference: <3 seconds per query on laptop CPU (single-user)
- API response time: <2 seconds for health queries (single-user)
- Model loading at startup: <10 seconds (one-time cost)
- Training completion: 2-4 hours on Colab (3-5 epochs, 5K-10K examples)
- Support 5-10 concurrent users during demo (laptop-first constraint; 50+ users requires cloud deployment)

**Constraints**: 
- Model size: Base Flan-T5-Small is ~300MB; target ≤100MB after dynamic quantization (achievable ~80MB quantized)
- Memory usage: <2GB RAM during inference
- Offline-first: No cloud API dependencies
- Zero budget: All tools and datasets must be free
- Educational context: Code must be readable with learning-focused documentation
- Healthcare safety: Prominent disclaimers, never suggest self-medication

**Accessibility Note**: Basic responsive design for mobile/tablet/desktop; advanced accessibility features (WCAG compliance, screen reader support, keyboard navigation) deferred to future iterations

**Scale/Scope**: 
- Single-user focused, session-based (no user accounts)
- 5-10 government health schemes
- 50+ symptom combinations
- 500-1000 medical Q&A training examples minimum
- 5 demonstration scenarios for college evaluation
- 8-week development timeline (Weeks 1-2: setup/data, 3-4: training, 5-6: app dev, 7-8: testing/docs)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Code Quality & Simplicity ✅ PASS
- Modular architecture planned: `src/model/`, `src/api/`, `src/ui/`, `src/utils/`, `tests/`
- PEP 8 compliance with black and flake8 enforceable
- Type hints required for all functions
- 60% minimum test coverage for core functions
- Comprehensive README.md with setup and quick-start

### Principle II: AI/ML Learning Goals ✅ PASS (NON-NEGOTIABLE)
- T5 transformer architecture demonstration required
- Fine-tuning implementation with documented hyperparameters
- Multi-task learning: Q&A, symptom-to-advice, summarization (3 tasks minimum)
- ML evaluation pipeline with metrics saved to `results/metrics.json`
- Documentation of ML pipeline in `docs/ml-pipeline.md`

### Principle III: Realistic Performance (Laptop-First) ✅ PASS
- Target: <3 seconds inference on i5/Ryzen 5, 8GB RAM ✅
- Model size: 80MB (T5-Small) with optional quantization to meet <100MB ✅
- Memory usage: <2GB RAM during inference ✅
- Fully offline operation after setup ✅
- Zero cloud costs ✅

### Principle IV: Demo-Friendly User Experience ✅ PASS
- Next.js UI with React components for professional demo presentation ✅
- On-screen instructions for each feature ✅
- Natural language AI responses ✅
- Prominent medical disclaimers on every screen ✅
- 5-10 minute demo flow designed ✅
- Bilingual support (English + Hindi) ✅

### Principle V: Data Ethics & Privacy ✅ PASS
- Public datasets only: MedQuAD, HealthSearchQA, Kaggle Comprehensive Medical Q&A ✅
- Educational disclaimer displayed on app launch ✅
- Anonymous synthetic test data for demos ✅
- No user data collection/storage beyond session demo ✅
- Data sources documentation in `docs/data-sources.md` ✅

### Principle VI: Healthcare Context & Safety ✅ PASS (NON-NEGOTIABLE)
- Focus on Indian healthcare schemes (Ayushman Bharat) ✅
- Medical disclaimer on EVERY screen ✅ (enforced via TASK-095 manual verification)
- Emergency helpline numbers (102, 108) in UI footer ✅
- Never suggest self-medication or diagnosis ✅
- Ethical considerations section in project report ✅

### Principle VII: Development Best Practices ✅ PASS
- Git with conventional commits ✅
- Feature branches: `feature/model-training`, `feature/chatbot-ui`, etc. ✅
- Weekly progress logs in `docs/progress/week-N.md` ✅
- Simple solutions prioritized over complex architectures ✅
- Working demo prioritized over production-grade code ✅

### Principle VIII: Documentation Requirements ✅ PASS (NON-NEGOTIABLE)
- README.md with installation and quick-start ✅
- Project report covering methodology, architecture, results, challenges ✅
- Inline code comments explaining AI concepts ✅
- Demo script in `docs/demo-script.md` ✅
- Screenshots/videos for report and presentation ✅

### Principle IX: Project Timeline & Milestones ✅ PASS
- Week 1-2: Environment setup, dataset collection, initial training ✅
- Week 3-4: Core features (Q&A, symptom checker), model evaluation ✅
- Week 5-6: UI development, API-UI integration, testing ✅
- Week 7-8: Testing, documentation, presentation prep ✅

### Technical Constraints ✅ PASS
- Student laptop targets (no GPU required, CPU inference) ✅
- Python 3.9+ with virtual environment ✅
- T5-small model (<2GB RAM usage) ✅
- Offline-first design ✅
- Tech stack: Hugging Face Transformers, FastAPI, Next.js, React, pytest ✅

### Academic Standards ✅ PASS
- Learning documentation in `docs/learnings.md` ✅
- Challenges & Solutions section in report ✅
- Citations for datasets, papers, external code ✅
- Bias discussion in report ✅
- System limitations documented ✅

### Development Workflow ✅ PASS
- Git repository with `.gitignore` ✅
- Feature branches, meaningful commits ✅
- Tests before merging ✅
- Manual UI validation before demo ✅
- Medical disclaimer visibility check ✅

**GATE STATUS**: ✅ ALL CHECKS PASSED - Proceeding to Phase 0 Research

**Violations Requiring Justification**: NONE

**Constitution Alignment Summary**: 
This implementation plan fully complies with all constitutional principles. The technology choices (Flan-T5-Small, Next.js with React, FastAPI) align with modern web development standards and laptop-first constraints. The multi-task learning approach satisfies AI/ML learning goals. Healthcare safety measures (disclaimers on EVERY screen per Principle VI, emergency contacts) are embedded in requirements and validated via TASK-095. The 8-week timeline with clear milestones matches project governance expectations. Post-analysis refinements (v1.1.0) ensure 100% requirement coverage and eliminate ambiguities.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
# Web application structure (backend + frontend)

src/
├── model/                    # T5 model loading, fine-tuning, inference
│   ├── __init__.py
│   ├── loader.py            # Model loading & caching
│   ├── inference.py         # Text generation, summarization
│   ├── training.py          # Fine-tuning scripts (Colab)
│   └── evaluation.py        # Accuracy, ROUGE, metrics
├── api/                     # FastAPI backend services
│   ├── __init__.py
│   ├── main.py             # FastAPI app & startup
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── chat.py         # Health Q&A endpoints
│   │   ├── symptoms.py     # Symptom severity checking
│   │   ├── documents.py    # Document summarization
│   │   └── translation.py  # English-Hindi translation
│   ├── models/             # Pydantic request/response models
│   │   ├── __init__.py
│   │   ├── chat.py
│   │   └── symptoms.py
│   └── services/           # Business logic
│       ├── __init__.py
│       ├── health_service.py
│       ├── symptom_checker.py
│       └── translator.py
├── ui/                      # Next.js frontend (separate directory)
│   # Note: Next.js app in /frontend directory at project root
│   # See frontend/ structure below
frontend/                    # Next.js application
├── src/
│   ├── app/                 # Next.js 14 App Router
│   │   ├── page.tsx         # Home page with chat interface
│   │   ├── layout.tsx       # Root layout with disclaimer
│   │   ├── symptoms/
│   │   │   └── page.tsx     # Symptom checker page
│   │   └── documents/
│   │       └── page.tsx     # Document upload page
│   │   ├── ChatInterface.tsx    # Chat component
│   │   ├── SymptomChecker.tsx   # Symptom selector
│   │   ├── FileUploader.tsx     # Document upload
│   │   ├── LanguageToggle.tsx   # EN/HI toggle
│   │   └── Disclaimer.tsx       # Medical warning
│   ├── lib/
│   │   ├── api.ts               # Axios API client
│   │   └── types.ts             # TypeScript types
│   └── styles/
│       └── globals.css          # Tailwind/MUI styles
├── public/
│   └── assets/                  # Images, icons
├── package.json
├── tsconfig.json
├── next.config.js
└── tailwind.config.js
└── utils/                   # Shared helper functions
    ├── __init__.py
    ├── data_loader.py      # Load JSON files
    ├── validators.py       # Input validation
    └── formatters.py       # Response formatting

tests/
├── __init__.py
├── conftest.py             # Pytest fixtures
├── unit/
│   ├── __init__.py
│   ├── test_model.py       # Model inference tests
│   ├── test_api.py         # FastAPI endpoint tests
│   └── test_utils.py       # Helper function tests
├── integration/
│   ├── __init__.py
│   ├── test_chat_flow.py   # End-to-end chat scenario
│   └── test_translation.py # Translation pipeline
└── fixtures/
    ├── sample_queries.json # Test health questions
    └── mock_responses.json # Expected AI responses

data/
├── symptoms.json           # Symptom severity rules
├── translations.json       # English-Hindi phrase cache
└── emergency_keywords.json # Emergency detection keywords

model/
├── flan-t5-small/          # Base pre-trained model (downloaded)
│   ├── config.json
│   ├── pytorch_model.bin
│   └── tokenizer.json
└── health-t5-final/        # Fine-tuned model (after training)
    ├── config.json
    ├── pytorch_model.bin
    └── tokenizer.json

docs/
├── ml-pipeline.md          # Training & evaluation process
├── learnings.md            # ML concepts learned
├── demo-script.md          # Presentation flow
├── project-report.md       # Academic report
└── progress/
    ├── week-1.md
    ├── week-2.md
    └── ...

notebooks/
└── training.ipynb          # Google Colab training notebook

.specify/                   # Spec-kit framework files
├── memory/
│   └── constitution.md
├── templates/
└── scripts/

specs/001-healthbuddy-ai/   # This feature's documentation
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── api.yaml
    └── README.md

results/                    # Generated evaluation results
└── metrics.json           # Accuracy, ROUGE, response times
```

**Structure Decision**: **Web application (Option 2)** selected because the project requires:
1. **Backend (FastAPI)**: RESTful API for model inference, symptom checking, scheme info
2. **Frontend (Next.js + React)**: Interactive chat UI with server-side rendering, symptom selector, file uploader, responsive design
3. **Clear Separation**: Backend can be tested independently, frontend calls backend via HTTP
4. **Scalability**: Can easily swap frontend (React) or add mobile app later without touching model/API code

The structure follows **modular architecture** (Constitution Principle I) with clear boundaries:
- `src/model/`: Pure ML/AI logic (transformers, PyTorch)
- `src/api/`: Backend services (FastAPI, business logic)
- `frontend/`: Next.js application (React components, pages, API client)
- `src/utils/`: Shared utilities (data loading, validation)
- `tests/`: Comprehensive test coverage (unit + integration)
- `data/`: Static reference files (JSON, no database)
- `docs/`: Learning documentation (required by Constitution Principle VIII)

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**No violations identified.** All design decisions comply with constitutional principles.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |

---

## Post-Phase 1 Constitution Re-Evaluation

**Date**: 2025-11-21  
**Status**: ✅ ALL CHECKS PASSED (Re-confirmed)

### Design Changes Impact Assessment

After completing Phase 1 (Research, Data Model, API Contracts, Quickstart):

1. **Code Quality & Simplicity** ✅
   - Modular structure confirmed: `src/model/`, `src/api/`, `src/ui/`, `src/utils/`
   - Clear separation of concerns maintained
   - No over-engineering detected

2. **AI/ML Learning Goals** ✅
   - Multi-task learning confirmed: Q&A, summarization, translation (3 tasks)
   - Evaluation pipeline designed: accuracy, ROUGE-L, response time metrics
   - Documentation structure established: `docs/ml-pipeline.md`, `docs/learnings.md`

3. **Realistic Performance** ✅
   - Model size: 300MB (T5-Small), optional quantization to 80MB
   - Target inference time: <3s on laptop CPU
   - Memory usage: <2GB RAM confirmed feasible

4. **Demo-Friendly UX** ✅
   - Next.js UI designed with 5 demonstration scenarios and React component architecture
   - Medical disclaimers embedded in all API responses
   - Emergency contacts (102/108) in UI design

5. **Data Ethics & Privacy** ✅
   - Session-based storage (no persistent user data)
   - Medical documents processed and discarded immediately
   - All datasets public (Kaggle, MedQuAD, OPUS-100)

6. **Healthcare Safety** ✅
   - Emergency keyword detection in symptom checker
   - Never prescribe dosages (API contract validation)
   - Disclaimer required on every response (enforced in data model)

7. **Development Best Practices** ✅
   - Feature branch: `001-healthbuddy-ai` confirmed
   - Test structure defined: unit tests + integration tests
   - pytest coverage target: 60% minimum

8. **Documentation Requirements** ✅
   - Quickstart guide completed
   - API contracts (OpenAPI 3.0.3) generated
   - Data model documented
   - Research findings consolidated

9. **Project Timeline** ✅
   - Phase 0 (Research): Completed
   - Phase 1 (Design): Completed
   - Phase 2 (Tasks): Next step (separate command: `/speckit.tasks`)

**GATE STATUS**: ✅ APPROVED FOR PHASE 2 (Implementation Planning)

**Recommendation**: Proceed to `/speckit.tasks` command to break down implementation into detailed technical tasks.

---

## Implementation Readiness Checklist

- [x] Technical Context fully documented
- [x] Constitution compliance verified (all principles satisfied)
- [x] Research completed (no NEEDS CLARIFICATION items)
- [x] Data model defined (11 entities with validation rules)
- [x] API contracts specified (OpenAPI 3.0.3, 10 endpoints)
- [x] Quickstart guide written (30-45 min setup time)
- [x] Project structure designed (modular, test-ready)
- [x] Agent context updated (Copilot instructions)
- [x] Tasks breakdown (Phase 2 complete - 112 tasks)
- [x] Analysis completed (50 findings addressed)
- [ ] Implementation (Phase 3+, development work)

**Analysis Summary** (2025-11-21):
- ✅ 3 CRITICAL issues resolved (fallback model task added, concurrent users clarified, disclaimer enforcement validated)
- ✅ 12 HIGH priority issues resolved (edge case coverage expanded, underspecified requirements clarified, inconsistencies fixed)
- ✅ 23 MEDIUM issues resolved (terminology standardized, duplications consolidated, ambiguities clarified)
- ✅ 12 LOW issues resolved (minor clarifications, version consistency, documentation updates)
- **New Requirements**: FR-029 (offensive input), FR-030 (uncertainty handling), FR-031 (unknown schemes), FR-032 (code-switching)
- **New Tasks**: TASK-038a (fallback model), TASK-089a (load testing)
- **Updated Task Count**: 112 tasks (was 110)

**Next Step**: Proceed directly to implementation with confidence - all blocking issues resolved.

---

## Frontend Technology Stack

### Selected: Next.js 14 + React 18 + TypeScript

**Architecture**: Modern full-stack framework with server-side rendering

**Key Dependencies**:
```json
{
  "dependencies": {
    "next": "14.0.4",
    "react": "18.2.0", 
    "react-dom": "18.2.0",
    "axios": "^1.6.2",
    "typescript": "^5.3.3"
  }
}
```

**Why Next.js over Alternatives**:

| Aspect | Next.js | Streamlit (Alternative) | Reasoning |
|--------|---------|------------------------|-----------|
| **Resume Value** | ⭐⭐⭐⭐⭐ High | ⭐⭐ Low | React/Next.js skills highly sought in job market |
| **Customization** | ⭐⭐⭐⭐⭐ Full control | ⭐⭐ Limited | Complete UI control, any design possible |
| **Learning** | ⭐⭐⭐⭐⭐ Industry standard | ⭐⭐⭐ Python-only | Learn modern web dev (React, TypeScript, CSS) |
| **Performance** | ⭐⭐⭐⭐⭐ SSR, optimized | ⭐⭐⭐ Python overhead | Server-side rendering, fast load times |
| **Scalability** | ⭐⭐⭐⭐⭐ Production-ready | ⭐⭐ Demo-focused | Can grow into real product |
| **Deployment** | ⭐⭐⭐⭐⭐ Vercel (free) | ⭐⭐⭐ Streamlit Cloud | Professional hosting options |
| **Development Speed** | ⭐⭐⭐⭐ Fast with templates | ⭐⭐⭐⭐⭐ Very fast | Slightly more setup, but worth investment |

**Project Structure**:
```
frontend/
├── src/
│   ├── app/                     # Next.js App Router (pages)
│   │   ├── page.tsx             # Home page with chat
│   │   ├── layout.tsx           # Root layout
│   │   ├── symptoms/page.tsx    # Symptom checker
│   │   ├── schemes/page.tsx     # Government schemes
│   │   └── documents/page.tsx   # Document upload
│   ├── components/              # React components
│   │   ├── ChatInterface.tsx
│   │   ├── SymptomChecker.tsx
│   │   ├── SchemeCard.tsx
│   │   ├── FileUploader.tsx
│   │   ├── LanguageToggle.tsx
│   │   └── Disclaimer.tsx
│   └── lib/                     # Utilities
│       ├── api.ts               # Axios API client
│       └── types.ts             # TypeScript interfaces
├── public/                      # Static assets
├── package.json
├── tsconfig.json
├── next.config.js
└── tailwind.config.js
```

**API Integration Pattern**:
```typescript
// lib/api.ts - Centralized API client
import axios from 'axios'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export const healthApi = {
  chat: async (message: string, language: 'en' | 'hi') => {
    const response = await axios.post(`${API_BASE}/chat`, { message, language })
    return response.data
  },
  
  checkSymptoms: async (symptoms: string[]) => {
    const response = await axios.post(`${API_BASE}/symptoms/check`, { symptoms })
    return response.data
  },
  
  summarizeDocument: async (fileContent: string, fileName: string) => {
    const response = await axios.post(`${API_BASE}/documents/summarize`, { file_content: fileContent, file_name: fileName })
    return response.data
  }
}
```

**Styling Approach**: Tailwind CSS (utility-first, rapid development)

**State Management**: React hooks (useState, useContext) - no Redux needed for MVP

**Development Workflow**:
1. Backend (Terminal 1): `cd src/api && uvicorn main:app --reload`
2. Frontend (Terminal 2): `cd frontend && npm run dev`
3. Backend runs on `http://localhost:8000`
4. Frontend runs on `http://localhost:3000`
5. Frontend makes API calls to backend via Axios

**Build & Deployment**:
```bash
# Development
npm run dev

# Production build
npm run build
npm start

# Deploy to Vercel (free)
vercel --prod
```

---

## Artifacts Generated

| Artifact | Location | Purpose |
|----------|----------|---------|
| Implementation Plan | `specs/001-healthbuddy-ai/plan.md` | This document |
| Research Documentation | `specs/001-healthbuddy-ai/research.md` | Technology decisions & best practices |
| Data Model | `specs/001-healthbuddy-ai/data-model.md` | Entity definitions & relationships |
| API Contracts | `specs/001-healthbuddy-ai/contracts/api.yaml` | OpenAPI 3.0.3 specification |
| Quickstart Guide | `specs/001-healthbuddy-ai/quickstart.md` | Developer setup instructions |
| Agent Context | `.github/agents/copilot-instructions.md` | Copilot coding guidance |

**Total Pages**: ~80 pages of comprehensive technical documentation

---

## Branch Information

**Branch Name**: `001-healthbuddy-ai`  
**Base Branch**: `main`  
**Status**: Design phase complete, ready for implementation planning

**Git Commands**:
```bash
# View current branch
git branch --show-current

# View all plan artifacts
ls -lh specs/001-healthbuddy-ai/

# Check changes
git status
```

---

**Document Version**: 1.1.0  
**Last Updated**: 2025-11-21 (Revised post-analysis)  
**Plan Status**: ✅ COMPLETE (Phase 0-1) + Analysis refinements applied  
**Next Step**: Proceed to implementation with updated specifications
