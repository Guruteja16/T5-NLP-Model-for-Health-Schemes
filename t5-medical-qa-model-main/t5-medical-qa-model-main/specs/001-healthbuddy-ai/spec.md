# Feature Specification: HealthBuddy AI - Educational Healthcare Assistant

**Feature Branch**: `001-healthbuddy-ai`  
**Created**: 21 November 2025  
**Status**: Draft  
**Input**: User description: "Build HealthBuddy AI - a college project demonstrating Flan-T5-Small transformer model for healthcare assistance. This is an educational project to showcase AI/ML skills."

## Clarifications

### Session 2025-11-21

- Q: Which dataset source should be used for medical Q&A training data? → A: Kaggle "Comprehensive Medical Q&A Dataset" - free, has example notebooks, proven for T5
- Q: What computing platform should be used for model training given resource constraints? → A: Google Colab free tier (T4 GPU) - sufficient for T5-Small, 12-hour sessions adequate
- Q: Which model size balances training feasibility with laptop demo performance? → A: Flan-T5-Small (80M parameters) - runs on laptop CPU, trains in 2-4 hours
- Q: What is the realistic training timeline for fine-tuning completion? → A: 2-4 hours on Colab for 3-5 epochs with 5K-10K examples
- Q: What backup strategy if fine-tuning fails or time runs out? → A: Use pre-trained HuggingFace model (e.g., AventIQ-AI/t5-medical-chatbot) as fallback
- Q: What accuracy target is realistic for college project evaluation? → A: 70-75% accuracy acceptable for educational demo; focus on working implementation over perfect metrics
- Q: Which UI framework should be used for demo presentation? → A: Next.js with React - modern stack, component reusability, better for resume, production-ready architecture
- Q: Should multi-language support include multiple Indian languages or focus on English-Hindi? → A: English-Hindi only (2 languages) - more feasible for 2-3 week timeline
- Q: What are the best demo scenarios to showcase during evaluation? → A: (1) Basic health Q&A, (2) Emergency symptom detection, (3) Hindi translation, (4) Conversation context
- Q: What evaluation metrics should be included in project report? → A: Accuracy, ROUGE-L for summarization, response time, user task completion rate

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Basic Health Q&A Chatbot (Priority: P1)

A college student experiencing fever and headache wants quick health guidance before deciding whether to visit a doctor. They open HealthBuddy AI, type their symptoms, and receive AI-generated advice with clear disclaimers about consulting healthcare professionals.

**Why this priority**: This is the core functionality demonstrating T5 model capabilities. Without this, the project has no foundation. It delivers immediate value by providing health information while maintaining educational integrity.

**Independent Test**: Can be fully tested by launching the application, typing a health query like "I have fever and headache for 2 days", and verifying the AI responds with relevant advice, recommendations, and appropriate medical disclaimers. Delivers standalone value as a basic health information assistant.

**Acceptance Scenarios**:

1. **Given** user opens the application, **When** user types "I have fever and headache for 2 days", **Then** system displays AI response with symptom interpretation, recommendations (rest, hydration, medication suggestions), warning signs to watch for, and disclaimer about consulting healthcare professionals
2. **Given** user has received initial health advice, **When** user asks follow-up question "What about cough medicine?", **Then** system maintains conversation context and provides relevant answer addressing cough medicine in relation to previous symptoms
3. **Given** user is in active conversation, **When** user views the interface, **Then** system displays complete conversation history in chronological order with clear distinction between user messages and AI responses
4. **Given** user types general health query, **When** AI generates response, **Then** response includes disclaimer text: "⚠️ This is AI advice, not a diagnosis - always consult healthcare professionals" and "🎓 Educational Project - Not for Real Medical Use"

---

### User Story 2 - Symptom Severity Checker (Priority: P2)

A student experiencing multiple symptoms wants to understand whether they need immediate medical attention or can manage with home care. They select symptoms from a list and receive severity-based recommendations.

**Why this priority**: Adds critical safety dimension by helping users identify emergencies. Combines rule-based logic with ML capabilities. Important for educational demonstration but can be built after basic chatbot (P1) is functional.

**Independent Test**: Can be fully tested by selecting symptoms like "Chest pain" and "Breathing difficulty" from dropdown menus and verifying the system categorizes as URGENT with emergency contact instructions (102/108). Delivers standalone value as a symptom triage tool.

**Acceptance Scenarios**:

