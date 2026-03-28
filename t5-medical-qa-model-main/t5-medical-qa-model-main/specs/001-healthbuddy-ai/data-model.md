# Data Model: HealthBuddy AI

**Feature**: 001-healthbuddy-ai  
**Date**: 2025-11-21  
**Purpose**: Entity definitions, relationships, and data structures

---

## Entity Overview

This data model defines the core entities for HealthBuddy AI's educational healthcare assistant. The system uses session-based, in-memory state management with JSON file storage for static reference data. **Updated**: Government scheme entities removed (9 entities remaining).

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│  SessionContext │──┬──▶│ HealthQuery      │──┬──▶│ AIResponse      │
└─────────────────┘  │   └──────────────────┘  │   └─────────────────┘
                     │                          │
                     │   ┌──────────────────┐  │
                     ├──▶│ SymptomSelection │──┤
                     │   └──────────────────┘  │
                     │                          │
                     │   ┌──────────────────┐  │   ┌─────────────────┐
                     ├──▶│ MedicalDocument  │──┼──▶│ DocumentSummary │
                     │   └──────────────────┘  │   └─────────────────┘
                     │                          │
                     └──▶┌──────────────────┐  │
                         │ TranslationReq   │  │
                         └──────────────────┘  │
                                                ▼
                    [Static Reference Data - JSON Files]
                    ┌─────────────────┐  ┌──────────────────┐
                    │ GovernmentScheme│  │ SymptomRule      │
                    └─────────────────┘  └──────────────────┘
