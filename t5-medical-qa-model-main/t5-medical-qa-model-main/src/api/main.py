"""
HealthBuddy AI - FastAPI Application

Main entry point for the HealthBuddy AI backend API.
Handles model loading at startup and configures CORS for frontend integration.

⚠️ EDUCATIONAL PROJECT - NOT FOR REAL MEDICAL USE

Usage:
    uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

Environment Variables:
    MODEL_PATH: Path to fine-tuned T5 model (default: ./model/health-t5-final/)
    FALLBACK_MODEL: Path to fallback model (default: ./model/fallback-t5/)
    ENABLE_CORS: Enable CORS for frontend (default: True)
"""

import logging
from datetime import datetime
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.model.loader import load_model, get_model, get_tokenizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global variables for model state
model_loaded = False
model_load_error: Optional[str] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app startup and shutdown.
    
    Loads the T5 model at startup and caches it in memory for reuse.
    Falls back to pre-trained model if fine-tuned model unavailable.
    """
    global model_loaded, model_load_error
    
    logger.info("🚀 Starting HealthBuddy AI API...")
    
    try:
        # Attempt to load the fine-tuned or fallback model
        logger.info("Loading T5 model...")
        model, tokenizer, model_type = load_model()
        
        if model and tokenizer:
            model_loaded = True
            logger.info("✅ Model loaded successfully!")
            logger.info(f"Model type: {model_type}")
            logger.info(f"Tokenizer vocab size: {tokenizer.vocab_size}")
        else:
            model_loaded = False
            model_load_error = "Model or tokenizer is None"
            logger.error(f"❌ Model loading failed: {model_load_error}")
    
    except Exception as e:
        model_loaded = False
        model_load_error = str(e)
        logger.error(f"❌ Model loading failed: {e}", exc_info=True)
        logger.warning("⚠️ API will start but model endpoints will fail")
    
    yield  # API is running
    
    logger.info("🛑 Shutting down HealthBuddy AI API...")


# Initialize FastAPI app
app = FastAPI(
    title="HealthBuddy AI API",
    description=(
        "Educational AI assistant API powered by T5 transformer model. "
        "Provides health Q&A, symptom checking, general document summarization, "
        "and English-Hindi translation.\n\n"
        "⚠️ **DISCLAIMER**: This is an educational project for demonstrating AI/ML capabilities. "
        "NOT for real medical use. Always consult qualified healthcare professionals."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS for frontend integration
# Secure configuration using environment variables
import os

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000"  # Default for dev
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,  # Only allow specific origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],  # Be specific
    allow_headers=["Content-Type", "Authorization"],  # Be specific
    max_age=3600,  # Cache preflight for 1 hour
)

# Global exception handler for production error handling
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Global exception handler for unexpected errors.
    
    Logs full error details but returns sanitized response to client.
    Prevents sensitive information leakage in production.
    """
    logger.error(
        f"Unhandled exception: {type(exc).__name__}: {str(exc)}",
        exc_info=True,
        extra={
            "path": request.url.path,
            "method": request.method,
            "client": request.client.host if request.client else "unknown"
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected error occurred. Please try again later.",
            "error_type": type(exc).__name__,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    )


@app.get("/")
async def root():
    """
    Root endpoint - API information and welcome message.
    
    Returns:
        dict: Welcome message with API documentation link
    """
    return {
        "message": "🏥 HealthBuddy AI - Educational Healthcare Assistant API",
        "version": "1.0.0",
        "status": "running",
        "disclaimer": "⚠️ Educational project only - NOT for real medical use",
        "documentation": "/docs",
        "health_check": "/health"
    }


# Request metrics tracking
request_metrics = {
    "total_requests": 0,
    "endpoint_counts": {},
    "total_response_time": 0.0,
    "error_count": 0
}

@app.middleware("http")
async def metrics_middleware(request, call_next):
    """
    Middleware to track request metrics for monitoring.
    
    Tracks:
    - Total request count
    - Per-endpoint request counts
    - Average response times
    - Error counts
    """
    import time
    
    # Skip metrics collection for metrics endpoint itself
    if request.url.path == "/metrics":
        return await call_next(request)
    
    start_time = time.time()
    
    try:
        response = await call_next(request)
        
        # Track successful requests
        request_metrics["total_requests"] += 1
        endpoint = request.url.path
        request_metrics["endpoint_counts"][endpoint] = \
            request_metrics["endpoint_counts"].get(endpoint, 0) + 1
        
        # Track response time
        response_time = time.time() - start_time
        request_metrics["total_response_time"] += response_time
        
        # Track errors (4xx, 5xx)
        if response.status_code >= 400:
            request_metrics["error_count"] += 1
        
        return response
    
    except Exception as e:
        # Track failed requests
        request_metrics["error_count"] += 1
        raise

@app.get("/metrics")
async def get_metrics():
    """
    Production metrics endpoint for monitoring and observability.
    
    Returns request statistics:
    - Total requests processed
    - Per-endpoint request counts
    - Average response time
    - Error rate
    - Success rate
    
    Useful for:
    - Performance monitoring
    - Load analysis
    - Error tracking
    - SLA compliance
    
    Returns:
        dict: Request metrics and statistics
    """
    total_requests = request_metrics["total_requests"]
    
    # Calculate average response time
    avg_response_time = 0.0
    if total_requests > 0:
        avg_response_time = round(
            request_metrics["total_response_time"] / total_requests,
            3
        )
    
    # Calculate error rate
    error_rate = 0.0
    success_rate = 100.0
    if total_requests > 0:
        error_rate = round(
            (request_metrics["error_count"] / total_requests) * 100,
            2
        )
        success_rate = round(100 - error_rate, 2)
    
    return {
        "total_requests": total_requests,
        "endpoint_counts": request_metrics["endpoint_counts"],
        "avg_response_time_seconds": avg_response_time,
        "error_count": request_metrics["error_count"],
        "error_rate_percent": error_rate,
        "success_rate_percent": success_rate,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.get("/health")
async def health_check():
    """
    Enhanced health check endpoint - Verify API and model status with detailed metrics.
    
    Returns comprehensive health status including:
    - API status (healthy/degraded)
    - Model loading status
    - Model type information
    - Memory usage (if available)
    - System uptime
    - Version and timestamp
    
    Returns:
        dict: Detailed health status with metrics
    
    Response Codes:
        200: API healthy, model loaded successfully
        503: API running but model loading failed
    """
    import psutil
    import time
    
    status_code = 200 if model_loaded else 503
    
    response_data = {
        "status": "healthy" if model_loaded else "degraded",
        "model_loaded": model_loaded,
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    # Add model details if loaded
    if model_loaded:
        try:
            model = get_model()
            tokenizer = get_tokenizer()
            if model and tokenizer:
                response_data["model_info"] = {
                    "type": model.config.model_type if hasattr(model, 'config') else "unknown",
                    "vocab_size": tokenizer.vocab_size if tokenizer else "unknown",
                    "device": str(model.device) if hasattr(model, 'device') else "unknown"
                }
        except Exception as e:
            logger.warning(f"Could not retrieve model info: {e}")
    
    # Add memory usage
    try:
        memory = psutil.virtual_memory()
        response_data["memory"] = {
            "total_gb": round(memory.total / (1024**3), 2),
            "available_gb": round(memory.available / (1024**3), 2),
            "used_percent": memory.percent
        }
    except Exception as e:
        logger.warning(f"Could not retrieve memory info: {e}")
    
    # Add uptime
    try:
        uptime_seconds = time.time() - psutil.boot_time()
        uptime_hours = round(uptime_seconds / 3600, 2)
        response_data["uptime_hours"] = uptime_hours
    except Exception as e:
        logger.warning(f"Could not retrieve uptime: {e}")
    
    if not model_loaded and model_load_error:
        response_data["error"] = model_load_error
        response_data["message"] = "API is running but model endpoints will fail"
    
    return JSONResponse(content=response_data, status_code=status_code)


# Import and include routers
from src.api.routes.chat import router as chat_router
from src.api.routes.symptoms import router as symptoms_router
from src.api.routes.documents import router as documents_router
from src.api.routes.translation import router as translation_router

# Include chat router (User Story 1: Health Q&A)
app.include_router(chat_router, tags=["chat"])

# Include symptoms router (User Story 2: Symptom Checker)
app.include_router(symptoms_router, tags=["symptoms"])

# Include documents router (User Story 3: Document Summarization)
app.include_router(documents_router, prefix="/documents", tags=["documents"])

# Include translation router (User Story 4: Translation)
app.include_router(translation_router, prefix="/translate", tags=["translation"])


if __name__ == "__main__":
    import uvicorn
    
    # Run the server
    # Note: Use `uvicorn src.api.main:app --reload` instead for development
    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