1. **Given** user selects mild symptoms (common cold indicators), **When** system analyzes severity, **Then** system displays 🟢 MILD classification with message: "Common cold symptoms. Home remedies + rest." and lists relevant home remedies
2. **Given** user selects moderate symptoms (flu indicators), **When** system analyzes severity, **Then** system displays 🟡 MODERATE classification with message: "Possible flu. Monitor for 2 days. See doctor if worsens." and provides monitoring guidelines
3. **Given** user selects critical symptoms (chest pain + breathing difficulty), **When** system analyzes severity, **Then** system displays 🔴 URGENT classification with message: "Chest pain + breathing difficulty = Possible emergency! Call 102/108 immediately!" and prominently shows emergency contact numbers
4. **Given** user views severity results, **When** system provides recommendations, **Then** each severity level includes appropriate next steps: home remedies for mild, monitoring guidelines for moderate, emergency action for urgent

---

### User Story 3 - Document Summarization (Priority: P3)

A student receives a document with complex terminology and wants a simple summary highlighting key findings and action items. They upload the document text file and receive an AI-generated summary with extracted key information and important recommendations.

**Why this priority**: Bonus feature demonstrating T5's summarization capability. Enhances project portfolio value but is not essential for core functionality. Should be implemented after P1 and P2 are stable.

**Independent Test**: Can be fully tested by uploading a text file containing document content and verifying the system extracts key points and highlights important information and recommendations. Delivers standalone value as a general-purpose document summarizer.

**Acceptance Scenarios**:

1. **Given** user uploads text file containing document content, **When** system processes document, **Then** system extracts and displays key findings and important information from the document
2. **Given** uploaded document contains structured information, **When** system summarizes content, **Then** system highlights important sections with relevant details
3. **Given** uploaded document includes recommendations or action items, **When** system processes document, **Then** system extracts and displays these items clearly
4. **Given** user uploads unsupported file format or corrupted file, **When** system attempts to process, **Then** system displays error message: "Unable to process file. Please upload .txt format documents only"

---

### User Story 4 - Multi-language Support (English-Hindi) (Priority: P3)

A student more comfortable with Hindi wants to use the health assistant in their preferred language. They toggle to Hindi interface, type their query in Hindi, and receive responses in Hindi while the system processes internally in English.

**Why this priority**: Demonstrates T5's translation capability and makes project more inclusive. Valuable for portfolio but not core to functionality. Should be implemented last after all other features work reliably.

**Independent Test**: Can be fully tested by clicking language toggle button, typing Hindi query "मुझे बुखार है" (I have fever), and verifying the system responds in Hindi with health advice. Displays both languages side-by-side for demo clarity. Delivers standalone value as a bilingual health assistant.

**Acceptance Scenarios**:

1. **Given** user views application interface, **When** user clicks language toggle button, **Then** interface switches between English and Hindi labels/buttons
2. **Given** Hindi mode is active, **When** user types Hindi query "मुझे बुखार है" (I have fever), **Then** system translates to English internally, processes health query, generates response, translates back to Hindi, and displays Hindi response
3. **Given** user is in Hindi mode, **When** system displays responses, **Then** interface shows both English and Hindi text side-by-side for demo clarity and educational transparency
4. **Given** user switches language mid-conversation, **When** toggle is activated, **Then** all previous messages in conversation history are displayed in newly selected language while maintaining conversation context

---

### Edge Cases