```

---

## 1. SessionContext

**Purpose**: Maintains active user session state during application runtime

**Storage**: Frontend: React useState/Context API; Backend: Optional session storage if needed

**Lifecycle**: Created on first user interaction, persists until browser tab closes (managed by React state)

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `session_id` | `str` (UUID) | Yes | Unique session identifier | Auto-generated UUID4 |
| `conversation_history` | `List[ConversationMessage]` | Yes | Chronological list of all messages | Max 100 messages |
| `language_preference` | `str` | Yes | Current language selection | Enum: `"en"`, `"hi"` |
| `current_context` | `str` | No | Topic context for follow-up questions | Max 500 chars |
| `session_start_time` | `datetime` | Yes | Session creation timestamp | ISO 8601 format |
| `last_activity_time` | `datetime` | Yes | Last user interaction timestamp | ISO 8601 format |

### Example
```python
{
  "session_id": "a7b3c9d2-4e5f-6789-0123-456789abcdef",
  "conversation_history": [
    {"role": "user", "content": "I have fever", "timestamp": "2025-11-21T10:30:00Z"},
    {"role": "assistant", "content": "Rest and hydration...", "timestamp": "2025-11-21T10:30:02Z"}
  ],
  "language_preference": "en",
  "current_context": "fever symptoms",
  "session_start_time": "2025-11-21T10:30:00Z",
  "last_activity_time": "2025-11-21T10:30:02Z"
}
```

### Relationships
- **Has many**: `ConversationMessage` (conversation_history)
- **Has one**: `language_preference` (current language)

---

## 2. ConversationMessage

**Purpose**: Represents a single message exchange in the chat interface

**Storage**: In-memory (part of SessionContext)

**Lifecycle**: Created on user input or AI response, persists in session

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `role` | `str` | Yes | Sender type | Enum: `"user"`, `"assistant"` |
| `content` | `str` | Yes | Message text | Max 2000 chars |
| `timestamp` | `datetime` | Yes | Message creation time | ISO 8601 format |
| `language` | `str` | Yes | Message language | Enum: `"en"`, `"hi"` |
| `metadata` | `Dict[str, Any]` | No | Optional context (intent, confidence) | JSON object |

### Example
```python
{
  "role": "user",
  "content": "I have fever and cough for 2 days",
  "timestamp": "2025-11-21T10:30:00Z",
  "language": "en",
  "metadata": {
    "intent": "health_query",
    "symptom_count": 2
  }
}
```

### Validation Rules
- `content` must not be empty
- `role` must be either "user" or "assistant"
- `timestamp` must be valid ISO 8601 datetime
- `language` must match supported languages

---

## 3. HealthQuery

**Purpose**: User's health-related question or symptom description

**Storage**: Transient (processed and stored as ConversationMessage)

**Lifecycle**: Created on user input, processed by T5 model, then stored in history

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `query_text` | `str` | Yes | User's health question | Max 2000 chars, min 3 words |
| `timestamp` | `datetime` | Yes | Query submission time | ISO 8601 format |
| `language` | `str` | Yes | Query language | Enum: `"en"`, `"hi"` |
| `follow_up_context` | `str` | No | Reference to previous conversation | Max 500 chars |
| `intent` | `str` | No | Detected query type | Enum: `"symptom"`, `"advice"`, `"scheme"`, `"general"` |

### Example
```python
{
  "query_text": "I have fever and headache for 2 days",
  "timestamp": "2025-11-21T10:30:00Z",
  "language": "en",
  "follow_up_context": None,
  "intent": "symptom"
}
```

### Processing Pipeline
1. **Validation**: Check text length, language detection
2. **Translation**: If Hindi, translate to English for model input
3. **Context Injection**: Add follow-up context if available
4. **Model Inference**: Generate response using T5
5. **Post-processing**: Add disclaimers, format response
6. **Translation**: If Hindi mode, translate response back

---

## 4. AIResponse

**Purpose**: T5 model-generated health advice response

**Storage**: Transient (stored as ConversationMessage after generation)

**Lifecycle**: Generated by model, post-processed, stored in conversation history

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `response_text` | `str` | Yes | Generated health advice | Max 2000 chars |
| `timestamp` | `datetime` | Yes | Response generation time | ISO 8601 format |
| `language` | `str` | Yes | Response language | Enum: `"en"`, `"hi"` |
| `has_disclaimer` | `bool` | Yes | Disclaimer included | Must be True |
| `confidence_score` | `float` | No | Model confidence (0-1) | Range: 0.0 to 1.0 |
| `generation_time_ms` | `int` | No | Inference duration | Max 3000ms target |

### Example
```python
{
  "response_text": "Fever and headache for 2 days may indicate viral infection. Recommendations: Rest in quiet room, drink 2-3L water daily, take paracetamol 500mg if temperature >100°F. Monitor for worsening symptoms. ⚠️ This is AI advice, not diagnosis - consult healthcare professionals if symptoms persist >3 days.",
  "timestamp": "2025-11-21T10:30:02Z",
  "language": "en",
  "has_disclaimer": True,
  "confidence_score": 0.87,
  "generation_time_ms": 1847
}
```

### Post-processing Rules
- **Disclaimer Injection**: Always append medical disclaimer if not present
- **Length Check**: Truncate if >2000 chars, append "... [See doctor for full assessment]"
- **Emergency Detection**: If critical keywords detected, prepend 🚨 warning
- **Formatting**: Remove T5 artifacts (e.g., `<pad>`, `</s>` tokens)

---

## 5. SymptomSelection

**Purpose**: User's chosen symptoms from predefined list for severity checking

**Storage**: Transient (processed to SeverityAssessment, then stored in conversation)

**Lifecycle**: Created on symptom selection, analyzed for severity, result displayed

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `selected_symptoms` | `List[str]` | Yes | Symptom names chosen by user | Min 1, max 10 symptoms |
| `timestamp` | `datetime` | Yes | Selection time | ISO 8601 format |
| `additional_notes` | `str` | No | User's extra details | Max 500 chars |
| `duration_days` | `int` | No | How long symptoms lasted | Min 0, max 365 |

### Example
```python
{
  "selected_symptoms": ["Fever", "Cough", "Headache"],
  "timestamp": "2025-11-21T10:35:00Z",
  "additional_notes": "Started yesterday evening",
  "duration_days": 1
}
```

### Available Symptoms (from `data/symptoms.json`)
```json
{
  "mild_symptoms": ["Common cold", "Mild headache", "Fatigue", "Nausea"],
  "moderate_symptoms": ["Fever", "Cough", "Body ache", "Sore throat"],
  "urgent_symptoms": ["Chest pain", "Breathing difficulty", "Severe bleeding", "Loss of consciousness"]
}
```

### Severity Calculation Logic
- **MILD**: All symptoms in `mild_symptoms` list
- **MODERATE**: At least one `moderate_symptoms`, no `urgent_symptoms`
- **URGENT**: At least one `urgent_symptoms` → immediate warning

---

## 6. SeverityAssessment

**Purpose**: Analysis result of symptom combinations with recommendations

**Storage**: Transient (displayed in UI, stored in conversation history)

**Lifecycle**: Generated from SymptomSelection, displayed with advice, logged

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `severity_level` | `str` | Yes | Classification result | Enum: `"MILD"`, `"MODERATE"`, `"URGENT"` |
| `reasoning` | `str` | Yes | Why this severity assigned | Max 500 chars |
| `recommendations` | `List[str]` | Yes | Actionable advice | Min 1, max 5 items |
| `emergency_flag` | `bool` | Yes | Requires immediate action | True if URGENT |
| `emergency_contacts` | `List[str]` | No | Phone numbers if urgent | Only if emergency_flag=True |
| `timestamp` | `datetime` | Yes | Assessment time | ISO 8601 format |

### Example (URGENT case)
```python
{
  "severity_level": "URGENT",
  "reasoning": "Chest pain combined with breathing difficulty may indicate cardiac or respiratory emergency",
  "recommendations": [
    "Call 102 (Ambulance) or 108 (Emergency) immediately",
    "Do not drive yourself - wait for ambulance",
    "Sit upright, loosen tight clothing",
    "Have someone stay with you until help arrives"
  ],
  "emergency_flag": True,
  "emergency_contacts": ["102", "108"],
  "timestamp": "2025-11-21T10:36:00Z"
}
```

### Example (MILD case)
```python
{
  "severity_level": "MILD",
  "reasoning": "Common cold symptoms - typically resolve in 5-7 days with home care",
  "recommendations": [
    "Rest and get adequate sleep (7-8 hours)",
    "Drink warm fluids (ginger tea, warm water with honey)",
    "Steam inhalation 2-3 times daily",
    "Avoid cold drinks and ice cream",
    "Consult doctor if symptoms worsen or persist >7 days"
  ],
  "emergency_flag": False,
  "emergency_contacts": None,
  "timestamp": "2025-11-21T10:36:00Z"
}
```

---

## 7. Document

**Purpose**: Uploaded document text file for general-purpose summarization (not limited to medical documents)

**Storage**: Transient (uploaded to memory, processed, then discarded)

**Lifecycle**: Uploaded by user, validated, summarized, result displayed

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `file_name` | `str` | Yes | Original file name | Must end with `.txt` |
| `file_content` | `str` | Yes | Text content of document | Max 50,000 chars (5MB limit) |
| `file_size_bytes` | `int` | Yes | File size | Max 5,242,880 bytes (5MB) |
| `upload_timestamp` | `datetime` | Yes | Upload time | ISO 8601 format |
| `content_type` | `str` | Yes | MIME type | Must be `"text/plain"` |

### Example
```python
{
  "file_name": "document_report.txt",
  "file_content": "Sample document content...",
  "file_size_bytes": 642,
  "upload_timestamp": "2025-11-21T10:45:00Z",
  "content_type": "text/plain"
}
```

### Validation Rules
- **File Format**: Must be `.txt` (reject `.pdf`, `.docx`, images)
- **File Size**: Max 5MB to prevent memory issues
- **Content**: Must contain readable text (detect binary files)
- **Privacy**: No sensitive data storage - process and discard immediately

---

## 8. DocumentSummary

**Purpose**: Extracted key insights from document (general-purpose, not medical-only)

**Storage**: Transient (displayed in UI, optionally saved to conversation history)

**Lifecycle**: Generated from Document, displayed, not persisted

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `key_findings` | `List[Finding]` | Yes | Important information/measurements | Min 1 finding |
| `medications` | `List[Medication]` | No | Prescribed drugs (if medical document) | - |
| `recommendations` | `List[str]` | No | Action items or instructions | Max 10 items |
| `summary_text` | `str` | Yes | Plain text summary | Max 1000 chars |
| `generation_timestamp` | `datetime` | Yes | When summary created | ISO 8601 format |
| `confidence_score` | `float` | No | Model confidence (0-1) | Range: 0.0 to 1.0 |

### Finding Schema
```python
{
  "test_name": str,          # e.g., "Hemoglobin" or "Key Point"
  "value": str,              # e.g., "12.5 g/dL" or "Important fact"
  "reference_range": str,    # e.g., "12-16 g/dL" or N/A
  "interpretation": str      # Enum: "Normal", "High", "Low", "Critical", "Info"
}
```

### Medication Schema
```python
{
  "name": str,               # e.g., "Atorvastatin"
  "dosage": str,             # e.g., "10mg"
  "frequency": str,          # e.g., "Once daily"
  "duration": str            # e.g., "3 months" or None
}
```

### Example
```python
{
  "file_name": "sample_report.txt",
  "file_content": "Patient Name: [REDACTED]\nTest Date: 2025-11-15\n\nComplete Blood Count (CBC):\nHemoglobin: 12.5 g/dL (Normal: 12-16)\nWBC: 8,500 cells/µL (Normal: 4,000-11,000)\nPlatelets: 250,000/µL (Normal: 150,000-400,000)\n\nLipid Profile:\nTotal Cholesterol: 220 mg/dL (High - Desirable: <200)\nLDL: 145 mg/dL (High - Optimal: <100)\nHDL: 48 mg/dL (Low - Optimal: >60)\nTriglycerides: 180 mg/dL (Borderline High - Normal: <150)\n\nDoctor's Recommendations:\n- Start statin medication (Atorvastatin 10mg daily)\n- Low-fat diet, reduce saturated fats\n- 30 minutes exercise daily\n- Recheck lipid panel after 3 months",
  "file_size_bytes": 642,
  "upload_timestamp": "2025-11-21T10:45:00Z",
  "content_type": "text/plain"
}
```

### Validation Rules
- **File Format**: Must be `.txt` (reject `.pdf`, `.docx`, images)
- **File Size**: Max 5MB to prevent memory issues
- **Content**: Must contain readable text (detect binary files)
- **Privacy**: No PHI storage - process and discard immediately

---

## 9. TranslationRequest

**Purpose**: Language conversion operation for bilingual support

**Storage**: Transient (displayed in UI, optionally saved to conversation history)

**Lifecycle**: Generated from MedicalDocument, displayed, not persisted

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `key_findings` | `List[Finding]` | Yes | Important medical measurements | Min 1 finding |
| `medications` | `List[Medication]` | No | Prescribed drugs | - |
| `recommendations` | `List[str]` | No | Doctor's instructions | Max 10 items |
| `summary_text` | `str` | Yes | Plain text summary | Max 1000 chars |
| `generation_timestamp` | `datetime` | Yes | When summary created | ISO 8601 format |
| `confidence_score` | `float` | No | Model confidence (0-1) | Range: 0.0 to 1.0 |

### Finding Schema
```python
{
  "test_name": str,          # e.g., "Hemoglobin"
  "value": str,              # e.g., "12.5 g/dL"
  "reference_range": str,    # e.g., "12-16 g/dL"
  "interpretation": str      # Enum: "Normal", "High", "Low", "Critical"
}
```

### Medication Schema
```python
{
  "name": str,               # e.g., "Atorvastatin"
  "dosage": str,             # e.g., "10mg"
  "frequency": str,          # e.g., "Once daily"
  "duration": str            # e.g., "3 months" or None
}
```

### Example
```python
{
  "key_findings": [
    {
      "test_name": "Hemoglobin",
      "value": "12.5 g/dL",
      "reference_range": "12-16 g/dL",
      "interpretation": "Normal"
    },
    {
      "test_name": "Total Cholesterol",
      "value": "220 mg/dL",
      "reference_range": "<200 mg/dL",
      "interpretation": "High"
    },
    {
      "test_name": "LDL Cholesterol",
      "value": "145 mg/dL",
      "reference_range": "<100 mg/dL",
      "interpretation": "High"
    }
  ],
  "medications": [
    {
      "name": "Atorvastatin",
      "dosage": "10mg",
      "frequency": "Once daily",
      "duration": "3 months"
    }
  ],
  "recommendations": [
    "Follow low-fat diet and reduce saturated fats",
    "Exercise 30 minutes daily (walking, jogging, cycling)",
    "Recheck lipid panel after 3 months",
    "Avoid smoking and limit alcohol"
  ],
  "summary_text": "Blood test shows normal blood count but elevated cholesterol levels. Total cholesterol (220 mg/dL) and LDL (145 mg/dL) are above optimal range. Doctor prescribed Atorvastatin 10mg daily and recommends lifestyle changes: low-fat diet and daily exercise. Follow-up testing in 3 months.",
  "generation_timestamp": "2025-11-21T10:45:03Z",
  "confidence_score": 0.92
}
```

---

## 11. TranslationRequest

**Purpose**: Language conversion operation for bilingual support

**Storage**: Transient (cached translations stored in `data/translations.json`)

**Lifecycle**: Created on translation need, checked in cache, processed if new

### Fields

| Field | Type | Required | Description | Validation |
|-------|------|----------|-------------|------------|
| `source_text` | `str` | Yes | Text to translate | Max 2000 chars |
| `source_language` | `str` | Yes | Input language | Enum: `"en"`, `"hi"` |
| `target_language` | `str` | Yes | Output language | Enum: `"en"`, `"hi"` |
| `translated_text` | `str` | Yes | Translation result | Max 2000 chars |
| `translation_method` | `str` | Yes | How translated | Enum: `"cache"`, `"model"` |
| `timestamp` | `datetime` | Yes | Translation time | ISO 8601 format |
| `duration_ms` | `int` | No | Processing time | - |

### Example (Cached Translation)
```python
{
  "source_text": "I have fever",
  "source_language": "en",
  "target_language": "hi",
  "translated_text": "मुझे बुखार है",
  "translation_method": "cache",
  "timestamp": "2025-11-21T10:50:00Z",
  "duration_ms": 5
}
```

### Example (Model Translation)
```python
{
  "source_text": "Should I take paracetamol for headache?",
  "source_language": "en",
  "target_language": "hi",
  "translated_text": "क्या मुझे सिरदर्द के लिए पैरासिटामोल लेना चाहिए?",
  "translation_method": "model",
  "timestamp": "2025-11-21T10:50:00Z",
  "duration_ms": 487
}
```

### Translation Cache (`data/translations.json`)
```json
{
  "en:hi:I have fever": "मुझे बुखार है",
  "en:hi:I have a headache": "मुझे सिर में दर्द है",
  "en:hi:Consult a doctor": "डॉक्टर से परामर्श लें",
  "hi:en:मुझे बुखार है": "I have fever",
  "hi:en:मुझे सिर दर्द है": "I have a headache"
}
```

---

## Static Reference Data

### Symptom Rules (`data/symptoms.json`)
```json
{
  "symptom_categories": {
    "mild": [
      {"name": "Common cold", "keywords": ["runny nose", "sneezing", "mild cough"]},
      {"name": "Mild headache", "keywords": ["headache", "head pain"]},
      {"name": "Fatigue", "keywords": ["tired", "weak", "low energy"]},
      {"name": "Nausea", "keywords": ["nausea", "feeling sick"]}
    ],
    "moderate": [
      {"name": "Fever", "keywords": ["fever", "high temperature", "100°F"], "threshold": 100},
      {"name": "Persistent cough", "keywords": ["cough", "coughing"]},
      {"name": "Body ache", "keywords": ["body pain", "muscle ache", "joint pain"]},
      {"name": "Sore throat", "keywords": ["throat pain", "difficulty swallowing"]}
    ],
    "urgent": [
      {"name": "Chest pain", "keywords": ["chest pain", "chest pressure", "heart pain"]},
      {"name": "Breathing difficulty", "keywords": ["can't breathe", "shortness of breath", "breathing problem"]},
      {"name": "Severe bleeding", "keywords": ["heavy bleeding", "blood loss", "hemorrhage"]},
      {"name": "Loss of consciousness", "keywords": ["fainted", "unconscious", "collapsed"]}
    ]
  },
  "emergency_keywords": [
    "suicide", "suicidal thoughts", "want to die",
    "chest pain", "heart attack", "can't breathe",
    "severe bleeding", "unconscious", "seizure",
    "stroke", "paralysis", "severe burn"
  ]
}
```

### Translation Cache (`data/translations.json`)
See TranslationRequest entity above for format.

---

## Database Schema (Not Applicable)

This project uses **file-based storage (JSON)** and **in-memory session state**. No SQL or NoSQL database is required.

**Rationale**: 
- Simplifies deployment (no database server needed)
- Sufficient for educational demo (single-user, session-based)
- Aligns with laptop-first, offline-capable constraints
- Easy for evaluators to test without setup complexity

---

## Data Flow Diagrams

### 1. Health Q&A Flow
```
User Input → SessionContext → HealthQuery → T5 Model → AIResponse → ConversationMessage → UI Display
            ↓                                                       ↓
        Check Context                                       Add Disclaimer
