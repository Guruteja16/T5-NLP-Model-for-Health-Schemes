# API Contracts

This directory contains the API contract specifications for HealthBuddy AI.

## Files

- **api.yaml**: OpenAPI 3.0.3 specification for all REST API endpoints

## Endpoints Overview

### Health & Diagnostics
- `GET /health` - Health check and model status

### Chat Interface
- `POST /chat` - Submit health queries and get AI-generated advice

### Symptom Checking
- `POST /symptoms/check` - Analyze symptom severity (MILD/MODERATE/URGENT)

### Document Processing
- `POST /documents/summarize` - General-purpose document summarization

### Translation
- `POST /translate` - Translate text between English and Hindi

## Viewing the API Documentation

### Option 1: Swagger UI (Recommended)
When the FastAPI application is running, visit:
- http://localhost:8000/docs - Interactive Swagger UI
- http://localhost:8000/redoc - Alternative ReDoc UI

### Option 2: Online Viewers
Upload `api.yaml` to:
- https://editor.swagger.io/
- https://redocly.github.io/redoc/

### Option 3: VS Code Extensions
Install:
- "OpenAPI (Swagger) Editor" extension
- "Swagger Viewer" extension

## Testing the API

### Using curl
```bash
# Health check
curl http://localhost:8000/health

# Chat query
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "I have fever", "language": "en"}'

# Check symptoms
curl -X POST http://localhost:8000/symptoms/check \
  -H "Content-Type: application/json" \
  -d '{"symptoms": ["Fever", "Cough"], "duration_days": 2}'
```

### Using Python requests
```python
import requests

# Chat query
response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "I have fever and headache", "language": "en"}
)
print(response.json()["response"])

# Check symptoms
response = requests.post(
    "http://localhost:8000/symptoms/check",
    json={
        "symptoms": ["Fever", "Headache"],
        "duration_days": 2
    }
)
print(response.json())
```

## Contract Validation

To validate the OpenAPI spec:
```bash
# Install validator
npm install -g @apidevtools/swagger-cli

# Validate
swagger-cli validate api.yaml
```

## Response Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request (invalid input) |
| 404 | Not Found (scheme_id doesn't exist) |
| 500 | Internal Server Error (model failure) |

## Rate Limiting

No rate limiting in development. For production deployment, consider:
- 100 requests/minute per IP
- 1000 requests/hour per IP

## Security

- No authentication required (educational project)
- CORS enabled for localhost:3000 (Next.js default port)
- Input validation on all endpoints
- Max file size: 5MB for document uploads
- Max message length: 2000 characters

## Model Performance Targets

| Operation | Target Time |
|-----------|-------------|
| Health check | <10ms |
| Chat query | <3s |
| Symptom check | <500ms (rule-based) |
| Document summary | <5s |
| Translation (cached) | <10ms |
| Translation (model) | <500ms |

## Data Storage

- Symptom rules: Loaded from `data/symptoms.json` at startup
- Translation cache: Loaded from `data/translations.json` at startup
- No database required

## Version History

- **1.0.0** (2025-11-21): Initial API specification