- What happens if Kaggle dataset download fails or is unavailable during setup? System should provide alternative instructions to manually download CSV file or switch to HuggingFace datasets library as backup source (implemented in TASK-016)
- How does system handle Colab session timeout during training (12-hour limit)? Training script should implement checkpoint saving every epoch to resume from last checkpoint if session disconnects
- What happens if model training accuracy plateaus below 70% target? System should adjust hyperparameters (learning rate, batch size) or increase training data size from 5K to 10K examples before considering pre-trained fallback (implemented in TASK-036)
- What happens when user asks non-health-related questions (e.g., "What's the weather?")? System should politely redirect: "I'm HealthBuddy, specialized in health-related questions. Please ask about symptoms, health schemes, or medical information."
- How does system handle medical emergencies where user needs immediate help? Any critical symptoms (chest pain, severe bleeding, loss of consciousness mentions) should trigger prominent emergency warning: "🚨 MEDICAL EMERGENCY - Call 102/108 immediately. Do not rely on AI advice."
- What happens when user uploads extremely large text file (>10MB) for summarization? System should validate file size before processing and display error: "File too large. Please upload files under 5MB."
- How does system respond when user asks for specific medication dosages for their condition? System should never prescribe specific dosages, instead display: "I cannot recommend medication dosages. Please consult a doctor or pharmacist for personalized prescription."
- What happens when AI model fails to generate response or API times out? System should display graceful error message: "I'm having trouble processing right now. Please try again in a moment."
- How does system handle offensive or inappropriate user inputs? System should detect inappropriate content and respond: "Please keep conversations appropriate and health-related." (FR-029 - optional for MVP)
- What happens when user describes symptoms that could indicate multiple conditions? System should acknowledge uncertainty: "Your symptoms could indicate several conditions. I recommend consulting a doctor for accurate diagnosis." (FR-030)
- How does system maintain conversation context across multiple follow-up questions? System must retain message history within session and reference previous exchanges when generating responses.
- How does system handle Hindi input with mixed English words (code-switching)? System should recognize mixed-language input and process accordingly, maintaining natural language understanding. (FR-032 - best-effort support)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST accept text-based health queries from users through chat interface and generate AI-powered responses using T5 transformer model
- **FR-002**: System MUST display conversation history showing all user messages and AI responses in chronological order within the current session
- **FR-003**: System MUST maintain conversation context to handle follow-up questions that reference previous exchanges in the conversation
- **FR-004**: System MUST include medical disclaimers on all health advice responses: "⚠️ This is AI advice, not a diagnosis - always consult healthcare professionals" and "🎓 Educational Project - Not for Real Medical Use" (general disclaimer for all responses; see FR-018 for emergency-specific warnings)
- **FR-008**: System MUST provide symptom checker interface with selectable symptoms from predefined list (fever, cough, chest pain, headache, breathing difficulty, nausea, etc.)
- **FR-009**: System MUST categorize symptom combinations into three severity levels: 🟢 MILD (home care), 🟡 MODERATE (monitor and consult if worsens), 🔴 URGENT (immediate medical attention)
- **FR-010**: System MUST display emergency contact numbers (102/108) prominently when URGENT severity is detected
- **FR-011**: System MUST provide relevant home remedies and care instructions for MILD and MODERATE severity classifications
- **FR-012**: System MUST accept text file uploads (.txt format) containing document content for general-purpose document summarization (not limited to medical documents)
- **FR-013**: System MUST extract and highlight key findings from uploaded documents: important information, structured data, and recommendations (applicable to any document type)
- **FR-014**: System MUST support bilingual functionality (English-Hindi only, 2 languages for feasibility within timeline) including: (a) language toggle for interface labels/buttons/AI responses, (b) translation of Hindi inputs to English for processing and back to Hindi for output, (c) optional bilingual display mode showing both languages (vertical stack: English above Hindi). Implementation details in FR-015 and FR-016 are part of this unified bilingual feature.
- **FR-015**: [Implementation detail of FR-014] System MUST translate Hindi user inputs to English for internal processing, then translate English responses back to Hindi when Hindi mode is active
- **FR-016**: [Implementation detail of FR-014] System MUST display both English and Hindi text in bilingual mode for educational demonstration purposes (displayed as vertical stack: English above Hindi, mobile-friendly layout)
- **FR-027**: System MUST use Next.js with React framework for UI implementation providing modern component-based architecture, server-side rendering capabilities, API routes integration, and professional UI (defined as: modern responsive layout, consistent color scheme, no broken styles, intuitive navigation, mobile-friendly design) with Material-UI or Tailwind CSS for college project demo presentation
- **FR-028**: System MUST prepare 4 demonstration scenarios for evaluator presentation: (1) Basic health Q&A, (2) Emergency symptom detection, (3) Hindi translation, (4) Conversation context; each scenario demonstrates distinct AI/ML capability
- **FR-017**: System MUST refuse to provide specific medication dosages or act as substitute for professional medical diagnosis, redirecting users to consult healthcare professionals. System SHALL detect dosage-related queries (keywords: "how much", "dosage", "mg", "ml", "tablets", "prescription") and respond: "I cannot recommend medication dosages. Please consult a doctor or pharmacist for personalized prescription."
- **FR-018**: System MUST detect critical emergency keywords (chest pain, severe bleeding, loss of consciousness, suicide mentions) and display emergency warning to call 102/108 immediately (in addition to standard FR-004 disclaimers)
- **FR-019**: System MUST validate uploaded file format (.txt only) and file size (under 5MB) before processing document summarization. System SHALL reject files >5MB with error: "File too large (max 5MB)", reject non-.txt files with error: "Invalid format (only .txt supported)", and prevent processing before validation completes
- **FR-020**: System MUST handle non-health queries by politely redirecting users to ask health-related questions. System SHALL detect off-topic queries (non-health keywords like "weather", "sports", "politics") and respond: "I'm HealthBuddy, specialized in health-related questions. Please ask about symptoms or medical information."
- **FR-022**: System MUST load T5 model once at application startup rather than per request to optimize performance
- **FR-023**: System MUST display user-friendly error messages for all failure scenarios: model fails to generate response (500: "I'm having trouble processing right now. Please try again."), file upload fails (400: "Unable to upload file. Please check file size and format."), API timeout (504: "Request timed out. Please try again."), empty input (400: "Message cannot be empty"), invalid JSON (400: "Invalid request format"), and network errors (503: "Service temporarily unavailable")
- **FR-024**: System MUST use Flan-T5-Small model (80M parameters) fine-tuned on Kaggle "Comprehensive Medical Q&A Dataset" for health queries, symptom-advice pairs for severity checking, and Hindi-English translation pairs for bilingual support; training conducted on Google Colab free tier (T4 GPU) for 2-4 hours (estimated for 5K examples, 3 epochs; adjust epochs if time exceeds 4 hours) with 3-5 epochs over 5K-10K examples
- **FR-026**: System MUST fall back to pre-trained HuggingFace medical T5 model (e.g., AventIQ-AI/t5-medical-chatbot or kevinpro/Medical-ChatBot-Flan-T5-base) if fine-tuning cannot be completed within project timeline, ensuring functional demo capability. Fallback model SHALL be downloaded and tested during Week 4 to verify compatibility before final demo preparation
- **FR-025**: System MUST persist conversation history within active session but does not need to save history across application restarts (session-based only)
- **FR-029**: System MUST detect and handle offensive or inappropriate user inputs by responding: "Please keep conversations appropriate and health-related." System SHALL filter profanity, hate speech, and explicit content using keyword-based detection (implementation optional for MVP; can be deferred to post-demo improvements)
- **FR-030**: System MUST acknowledge uncertainty when user symptoms could indicate multiple conditions by including in response: "Your symptoms could indicate several conditions. I recommend consulting a doctor for accurate diagnosis." This applies when symptom combinations have <60% confidence in severity classification
- **FR-032**: System SHOULD recognize and process Hindi-English code-switched input (e.g., "Mujhe fever hai kya karu?") by treating mixed-language text as valid input for translation and health query processing (best-effort support; may have reduced accuracy compared to pure Hindi or English)