```

### 2. Symptom Checker Flow
```
User Selects Symptoms → SymptomSelection → Load symptoms.json → Severity Calculation → SeverityAssessment → UI Display
                                                                        ↓
                                                    Check emergency_keywords
                                                            ↓
                                                    If URGENT: Show 102/108
```

### 3. Translation Flow
```
User Input (Hindi) → Check translations.json (Cache) → If Found: Return Cached
                                ↓                              ↓
                        If Not Found                    <10ms response
                                ↓
                        T5 Translation Model
                                ↓
                        ~500ms response
```

### 4. Document Summarization Flow
```
File Upload → Validate (.txt, <5MB) → MedicalDocument → T5 Summarization → DocumentSummary → UI Display
                    ↓                                                              ↓
              Reject if invalid                                        Extract findings, meds, recommendations
```

---

## Validation Summary

| Entity | Key Validations |
|--------|----------------|
| **SessionContext** | Max 100 messages, language enum, UUID format |
| **ConversationMessage** | Non-empty content, valid role, max 2000 chars |
| **HealthQuery** | Min 3 words, max 2000 chars, language enum |
| **AIResponse** | has_disclaimer=True, max 2000 chars, <3s target |
| **SymptomSelection** | Min 1 symptom, max 10 symptoms |
| **SeverityAssessment** | Valid severity enum, emergency_flag consistent |
| **Document** | .txt format only, max 5MB, text content |
| **DocumentSummary** | Min 1 finding, max 1000 char summary |
| **TranslationRequest** | Max 2000 chars, valid language enum |

---

## State Transitions

### Conversation State Machine
```
IDLE → USER_INPUT → PROCESSING → AI_RESPONSE → DISPLAY → IDLE
                         ↓
                    (Emergency Detected)
                         ↓
                    URGENT_WARNING → DISPLAY