### Key Entities *(include if feature involves data)*

- **Health Query**: Represents user's health-related question or symptom description; includes query text, timestamp, user's follow-up context; generates AI response using T5 model
- **Conversation Message**: Represents single exchange in chat; includes message text, sender type (user/AI), timestamp, language (English/Hindi); ordered chronologically within session
- **Symptom Selection**: Represents user's chosen symptoms from predefined list; includes symptom names, selected timestamp, user's additional notes; combined to calculate severity level
- **Severity Assessment**: Represents analysis result of symptom combinations; includes severity level (MILD/MODERATE/URGENT), reasoning, recommendations, emergency flag; determines displayed advice and warnings
- **Government Scheme**: Represents healthcare benefit program information; includes scheme name, eligibility criteria (income threshold, ration card requirement), coverage amount, benefits list, application process, hospital network size; sourced from JSON data file (minimum 1 scheme: Ayushman Bharat; target 3-5 schemes if time allows)
- **Eligibility Assessment**: Represents user's qualification status for government scheme; includes scheme reference, user's income level, ration card status, eligibility result (eligible/not eligible), personalized guidance; generated based on scheme criteria and user responses
- **Medical Document**: Represents uploaded report text file; includes file content, file name, upload timestamp, file size; processed for summarization
- **Document Summary**: Represents extracted insights from medical document; includes key findings (vital measurements with interpretations), medication list (names, dosages, frequency), lifestyle recommendations, doctor instructions; generated using T5 summarization
- **Translation Request**: Represents language conversion operation; includes source text, source language (English/Hindi), target language, translated result; enables bilingual functionality
- **Session Context**: Represents active user session state; includes conversation history list, selected language preference, current topic context, session start time; maintained in memory during application runtime

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can receive AI-generated health advice response within 3 seconds of submitting query in 90% of cases
- **SC-002**: System successfully maintains conversation context across 5+ follow-up questions without losing coherence
- **SC-003**: Symptom severity checker correctly categorizes 70-75% of test symptom combinations into appropriate severity levels (MILD/MODERATE/URGENT) based on medical validation; this accuracy range is **ACCEPTABLE** for educational demonstration focusing on working AI/ML implementation rather than production-grade performance
- **SC-004**: Medical document summarization extracts all key findings (vital measurements, medications, recommendations) from 90% of uploaded test reports; measured using ROUGE-L score ≥0.6 for summarization quality (ROUGE-L = Longest Common Subsequence F1 score comparing generated summary to reference summary)
- **SC-005**: Hindi-English translation produces comprehensible responses (evaluated by bilingual reviewers) for 85% of common health queries; multi-language scope limited to English-Hindi (2 languages) for feasibility within 2-3 week college project timeline
- **SC-006**: System displays emergency warnings within 1 second when critical symptoms (chest pain, severe bleeding, loss of consciousness) are detected
- **SC-008**: Application handles 5-10 concurrent users during college demo presentation without performance degradation or crashes (laptop-first constraint; 50+ users would require cloud deployment)
- **SC-009**: Users successfully complete primary health query task (ask question → receive advice) on first attempt in 95% of cases
- **SC-010**: Medical disclaimers are displayed on 100% of health advice responses
- **SC-011**: File upload validation rejects unsupported formats and oversized files in 100% of cases before processing
- **SC-012**: T5 model loads at startup and remains ready for inference within 10 seconds on standard laptop hardware (8GB RAM, no GPU); Flan-T5-Small (80M parameters) chosen specifically to enable CPU-based inference for live demo presentations. **Note**: This is one-time startup cost; subsequent requests must meet SC-001 (<3 seconds response time)
- **SC-016**: Model training completes within 2-4 hours on Google Colab free tier using T4 GPU, processing 5K-10K training examples over 3-5 epochs to achieve acceptable accuracy for educational demonstration
- **SC-017**: If fine-tuning is unsuccessful or time-constrained, fallback to pre-trained medical T5 model provides functional health Q&A capability demonstrating zero-shot learning for project evaluation
- **SC-013**: System provides graceful error handling with user-friendly messages for 100% of failure scenarios (model timeout, invalid input, file errors)
- **SC-014**: Conversation history displays all messages in chronological order within 500ms of new message being added (frontend rendering time only; excludes backend API call and network latency)
- **SC-015**: College project demonstration receives passing grade based on working AI/ML implementation, multi-task learning, clean code documentation, practical healthcare application, and multi-language support
- **SC-018**: Live demo presentation successfully showcases 4 key scenarios: (1) Basic health Q&A with context maintenance, (2) Emergency symptom detection with 102/108 warning, (3) Hindi-English translation capability, (4) Multi-turn conversation coherence; each scenario completes within 2 minutes for evaluator review
- **SC-019**: Project report includes quantitative evaluation metrics: model accuracy (70-75% target), ROUGE-L score for summarization (≥0.6), average response time (<3 seconds), and user task completion rate (≥95% for primary health query flow)
- **SC-020**: User interface built with Next.js framework demonstrates modern web development skills with React components, responsive design, and professional appearance suitable for college project evaluation; showcases full-stack development capabilities valued for resume building
- **SC-021**: User task completion rate tracked by manually testing primary health query flow 20 times and logging failures; target ≥95% first-attempt success rate (19/20 successful completions)
- **SC-022**: Browser compatibility verified on Chrome 120+, Firefox 121+, Safari 17+ (latest stable versions as of project timeline); responsive design tested on mobile (375px), tablet (768px), desktop (1920px) viewports

**Note on Browser Testing**: Compatibility tested during Week 6-7 UI development; testing focuses on latest browser versions to align with modern web standards and college project scope. Legacy browser support (IE11, older mobile browsers) out of scope.

---

**Document Version**: 1.1.0  
**Last Updated**: 2025-11-21 (Post-analysis refinements)  
**Changes from v1.0.0**: Added FR-029 to FR-032, clarified SC-008/SC-012, expanded error handling (FR-023), added browser compatibility (SC-022), standardized Flan-T5-Small terminology, consolidated language requirements (FR-014/15/16)