```

### Severity Assessment State
```
SYMPTOMS_SELECTED → ANALYZING → [MILD | MODERATE | URGENT] → ADVICE_SHOWN
                                            ↓
                                        If URGENT
                                            ↓
                                    EMERGENCY_WARNING
```

---

## Performance Considerations

1. **Session Size**: Limit conversation history to 100 messages to prevent memory bloat
2. **Translation Cache**: Pre-compute 100-200 common phrases for <10ms response
3. **JSON Loading**: Load static data once at startup, reuse in memory
4. **Model Inference**: Target <3 seconds, fail gracefully if timeout
5. **File Uploads**: Validate size before loading entire file into memory

---

## Data Privacy & Security

1. **No Persistent Storage**: User conversations not saved to disk
2. **No PHI Collection**: Medical documents processed and discarded immediately
3. **Anonymous Sessions**: No user accounts, no personal data stored
4. **Educational Disclaimer**: Every response includes "not for real medical use" warning
5. **Local Processing**: All data stays on user's machine (no cloud transmission)

---

## Future Enhancements (Out of Scope for V1)

- Persistent user accounts with conversation history
- Multi-user support with authentication
- Database storage (PostgreSQL) for large-scale deployment
- More languages beyond English-Hindi
- Medical report PDF parsing (currently .txt only)
- Integration with real government APIs for scheme eligibility
- Voice input/output for accessibility

---

**Document Version**: 1.0.0  
**Last Updated**: 2025-11-21  
**Related Documents**: [spec.md](./spec.md), [research.md](./research.md), [plan.md](./plan.md)
